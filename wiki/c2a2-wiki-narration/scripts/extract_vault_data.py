#!/usr/bin/env python3
"""
Extract structured temporal, connection, and SEMANTIC data from an Obsidian vault.

Goes deep: reads changelogs for narrative summaries, findings for intellectual content,
decisions for rationale, cross-program items for context. Produces rich JSON for
narrated visualization.

Usage:
    python3 extract_vault_data.py /path/to/vault > vault_data.json
"""

import json
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path


def extract_date_from_filename(filename):
    match = re.match(r'(\d{4}-\d{2}-\d{2})', filename)
    return match.group(1) if match else None


def extract_date_from_mtime(filepath):
    mtime = os.path.getmtime(filepath)
    return datetime.fromtimestamp(mtime).strftime('%Y-%m-%d')


def extract_fetched_at(filepath):
    """Read a YAML frontmatter `fetched_at:` value (YYYY-MM-DD) from a markdown
    file. Used by parse_summa_vault to anchor Summa synthesis nodes on the
    Gregorian axis at the date Tom engaged the day (the transcript fetch date),
    which matches the C2A2 wiki's date-slider semantics. Returns '' if the file
    is missing or the field is absent."""
    try:
        with open(filepath, encoding="utf-8", errors="replace") as fh:
            head = fh.read(2000)
    except OSError:
        return ""
    m = re.search(r'^fetched_at:\s*(\d{4}-\d{2}-\d{2})', head, re.MULTILINE)
    return m.group(1) if m else ""


def extract_frontmatter_title(content):
    """Read a YAML frontmatter `title:` value from a markdown file's leading
    content block. Used for Habash transcript nodes (whose body is raw ASR
    with no `# ` heading, so the generic extract_title falls through to junk).
    Returns '' if no frontmatter title is present."""
    m = re.match(r'---\n(.*?)\n---', content, re.DOTALL)
    if not m:
        return ""
    fm = m.group(1)
    tm = re.search(r'^title:\s*(.+?)\s*$', fm, re.MULTILINE)
    if not tm:
        return ""
    val = tm.group(1).strip()
    # Strip surrounding quotes if present
    if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
        val = val[1:-1]
    return val


def extract_title(content):
    for line in content.split('\n'):
        line = line.strip()
        if line.startswith('# '):
            return line[2:].strip()
    for line in content.split('\n'):
        line = line.strip()
        if line and not line.startswith('---'):
            return line[:100]
    return "Untitled"


def extract_wikilinks(content):
    # sorted(), not list(): iteration order of a set of strings is randomised per
    # process (PYTHONHASHSEED), so `list(set(...))` made the build unreproducible.
    # Two extractions seconds apart, same inputs, differed in 1499 leaves -- 1262
    # in files[].wikilinks and the 237 wikilink_edges derived from them -- which
    # rewrote the whole 40MB wiki_narration.html blob in git on every regen even
    # when no content had changed. Matches extract_references(), which already
    # sorts. Nothing consumes wikilink order, so sorted is free.
    return sorted(set(re.findall(r'\[\[([^\]|]+?)(?:\|[^\]]+?)?\]\]', content)))


def extract_references(content):
    patterns = [
        r'FINDING-\d+[a-z]?', r'CROSS-\d+', r'DECISION-\d+',
        r'OPEN-\d+', r'PRS-\d+', r'PREMISE-\d+',
        r'ASSUMPTION-\d+', r'PRESUMPTION-\d+', r'PROP-[\d-]+',
    ]
    refs = set()
    for p in patterns:
        refs.update(re.findall(p, content))
    return sorted(refs)


# Lastname → tradition wiki path. The bridge between architectural prose mentions
# and the canonical thinker page. Update this table when a new tradition is added.
THINKER_PATHS = {
    # participants:begin vault-paths (generated from wiki/participants.json by scripts/sync_participants.py; do not hand-edit)
    "Levin":         "traditions/levin/wiki.md",
    "Friston":       "traditions/friston/wiki.md",
    "Hoffman":       "traditions/hoffman/wiki.md",
    "Kastrup":       "traditions/kastrup/wiki.md",
    "McGilchrist":   "traditions/mcgilchrist/wiki.md",
    "Hawkins":       "traditions/hawkins/wiki.md",
    "Wolfram":       "traditions/wolfram/wiki.md",
    "Carroll":       "traditions/carroll/wiki.md",
    "Arkani-Hamed":  "traditions/arkanihamed/wiki.md",
    "Fredrickson":   "traditions/fredrickson/wiki.md",
    "Stump":         "traditions/stump/wiki.md",
    "MacIntyre":     "traditions/macintyre/wiki.md",
    "Rohr":          "traditions/rohr/wiki.md",
    "Wright":        "traditions/wright/wiki.md",
    "Loughran":      "traditions/loughran/wiki.md",
    "Fields":        "traditions/fields/wiki.md",
    # participants:end vault-paths
}


# Surnames that are also ordinary words (e.g. "Fields") would match all over
# the vault under whole-word surname matching; these thinkers match by the
# pattern given here instead.
THINKER_MENTION_PATTERNS = {
    # participants:begin vault-mention-patterns (generated from wiki/participants.json by scripts/sync_participants.py; do not hand-edit)
    "Fields": r"\b(?:Chris Fields|Christopher Fields)\b",
    # participants:end vault-mention-patterns
}

def truncate_at_boundary(text, max_chars):
    """Sentence-aware (then word-aware) truncation. Mirrors the JS helper used
    in the narration panel; applied here so file-content previews shown in the
    Sociogram's left/right panels don't end mid-sentence. Files smaller than
    max_chars pass through unchanged; the cap only fires for very large files
    (presumptions.md, lit_search_returns.md, etc.) where preview length must be
    capped for JSON-payload reasons. The user can still open the file directly
    in Obsidian for the full text."""
    if not text or len(text) <= max_chars:
        return text
    sliced = text[:max_chars]
    last_sentence = max(
        sliced.rfind('. '),
        sliced.rfind('? '),
        sliced.rfind('! '),
        sliced.rfind('.\n'),
        sliced.rfind('?\n'),
        sliced.rfind('!\n'),
    )
    if last_sentence > max_chars * 0.6:
        return sliced[:last_sentence + 1] + '\n\n*[content truncated at sentence boundary; open file in Obsidian for full text]*'
    last_space = sliced.rfind(' ')
    if last_space > max_chars * 0.5:
        return sliced[:last_space] + '…\n\n*[content truncated; open file in Obsidian for full text]*'
    return sliced + '…'


# Maximum chars of file content to embed in a node's preview. Set well above
# typical file size so most files pass through whole; only the largest
# architecture documents get truncated, and at sentence boundaries.
CONTENT_CAP = 10000


_TAG_PREFIX_TO_KIND = [
    ('FINDING-',     'finding'),
    ('DECISION-',    'decision'),
    ('CROSS-',       'cross'),
    ('OPEN-',        'open'),
    ('PRESUMPTION-', 'presumption'),
    ('ASSUMPTION-',  'assumption'),
    ('PRS-',         'prs'),
    ('PROP-',        'prop'),
    ('PREMISE-',     'premise'),
]


def has_tags_for_refs(refs):
    """Reduce the per-file `references` list to a sorted list of distinct tag
    KINDS (the user-facing categories the Sociogram filters on). Used by the
    'Content tags' cut section in the left panel — a file is admitted under
    that cut if it carries at least one tag whose kind is currently checked."""
    kinds = set()
    for r in refs or []:
        for prefix, kind in _TAG_PREFIX_TO_KIND:
            if r.startswith(prefix):
                kinds.add(kind)
                break
    return sorted(kinds)


def extract_thinker_mentions(content):
    """Whole-word match each tradition surname; return distinct tradition paths
    mentioned in the file. This bridges architecture-prose ↔ tradition-wiki —
    the extractor's previous edge logic ('shared identifier' co-mentions) never
    crossed the namespace gap because tradition files use PRS-NN while
    architecture files use ASSUMPTION/PRESUMPTION/DECISION/etc."""
    mentioned = []
    for surname, path in THINKER_PATHS.items():
        pattern = THINKER_MENTION_PATTERNS.get(surname, r'\b' + re.escape(surname) + r'\b')
        if re.search(pattern, content):
            mentioned.append(path)
    return sorted(set(mentioned))


def get_directory_category(rel_path):
    parts = Path(rel_path).parts
    if len(parts) == 1:
        return "root"
    top = parts[0]
    if top == "traditions" and len(parts) >= 2:
        return f"traditions/{parts[1]}"
    if top == "inbox" and len(parts) >= 2 and parts[1] == "proposals":
        return f"inbox/proposals/{parts[2]}" if len(parts) >= 3 else "inbox/proposals"
    return top


# === SEMANTIC EXTRACTORS ===

def parse_changelogs(vault_path):
    """Read changelog files and extract narrative summaries + change entries."""
    changelog_dir = Path(vault_path) / "architecture" / "changelog"
    changelogs = {}
    if not changelog_dir.exists():
        return changelogs

    for f in sorted(changelog_dir.glob("*.md")):
        date_match = re.search(r'(\d{4}-\d{2}-\d{2})', f.name)
        if not date_match:
            continue
        date = date_match.group(1)
        content = f.read_text(encoding='utf-8', errors='replace')

        # Extract narrative summary (## Narrative Summary section)
        narrative = ""
        narr_match = re.search(r'## Narrative Summary\s*\n+(.*?)(?=\n##|\n---|\Z)', content, re.DOTALL)
        if narr_match:
            narrative = narr_match.group(1).strip()

        # Extract individual changes
        changes = []
        for ch_match in re.finditer(
            r'## (CHANGE-[\d-]+.*?)\n(.*?)(?=\n## |\n---|\Z)', content, re.DOTALL
        ):
            title = ch_match.group(1).strip()
            body = ch_match.group(2).strip()
            # Get first meaningful line as summary
            lines = [l.strip().lstrip('- ') for l in body.split('\n') if l.strip() and not l.strip().startswith('*')]
            summary = lines[0] if lines else ""
            changes.append({"title": title, "summary": summary, "full": body[:500]})

        changelogs[date] = {
            "narrative": narrative,
            "changes": changes,
            "change_count": len(changes),
        }

    return changelogs


def parse_findings(vault_path):
    """Read findings file and extract structured finding data."""
    findings_file = Path(vault_path) / "flags" / "pattern_detector_findings.md"
    findings = []
    if not findings_file.exists():
        return findings

    content = findings_file.read_text(encoding='utf-8', errors='replace')

    # Split on FINDING- entries
    for match in re.finditer(
        r'(FINDING-\d+[a-z]?):\s*\n(.*?)(?=\nFINDING-|\n---\s*\n(?=FINDING)|\Z)',
        content, re.DOTALL
    ):
        fid = match.group(1)
        body = match.group(2)

        # Extract fields
        programs = ""
        pm = re.search(r'Programs?:\s*(.+)', body)
        if pm:
            programs = pm.group(1).strip()

        eval_type = ""
        em = re.search(r'Evaluation type:\s*(.+)', body)
        if em:
            eval_type = em.group(1).strip()

        finding_text = ""
        fm = re.search(r'Finding:\s*(.+?)(?=\nConfidence:|\nRecommended|\n\[EVALUATED|\Z)', body, re.DOTALL)
        if fm:
            finding_text = fm.group(1).strip()

        confidence = ""
        cm = re.search(r'Confidence:\s*(.+)', body)
        if cm:
            confidence = cm.group(1).strip()

        date = ""
        dm = re.search(r'Date evaluated:\s*(.+)', body)
        if dm:
            date = dm.group(1).strip()

        # Create a short voice-friendly summary (first 2 sentences of finding)
        sentences = re.split(r'(?<=[.!?])\s+', finding_text)
        short = ' '.join(sentences[:2]) if sentences else finding_text[:200]

        findings.append({
            "id": fid,
            "date": date,
            "programs": programs,
            "type": eval_type,
            "finding": finding_text[:600],
            "short": short[:300],
            "confidence": confidence,
        })

    return findings


def parse_decisions(vault_path):
    """Read decisions file and extract structured decision data."""
    decisions_file = Path(vault_path) / "architecture" / "decisions.md"
    decisions = []
    if not decisions_file.exists():
        return decisions

    content = decisions_file.read_text(encoding='utf-8', errors='replace')

    for match in re.finditer(
        r'(DECISION-\d+):\s*\n(.*?)(?=\nDECISION-|\Z)',
        content, re.DOTALL
    ):
        did = match.group(1)
        body = match.group(2)

        date = ""
        dm = re.search(r'Date:\s*(.+)', body)
        if dm:
            date = dm.group(1).strip()

        title = ""
        tm = re.search(r'Title:\s*(.+)', body)
        if tm:
            title = tm.group(1).strip()

        summary = ""
        sm = re.search(r'Summary:\s*(.+?)(?=\n\s*\w+:|\Z)', body, re.DOTALL)
        if sm:
            summary = sm.group(1).strip()

        category = ""
        cm = re.search(r'Category:\s*(.+)', body)
        if cm:
            category = cm.group(1).strip()

        decisions.append({
            "id": did,
            "date": date,
            "title": title,
            "summary": summary[:400],
            "category": category,
        })

    return decisions


def parse_cross_connections(vault_path):
    """Read cross-program index and extract connection data."""
    cross_file = Path(vault_path) / "master" / "cross_program_index.md"
    crosses = []
    if not cross_file.exists():
        return crosses

    content = cross_file.read_text(encoding='utf-8', errors='replace')

    for match in re.finditer(
        r'(CROSS-\d+):\s*\n(.*?)(?=\nCROSS-|\n---\s*\n(?=CROSS)|\Z)',
        content, re.DOTALL
    ):
        cid = match.group(1)
        body = match.group(2)

        question = ""
        qm = re.search(r'Question/Insight:\s*(.+)', body)
        if qm:
            question = qm.group(1).strip()

        programs = ""
        pm = re.search(r'Programs involved:\s*(.+)', body)
        if pm:
            programs = pm.group(1).strip()

        nature = ""
        nm = re.search(r'Nature of connection:\s*(.+)', body)
        if nm:
            nature = nm.group(1).strip()

        notes = ""
        ntm = re.search(r'Notes:\s*(.+?)(?=\n\s*\w+:|\Z)', body, re.DOTALL)
        if ntm:
            notes = ntm.group(1).strip()

        crosses.append({
            "id": cid,
            "question": question,
            "programs": programs,
            "nature": nature,
            "notes": notes[:400],
        })

    return crosses


def parse_cowork_summary(vault_path):
    """Read the daily cowork-to-chat summaries for rich narrative."""
    sync_dir = Path(vault_path) / "architecture" / "daily_sync" / "cowork_to_chat"
    summaries = {}
    if not sync_dir.exists():
        return summaries

    for f in sorted(sync_dir.glob("*.md")):
        date_match = re.search(r'(\d{4}-\d{2}-\d{2})', f.name)
        if not date_match:
            continue
        date = date_match.group(1)
        content = f.read_text(encoding='utf-8', errors='replace')

        # Extract "What Was Accomplished" section
        accomplished = ""
        am = re.search(r'## What Was Accomplished.*?\n+(.*?)(?=\n## |\Z)', content, re.DOTALL)
        if am:
            accomplished = am.group(1).strip()

        # Extract "For Morning Discussion" items
        discussion = ""
        dm = re.search(r'## For Morning Discussion.*?\n+(.*?)(?=\n## |\Z)', content, re.DOTALL)
        if dm:
            discussion = dm.group(1).strip()

        summaries[date] = {
            "accomplished": accomplished[:800],
            "discussion": discussion[:600],
        }

    return summaries


def build_git_date_map(vault_path):
    """vault-relative path -> YYYY-MM-DD of that file's newest commit.

    Replaces st_mtime as the date source for files whose name carries no date.
    Git does not record mtimes, so a checkout, the 21:00 Summa vault sync and the
    weekly janitor all stamp "now" onto files whose content did not change --
    2103 architecture files took their graph date that way, and the date drifted
    for reasons having nothing to do with the file. A commit date moves only when
    the file actually changed, which is what the date slider is meant to show.

    One `git log` over the vault subtree, newest commit first, so the first time a
    path appears is its latest change. ~0.5s for this repo. Returns {} when the
    vault is not inside a git work tree, which leaves every file on the mtime
    fallback rather than undated.
    """
    try:
        top = subprocess.run(
            ["git", "-C", str(vault_path), "rev-parse", "--show-toplevel"],
            capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return {}
    if not top:
        return {}

    # Paths in the log are repo-relative; the caller keys on vault-relative.
    # realpath on both sides: `git rev-parse` resolves symlinks and macOS puts
    # /var behind a link to /private/var, so abspath alone yields a bogus "../.."
    # prefix and the map silently comes back empty.
    prefix = os.path.relpath(os.path.realpath(str(vault_path)), os.path.realpath(top))
    prefix = "" if prefix == "." else prefix + os.sep

    try:
        # quotepath=false keeps non-ASCII filenames literal instead of \303\251
        # escapes, which would never match a path built by rglob.
        out = subprocess.run(
            ["git", "-c", "core.quotepath=false", "-C", top, "log",
             "--format=%cs", "--name-only", "--no-renames", "--", str(prefix) or "."],
            capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return {}

    dates = {}
    current = None
    for line in out.splitlines():
        if not line:
            continue
        if re.fullmatch(r'\d{4}-\d{2}-\d{2}', line):
            # A merge commit prints its date with no file list, so date lines can
            # run consecutively; harmless, the next path just takes the newer one.
            current = line
            continue
        if current and line.startswith(prefix):
            dates.setdefault(line[len(prefix):], current)
    return dates


def scan_vault(vault_path):
    """Scan vault for all markdown files with metadata."""
    vault = Path(vault_path)
    git_dates = build_git_date_map(vault_path)
    files = []
    for md_file in sorted(vault.rglob("*.md")):
        rel = md_file.relative_to(vault)
        if str(rel).startswith('.'):
            continue
        # Skip dependency trees. wiki/node_modules is gitignored, so it is
        # invisible to every other tool here, but rglob walks it anyway: the
        # 2026-08-03 regen pulled in 103 LICENSE/README nodes from marked,
        # css-color, dom-selector and friends. The published 2026-07-28 build
        # has none, so this arrived with an npm install, not with a content
        # change — and it would recur silently on every future regen.
        if 'node_modules' in rel.parts:
            continue
        # Skip wiki/vault/ — it is a SYNCED COPY of the Summa 2026 project,
        # which parse_summa_vault() already contributes as the curated `summa`
        # group (day-dated, question-labelled, gold). Walking it here too put
        # the entire Summa corpus in the graph TWICE: 611 byte-identical pairs,
        # the shadow half grey and uncurated under group `root`, carrying ~30k
        # edges and inflating every degree and shared-reference weight.
        # Measured 2026-08-03; present in every build back to at least 07-28.
        # Safe only because presence in the curated layer now comes from the
        # filesystem rather than summa_index.json — before that fix this
        # exclusion would have silently dropped Day-001 and Day-035.
        if rel.parts and rel.parts[0] == 'vault':
            continue
        try:
            content = md_file.read_text(encoding='utf-8', errors='replace')
        except Exception:
            content = ""
        date = extract_date_from_filename(md_file.name)
        if not date:
            # mtime only for files git has never seen (untracked, or no repo).
            date = git_dates.get(str(rel)) or extract_date_from_mtime(str(md_file))
        refs = extract_references(content)
        files.append({
            "filepath": str(rel),
            "filename": md_file.name,
            "directory": get_directory_category(str(rel)),
            "date": date,
            "title": extract_title(content),
            "wikilinks": extract_wikilinks(content),
            "references": refs,
            # has_tags: distinct tag KINDS (finding/decision/cross/open/…) the
            # file references. Drives the left-panel "Content tags" cut section.
            "has_tags": has_tags_for_refs(refs),
            # Computed on FULL content (before the [:1500] truncation that
            # follows) so prose mentions deep in long architecture docs still
            # produce edges to the named thinker's wiki page.
            "thinker_mentions": extract_thinker_mentions(content),
            "size_bytes": len(content.encode('utf-8')),
            "content": truncate_at_boundary(content, CONTENT_CAP),
        })
    return files


def build_timeline(files):
    by_date = defaultdict(list)
    for f in files:
        by_date[f["date"]].append(f)
    timeline = []
    cumulative = 0
    for date in sorted(by_date.keys()):
        day_files = by_date[date]
        cumulative += len(day_files)
        dir_counts = defaultdict(int)
        for f in day_files:
            dir_counts[f["directory"]] += 1
        new_refs = set()
        for f in day_files:
            new_refs.update(f["references"])
        timeline.append({
            "date": date,
            "files_added": len(day_files),
            "cumulative_files": cumulative,
            "directories": dict(dir_counts),
            "new_references": sorted(new_refs),
            "files": [f["filepath"] for f in day_files],
        })
    return timeline


def _tradition_of(filepath):
    """Return 'levin', 'friston', etc. for a tradition file; None otherwise."""
    parts = Path(filepath).parts
    if len(parts) >= 2 and parts[0] == "traditions":
        return parts[1]
    return None


def _bridge_class(source_fp, target_fp):
    """Classify the edge as 'cross' (endpoints in different top-level buckets)
    or 'same' (both in same bucket). Bucket = top-level directory category, with
    each tradition counting as its own bucket so e.g. levin → friston is cross.
    Used to drive the dash/solid line-style in the Sociogram."""
    s_cat = get_directory_category(source_fp)
    t_cat = get_directory_category(target_fp)
    return "same" if s_cat == t_cat else "cross"


# Alternate spellings a human might bracket. Keys resolve through THINKER_PATHS,
# so this table only has to carry forms that are NOT the bare surname.
THINKER_ALIASES = {
    # participants:begin vault-aliases (generated from wiki/participants.json by scripts/sync_participants.py; do not hand-edit)
    "Michael Levin": "Levin",
    "Karl Friston": "Friston",
    "Donald Hoffman": "Hoffman",
    "Bernardo Kastrup": "Kastrup",
    "Iain McGilchrist": "McGilchrist",
    "Jeff Hawkins": "Hawkins",
    "Stephen Wolfram": "Wolfram",
    "Steven Wolfram": "Wolfram",
    "Sean Carroll": "Carroll",
    "Nima Arkani-Hamed": "Arkani-Hamed",
    "Barbara Fredrickson": "Fredrickson",
    "Eleonore Stump": "Stump",
    "Alasdair MacIntyre": "MacIntyre",
    "Richard Rohr": "Rohr",
    "N.T. Wright": "Wright",
    "NT Wright": "Wright",
    "N. T. Wright": "Wright",
    "Tom Loughran": "Loughran",
    "Thomas Loughran": "Loughran",
    "Chris Fields": "Fields",
    "Christopher Fields": "Fields",
    # participants:end vault-aliases
}


def _make_link_resolver(files):
    """Resolve the inner text of a [[wikilink]] to a vault filepath, or None.

    The shipped resolver was name_to_path[stem], first-wins, looked up against the
    RAW inner text. Measured 2026-08-24 on a 3,800-file vault, that silently dropped
    317 of 776 unique (file, link) pairs -- 41% of every wikilink in the vault -- in
    three distinct ways:

      1. PATH-QUALIFIED links never resolved. [[traditions/friston/wiki|Friston]]
         was looked up as the literal string "traditions/friston/wiki", which
         matches no stem. 96 dropped.
      2. SURNAME links never resolved. [[Kastrup]], [[Friston]], [[Levin]] --
         127 occurrences -- even though THINKER_PATHS already holds exactly that
         mapping and the MENTION path already uses it. A bracketed surname is an
         authored assertion, not a prose mention.
      3. STEM COLLISIONS misrouted silently. 304 stems shadow 374 files; `wiki`
         and `prs_triplets` collide FIFTEEN ways each.

    DO NOT "fix" case 1 by stripping a path-qualified link to its stem. That makes
    all fifteen [[traditions/X/wiki]] links resolve to traditions/arkanihamed/wiki.md
    -- first alphabetically -- converting a silent DROP into a silent fifteen-way
    MISROUTE, which is strictly worse. Ambiguity must REFUSE, not guess.
    test_wikilink_resolver.py asserts exactly that and will fail if this is undone.

    Order, each step narrower than a bare stem lookup:
        exact relpath -> exact relpath + ".md" -> thinker name -> UNIQUE stem -> None
    """
    by_relpath = {f["filepath"] for f in files}
    by_stem = defaultdict(list)
    for f in files:
        by_stem[Path(f["filename"]).stem].append(f["filepath"])
    stats = Counter()

    def resolve(link):
        # Drop any #heading anchor; the alias after | is already stripped by the
        # extract_wikilinks regex.
        text = link.split("#", 1)[0].strip()
        if not text:
            stats["empty"] += 1
            return None
        for cand in (text, text + ".md"):
            if cand in by_relpath:
                stats["exact_path"] += 1
                return cand
        thinker = THINKER_PATHS.get(THINKER_ALIASES.get(text, text))
        if thinker and thinker in by_relpath:
            stats["thinker_name"] += 1
            return thinker
        if "/" in text:
            # A path was given and no such file exists. Falling through to a stem
            # lookup here is the misroute described above.
            stats["path_no_such_file"] += 1
            return None
        hits = by_stem.get(text)
        if not hits:
            stats["no_such_stem"] += 1
            return None
        if len(hits) > 1:
            stats["ambiguous_stem"] += 1
            return None
        stats["unique_stem"] += 1
        return hits[0]

    return resolve, stats


# ── LEVEL-2 SIGNAL EDGES ───────────────────────────────────────────────────
# The Level-2 stream (prototypes/signals_grown.json) holds dated, weighted,
# pair-typed cross-tradition ASSERTIONS harvested from each card's
# "## Cross-Tradition Signals" section. The Sociogram carried none of them: two
# pipelines read the same prose and neither knew the other existed. This wires
# them in as a fourth edge type.
#
# WIRING (Tom's ruling 2026-08-24): card -> tradition A and card -> tradition B,
# not tradition <-> tradition. A card that bridges four traditions then reads as
# depth 4, which is the question the depth axis asks; a direct tradition-to-
# tradition edge leaves per-file bridging flat at zero for every other file.
#
# ONLY source == "card" signals are wired. The other 234 (source "index" and
# "finding") carry no card and would have to hang off master/cross_program_
# index.md and flags/pattern_detector_findings.md -- which puts those two
# INVENTORIES at the top of the depth ceiling (13 and 11 against a card ceiling
# of 10). That is precisely the failure registered in advance in
# handoffs/level2-signal-edges.md: "if the ceiling refills with index files and
# agendas, the wiring is measuring coverage again and the exercise has failed."
# They are counted and reported, not drawn.
SIGNALS_REL = os.path.join("..", "prototypes", "signals_grown.json")
MANIFEST_REL = os.path.join("..", "prototypes", "backlog", "backlog_manifest.json")

_PROPOSAL_ID_RE = re.compile(r"^proposal_id:\s*(PROP-[0-9A-Za-z-]+)", re.M)
_XT_SECTION_RE = re.compile(r"##+\s*Cross-?Tradition Signals(.*?)(?=\n##\s|\Z)", re.S | re.I)


def _norm_ws(s):
    return re.sub(r"\s+", " ", s or "").strip().lower()


def _card_claimants(vault_path):
    """card id -> [vault-relative path, ...] for every file whose frontmatter
    declares that proposal_id. The id is NOT unique: 11 of the 250 source cards
    are claimed by more than one document (three of them by six), a survival of
    the pending/ ID race. Callers must handle the ambiguity, not assume it away."""
    claims = defaultdict(list)
    for dirpath, dirnames, filenames in os.walk(vault_path):
        dirnames[:] = [d for d in dirnames if not d.startswith('.')]
        for fn in filenames:
            if not fn.endswith(".md"):
                continue
            full = os.path.join(dirpath, fn)
            try:
                with open(full, "r", encoding="utf-8", errors="ignore") as fh:
                    head = fh.read(1500)
            except OSError:
                continue
            m = _PROPOSAL_ID_RE.search(head)
            if m:
                claims[m.group(1)].append(os.path.relpath(full, vault_path))
    return claims


def _resolve_card_files(vault_path, fp_set, card_ids, records_by_card):
    """card id -> vault-relative file, for the cards we can settle.

    Order, strongest provenance first:
      1. the backlog manifest's `file` -- the path harvest_signals.py actually
         read, so it is provenance rather than inference;
      2. a single claiming document (inbox/X.md and its inbox/proposals/**/X.md
         copy are ONE document; the proposals copy is preferred as the node);
      3. among several claimants, the one whose Cross-Tradition Signals section
         literally contains this card's signal prose;
      4. refuse.

    Refusing is the point. Guessing here would reintroduce exactly the silent
    misroute the wikilink resolver fix removed -- and at six-way odds.
    """
    resolved, how, refused = {}, Counter(), []
    manifest_path = os.path.join(vault_path, MANIFEST_REL)
    man = {}
    if os.path.isfile(manifest_path):
        try:
            with open(manifest_path, "r", encoding="utf-8") as fh:
                for row in json.load(fh):
                    if row.get("card") and row.get("file"):
                        man.setdefault(row["card"], row["file"])
        except (OSError, ValueError):
            pass
    claims = _card_claimants(vault_path)
    for cid in card_ids:
        f = man.get(cid)
        if f and f in fp_set:
            resolved[cid] = f
            how["manifest"] += 1
            continue
        by_doc = defaultdict(list)
        for rel in claims.get(cid, []):
            by_doc[os.path.basename(rel)].append(rel)
        if not by_doc:
            how["no_claimant"] += 1
            continue
        if len(by_doc) == 1:
            cands = next(iter(by_doc.values()))
            pick = _prefer_proposal_copy(cands, fp_set)
            if pick:
                resolved[cid] = pick
                how["unique_claimant"] += 1
            else:
                how["claimant_not_a_node"] += 1
            continue
        hits = Counter()
        for base, cands in by_doc.items():
            body = ""
            for rel in cands:
                try:
                    with open(os.path.join(vault_path, rel), "r", encoding="utf-8", errors="ignore") as fh:
                        m = _XT_SECTION_RE.search(fh.read())
                except OSError:
                    continue
                if m:
                    body += _norm_ws(m.group(1))
            for rec in records_by_card.get(cid, []):
                probe = _norm_ws(rec.get("text"))[:60]
                if probe and probe in body:
                    hits[base] += 1
        best = [b for b, n in hits.items() if n == max(hits.values())] if hits else []
        if len(best) == 1:
            pick = _prefer_proposal_copy(by_doc[best[0]], fp_set)
            if pick:
                resolved[cid] = pick
                how["text_match"] += 1
                continue
        how["ambiguous_card"] += 1
        refused.append(cid)
    return resolved, how, refused


def _prefer_proposal_copy(cands, fp_set):
    """inbox/proposals/**/X.md is the reviewed card; inbox/X.md is its intake
    twin. Same document, so prefer the proposals copy as the graph node."""
    live = [c for c in cands if c in fp_set]
    if not live:
        return None
    props = sorted(c for c in live if c.startswith(os.path.join("inbox", "proposals")))
    return props[0] if props else sorted(live)[0]


_TRADITION_KEY_RE = re.compile(r"^tradition_key:\s*(\w+)", re.M)


def _home_tradition(vault_path, rel):
    """The tradition the card itself belongs to. Every card carries at least one
    signal naming its own thinker, so each card emits exactly one edge to its own
    tradition page. That edge is real but it is not a REACH -- flagging it lets a
    depth measure count traditions reached by someone's judgment without the
    automatic +1. Uniform across all 249 cards, so it shifts no ranking."""
    try:
        with open(os.path.join(vault_path, rel), "r", encoding="utf-8", errors="ignore") as fh:
            m = _TRADITION_KEY_RE.search(fh.read(1500))
    except OSError:
        return None
    return m.group(1) if m else None


def build_signal_edges(vault_path, files):
    """Level-2 assertions as card->tradition edges. Returns [] when the stream
    is absent, so a vault without prototypes/ still builds."""
    signals_path = os.path.join(vault_path, SIGNALS_REL)
    if not os.path.isfile(signals_path):
        sys.stderr.write("signal edges: %s absent -- layer skipped\n" % signals_path)
        return []
    try:
        with open(signals_path, "r", encoding="utf-8") as fh:
            signals = json.load(fh)
    except (OSError, ValueError) as exc:
        sys.stderr.write("signal edges: cannot read stream (%s) -- layer skipped\n" % exc)
        return []

    fp_set = {f["filepath"] for f in files}
    by_source = Counter(r.get("source", "?") for r in signals)
    cards = [r for r in signals if r.get("source") == "card" and r.get("card")]
    records_by_card = defaultdict(list)
    for r in cards:
        records_by_card[r["card"]].append(r)
    resolved, how, refused = _resolve_card_files(vault_path, fp_set, sorted(records_by_card), records_by_card)

    agg, skipped, home_of = {}, Counter(), {}
    for rec in cards:
        src = resolved.get(rec["card"])
        if not src:
            skipped["unresolved_card"] += 1
            continue
        for thinker in (rec.get("a"), rec.get("b")):
            target = THINKER_PATHS.get(thinker)
            if not target or target not in fp_set:
                skipped["no_tradition_node"] += 1
                continue
            if target == src:
                skipped["self_target"] += 1
                continue
            if src not in home_of:
                home_of[src] = _home_tradition(vault_path, src)
            key = (src, target)
            cur = agg.get(key)
            w = float(rec.get("weight") or 0.0)
            if cur is None:
                agg[key] = {
                    "source": src, "target": target, "type": "signal",
                    "weight": w,
                    "strength": rec.get("strength") or "Unlabeled",
                    "date": rec.get("date") or "",
                    "text": truncate_at_boundary(rec.get("text") or "", 300),
                    "card": rec["card"],
                    "count": 1,
                    "home": Path(target).parts[1] == home_of.get(src),
                    "bridge": _bridge_class(src, target),
                }
            else:
                cur["count"] += 1
                if rec.get("date") and (not cur["date"] or rec["date"] < cur["date"]):
                    cur["date"] = rec["date"]
                if w > cur["weight"]:
                    cur["weight"] = w
                    cur["strength"] = rec.get("strength") or "Unlabeled"
                    cur["text"] = truncate_at_boundary(rec.get("text") or "", 300)

    sys.stderr.write(
        "signal edges: stream %d (%s) | cards %d in %d source-cards | resolved %s | "
        "skipped %s | pairs %d\n" % (
            len(signals), dict(sorted(by_source.items())), len(cards), len(records_by_card),
            dict(sorted(how.items())), dict(sorted(skipped.items())), len(agg)))
    sys.stderr.write("signal edges: %d of them link a card to its OWN tradition (flagged home=true)\n"
                     % sum(1 for e in agg.values() if e["home"]))
    if refused:
        sys.stderr.write("signal edges: REFUSED as ambiguous (>1 claiming document, no text match): %s\n"
                         % ", ".join(sorted(refused)))
    return list(agg.values())


def build_connections(files):
    resolve_link, LINK_RESOLVE_STATS = _make_link_resolver(files)
    wikilink_edges = []
    # (source, target) pairs carried by an AUTHORED link. Used below to stop a
    # bracketed [[Kastrup]] from also firing a thinker-mention edge for the same
    # pair -- the surname matches both paths, and double-counting it would let one
    # authored act contribute at type_w 3.0 AND 2.0.
    authored_pairs = set()
    for f in files:
        for link in f["wikilinks"]:
            target = resolve_link(link)
            # Self-targets are new with thinker-name resolution: traditions/levin/
            # wiki.md contains [[Levin]], which now resolves to itself. A self-loop
            # is meaningless under the force layout.
            if target and target != f["filepath"]:
                wikilink_edges.append({
                    "source": f["filepath"], "target": target,
                    "type": "wikilink",
                    "bridge": _bridge_class(f["filepath"], target),
                })
                authored_pairs.add((f["filepath"], target))
    sys.stderr.write("wikilink resolution: %s\n" % dict(sorted(LINK_RESOLVE_STATS.items())))

    fp_set = {f["filepath"] for f in files}

    # PRS-DELTA (a) — sibling edges: traditions/<X>/prs_triplets.md ↔ traditions/<X>/wiki.md
    sibling_edges = []
    for f in files:
        trad = _tradition_of(f["filepath"])
        if trad and Path(f["filepath"]).name == "wiki.md":
            sibling = f"traditions/{trad}/prs_triplets.md"
            if sibling in fp_set:
                sibling_edges.append({
                    "source": f["filepath"], "target": sibling,
                    "type": "wikilink",
                    "subtype": "sibling",
                    "bridge": "same",
                })
    wikilink_edges.extend(sibling_edges)

    # ── PASS C: SUMMA-SPECIFIC STRUCTURAL EDGES ──
    # Day-continuity: Day-N synthesis → Day-(N+1) synthesis. Treats the Summa
    # commentary as a temporal spine so the day cluster has internal cohesion
    # without relying solely on shared-ID coincidence.
    # Question-continuity: within a single Question that spans multiple days,
    # each adjacent pair of days gets an edge. Q.5 covers Days 4 and 5, etc.
    # Both are wikilink-typed so they survive Score-mode reranking with strong
    # priority and are visually unambiguous (gold).
    summa_synth = [f for f in files if f.get("summa_kind") == "synthesis" and f.get("summa_day") is not None]
    summa_synth_by_day = {f["summa_day"]: f for f in summa_synth}
    for day in sorted(summa_synth_by_day.keys()):
        nxt = summa_synth_by_day.get(day + 1)
        if nxt:
            wikilink_edges.append({
                "source": summa_synth_by_day[day]["filepath"],
                "target": nxt["filepath"],
                "type": "wikilink",
                "subtype": "summa-day-continuity",
                "bridge": "same",
            })

    # Transcript↔synthesis pair edges. One per day. Pulls the Habash transcript
    # node and its contemporary commentary into the same visual clump under the
    # force layout, and lets edge-click surface both in the read panel.
    for f in files:
        if f.get("summa_kind") == "transcript":
            pair = f.get("summa_pair_synthesis")
            if pair and pair in fp_set:
                wikilink_edges.append({
                    "source": f["filepath"],
                    "target": pair,
                    "type": "wikilink",
                    "subtype": "summa-transcript-pair",
                    "bridge": "same",
                })
    # Question-continuity. Group day-files by question; within each question's
    # day list, link adjacent days. (Avoids double-linking with day-continuity
    # because we use a separate seen-set.)
    summa_q_to_days = defaultdict(list)
    for f in summa_synth:
        for q in f.get("summa_questions", []):
            summa_q_to_days[q].append(f["summa_day"])
    seen_q_pairs = set()
    for q, day_list in summa_q_to_days.items():
        ds = sorted(set(day_list))
        for i in range(len(ds) - 1):
            a, b = ds[i], ds[i + 1]
            if (a, b) in seen_q_pairs:
                continue
            seen_q_pairs.add((a, b))
            # Skip if already covered by day-continuity (a + 1 == b)
            if a + 1 == b:
                continue
            sa = summa_synth_by_day.get(a)
            sb = summa_synth_by_day.get(b)
            if sa and sb:
                wikilink_edges.append({
                    "source": sa["filepath"],
                    "target": sb["filepath"],
                    "type": "wikilink",
                    "subtype": "summa-question-continuity",
                    "bridge": "same",
                    "question": q,
                })

    # Thinker-mention edges: bridge prose mentions of a surname back to the
    # tradition wiki page. Architecture/inbox/etc. → tradition is the dominant
    # path. Traditions are now ALSO allowed as sources, but only when targeting
    # a DIFFERENT tradition — that's the inter-tradition dialogue signal that
    # otherwise lived only as cross-arcs in the 3D PRS view.
    mention_edges = []
    for f in files:
        src_trad = _tradition_of(f["filepath"])
        for target in f.get("thinker_mentions", []):
            if target not in fp_set or target == f["filepath"]:
                continue
            tgt_trad = _tradition_of(target)
            # Skip same-tradition self-targeting (don't connect levin/wiki.md to
            # itself when it mentions "Levin"; don't connect levin/prs_triplets.md
            # to levin/wiki.md as a mention — sibling edge handles that).
            if src_trad and src_trad == tgt_trad:
                continue
            if (f["filepath"], target) in authored_pairs:
                # An authored [[Surname]] already carries this pair at type_w 3.0.
                continue
            mention_edges.append({
                "source": f["filepath"], "target": target,
                "type": "thinker_mention",
                "bridge": _bridge_class(f["filepath"], target),
            })

    ref_to_files = defaultdict(list)
    for f in files:
        for ref in f["references"]:
            ref_to_files[ref].append(f["filepath"])
    reference_edges = []
    # Sliding window 25 (was 5) so tradition files (alphabetically late) actually
    # reach the architecture neighbors that share their IDs.
    for ref, ref_files in ref_to_files.items():
        if len(ref_files) > 1:
            for i in range(len(ref_files)):
                for j in range(i + 1, min(len(ref_files), i + 25)):
                    s, t = ref_files[i], ref_files[j]
                    reference_edges.append({
                        "source": s, "target": t,
                        "type": "shared_reference",
                        "reference": ref,
                        "bridge": _bridge_class(s, t),
                    })
    return {
        "wikilink_edges": wikilink_edges,
        "mention_edges": mention_edges,
        "reference_edges": reference_edges,
        "references_by_code": {k: v for k, v in sorted(ref_to_files.items())},
    }


def parse_summa_vault(summa_path):
    """Parse a Summa Theologiae vault (separate repo) and return file-node entries
    that integrate into the C2A2 graph as the 'summa' group.

    The Summa vault has a different structure from the C2A2 wiki:
      <vault>/refs/summa_index.json   — article→day mapping
      <vault>/synthesis/Day-NNN - <Title> - Contemporary.md  — commentary nodes
      <vault>/transcripts/Day-NNN - <Title>.md              — raw transcripts

    We treat each synthesis file as a node (one per day; ~50 days at full
    coverage). Existing edge logic (build_connections) automatically produces
    Summa↔C2A2 edges via shared IDs (PRS-NN, FINDING-NN, CROSS-NN, etc.) and
    via thinker-name mentions in the synthesis prose. Transcripts could become
    nodes too in a future pass, but synthesis carries the substantive
    cross-tradition signal and keeps the Summa-side node count modest.
    """
    summa_root = Path(summa_path)
    if not summa_root.is_dir():
        print(f"Warning: --summa path {summa_path} does not exist; skipping",
              file=sys.stderr)
        return []

    index_path = summa_root / "refs" / "summa_index.json"
    if not index_path.exists():
        print(f"Warning: Summa index not found at {index_path}; skipping",
              file=sys.stderr)
        return []

    try:
        index = json.loads(index_path.read_text(encoding="utf-8"))
    except Exception as e:
        print(f"Warning: failed to parse Summa index: {e}", file=sys.stderr)
        return []

    # PRESENCE COMES FROM THE FILESYSTEM, LABELLING FROM THE INDEX.
    #
    # This used to iterate the index: nodes existed only for synthesis files
    # named by some article entry. That silently deleted any day the index had
    # not mapped — on 2026-08-03, Day-001 (Introduction) and Day-035 (Genesis)
    # were on disk but absent from the graph, and the only reason they appeared
    # at all was the duplicate wiki/vault/ copy this layer is meant to replace.
    # A day that exists as a file is a day; the index decides what to CALL it,
    # not whether it is there. Every file parses a Day-NNN (307 each in
    # synthesis/ and transcripts/, days 1..307, no duplicates), so keying on the
    # filename is unambiguous.
    by_day = defaultdict(list)
    for article_key, entry in index.items():
        day_no = entry.get("day")
        if day_no is not None:
            by_day[day_no].append(entry)

    def day_of(path):
        m = re.match(r"Day-(\d+)", path.name)
        return int(m.group(1)) if m else None

    synth_files = {}
    synth_dir = summa_root / "synthesis"
    if synth_dir.is_dir():
        for p in sorted(synth_dir.glob("*.md")):
            d = day_of(p)
            if d is not None:
                synth_files[d] = p

    transcript_files = {}
    tr_dir = summa_root / "transcripts"
    if tr_dir.is_dir():
        for p in sorted(tr_dir.glob("*.md")):
            d = day_of(p)
            if d is not None:
                transcript_files[d] = p

    nodes = []
    # We also annotate each synthesis node with its day + question numbers so
    # build_connections() can produce day-continuity and question-continuity
    # edges later. Stored under the JSON `summa_meta` field; not used by C2A2
    # logic, only by Summa-specific edge construction.
    for day in sorted(synth_files):
        synth_full = synth_files[day]
        try:
            content = synth_full.read_text(encoding="utf-8", errors="replace")
        except Exception:
            content = ""

        entries = by_day.get(day, [])
        tr_path = transcript_files.get(day)
        transcript_rel = ("transcripts/" + tr_path.name) if tr_path else None
        synth_rel = "synthesis/" + synth_full.name
        node_date = ""
        if transcript_rel:
            node_date = extract_fetched_at(summa_root / transcript_rel)

        node_path = f"summa/{synth_rel}"
        # Distinct question numbers covered by this synthesis day
        questions = sorted({
            e.get("question") for e in entries if e.get("question") is not None
        })

        # Title format: "Contemporary commentary on Summa Question N" (singular)
        # or "Contemporary commentary on Summa Questions N, M" (multi-question).
        # Days the index does not map (Day-001 Introduction, Day-035 Genesis)
        # have no question numbers, so they fall back to the document's own H1,
        # which is far more informative than a bare "Day 035". Every day that
        # IS mapped still gets the question-numbered title, so no existing
        # label changes.
        if questions:
            if len(questions) == 1:
                title = f"Contemporary commentary on Summa Question {questions[0]}"
            else:
                qs_str = ", ".join(str(q) for q in questions)
                title = f"Contemporary commentary on Summa Questions {qs_str}"
        else:
            title = extract_title(content) or f"Day {day:03d}"

        synth_refs = extract_references(content)
        nodes.append({
            "filepath": node_path,
            "filename": synth_full.name,
            "directory": "summa",
            "date": node_date,  # transcript `fetched_at` = Gregorian date Tom engaged Day N
            "title": title,
            "wikilinks": extract_wikilinks(content),
            "references": synth_refs,
            "has_tags": has_tags_for_refs(synth_refs),
            "thinker_mentions": extract_thinker_mentions(content),
            "size_bytes": len(content.encode("utf-8")),
            "content": truncate_at_boundary(content, CONTENT_CAP),
            # Summa-specific metadata for Pass-C edge construction
            "summa_kind": "synthesis",
            "summa_day":  day,
            "summa_questions": questions,
        })

    # PASS B — Habash transcripts. One node per day, paired 1:1 with the
    # synthesis node above. We iterate the same `by_synth` keys so coverage
    # tracks the index (and quietly skip days whose transcript file isn't
    # on disk yet). Each transcript node carries the same fetched_at date as
    # its synthesis (they share that field by construction), so the slider
    # treats the pair as a coupled point on the Gregorian axis.
    for day in sorted(transcript_files):
        tr_full = transcript_files[day]
        transcript_rel = "transcripts/" + tr_full.name
        # Pair to the same day's synthesis. A transcript with no synthesis on
        # disk still becomes a node (it exists), just an unpaired one.
        synth_partner = synth_files.get(day)
        entries = by_day.get(day, [])
        try:
            tr_content = tr_full.read_text(encoding="utf-8", errors="replace")
        except Exception:
            tr_content = ""

        questions = sorted({
            e.get("question") for e in entries if e.get("question") is not None
        })
        tr_date = extract_fetched_at(tr_full)
        # Title: prefer the Habash video title from frontmatter; fall back to
        # filename stem. Prefix marks it as a transcript in node-card displays.
        fm_title = extract_frontmatter_title(tr_content)
        if fm_title:
            tr_title = f"Habash transcript: {fm_title}"
        else:
            tr_title = f"Habash transcript: {tr_full.stem}"

        tr_refs = extract_references(tr_content)
        nodes.append({
            "filepath": f"summa/{transcript_rel}",
            "filename": tr_full.name,
            "directory": "summa",
            "date": tr_date,
            "title": tr_title,
            "wikilinks": extract_wikilinks(tr_content),
            "references": tr_refs,
            "has_tags": has_tags_for_refs(tr_refs),
            "thinker_mentions": extract_thinker_mentions(tr_content),
            "size_bytes": len(tr_content.encode("utf-8")),
            "content": truncate_at_boundary(tr_content, CONTENT_CAP),
            "summa_kind": "transcript",
            "summa_day":  day,
            "summa_questions": questions,
            # Carry the paired synthesis filepath so PASS C edge-building can
            # emit a transcript↔synthesis edge without re-grouping by day.
            # None when this day has a transcript but no synthesis on disk;
            # build_connections() already skips pairs it cannot resolve.
            "summa_pair_synthesis": (
                f"summa/synthesis/{synth_partner.name}" if synth_partner else None
            ),
        })

    # PASS C — also include refs/*.md as Summa nodes. The most important is
    # `refs/Karpathy wiki bridges.md` which explicitly cross-walks Summa days
    # to C2A2 PRS triplets and traditions; it'll act as a hub node bridging
    # the two vaults. Other refs files (e.g. genealogy maps) join too.
    refs_dir = summa_root / "refs"
    if refs_dir.is_dir():
        for ref_md in sorted(refs_dir.glob("*.md")):
            try:
                content = ref_md.read_text(encoding="utf-8", errors="replace")
            except Exception:
                content = ""
            node_path = f"summa/refs/{ref_md.name}"
            ref_refs = extract_references(content)
            nodes.append({
                "filepath": node_path,
                "filename": ref_md.name,
                "directory": "summa",
                "date": "",
                "title": extract_title(content) or ref_md.stem,
                "wikilinks": extract_wikilinks(content),
                "references": ref_refs,
                "has_tags": has_tags_for_refs(ref_refs),
                "thinker_mentions": extract_thinker_mentions(content),
                "size_bytes": len(content.encode("utf-8")),
                "content": truncate_at_boundary(content, CONTENT_CAP),
                "summa_kind": "refs",
                "summa_day": None,
                "summa_questions": [],
            })

    return nodes


def parse_tradition_summaries(vault_path):
    """Pull the **Summary ...** block from each traditions/<key>/wiki.md and
    merge any non-thinker briefs from traditions/_extra_summaries.json.

    Returns a dict keyed to match COLORS group keys, e.g.
    {'traditions/levin': '<text>', 'summa': '<text>',
     '__tradition_concept__': '<text>'}. The summary block runs from the line
    starting '**Summary' up to (but not including) the next '## ' heading.
    This is the single source of truth for the Sociogram '?' pop-ups."""
    summaries = {}
    trad_root = os.path.join(vault_path, 'traditions')
    if not os.path.isdir(trad_root):
        return summaries
    for slug in sorted(os.listdir(trad_root)):
        wiki = os.path.join(trad_root, slug, 'wiki.md')
        if not os.path.isfile(wiki):
            continue
        with open(wiki, encoding='utf-8', errors='ignore') as fh:
            lines = fh.readlines()
        collecting = False
        buf = []
        for ln in lines:
            if ln.lstrip().startswith('**Summary'):
                collecting = True
                continue
            if collecting and ln.startswith('## '):
                break
            if collecting:
                buf.append(ln)
        text = ''.join(buf).strip()
        if text:
            summaries['traditions/' + slug] = text
    # Non-thinker briefs (Summa/Aquinas, the Tradition-concept meta pop-up).
    # Obsidian ignores .json, so this file is safe to keep inside the vault.
    extra_path = os.path.join(trad_root, '_extra_summaries.json')
    if os.path.isfile(extra_path):
        try:
            with open(extra_path, encoding='utf-8') as fh:
                extra = json.load(fh)
            for k, v in extra.items():
                if isinstance(v, str) and v.strip():
                    summaries[k] = v.strip()
        except (ValueError, OSError) as err:
            print(f"Warning: could not read {extra_path}: {err}", file=sys.stderr)
    return summaries


def _parse_args(argv):
    """Tiny CLI parser. Positional arg = primary vault. --summa <path> = optional
    second vault (Summa Theologiae companion). Returns (vault_path, summa_path)."""
    vault_path = None
    summa_path = None
    i = 1
    while i < len(argv):
        a = argv[i]
        if a == "--summa" and i + 1 < len(argv):
            summa_path = argv[i + 1]
            i += 2
        elif a.startswith("--"):
            print(f"Unknown flag: {a}", file=sys.stderr)
            sys.exit(2)
        else:
            if vault_path is None:
                vault_path = a
            else:
                print(f"Unexpected arg: {a}", file=sys.stderr)
                sys.exit(2)
            i += 1
    return vault_path, summa_path


def main():
    if len(sys.argv) < 2:
        print("Usage: python3 extract_vault_data.py /path/to/vault [--summa /path/to/summa/vault]",
              file=sys.stderr)
        sys.exit(1)

    vault_path, summa_path = _parse_args(sys.argv)
    if not vault_path or not os.path.isdir(vault_path):
        print(f"Error: primary vault {vault_path} is not a directory", file=sys.stderr)
        sys.exit(1)

    # Core scan of the C2A2 wiki
    files = scan_vault(vault_path)

    # Optional: append Summa nodes if --summa was given. They join the same
    # `files` list so existing edge construction (shared-IDs, thinker-mentions)
    # automatically produces Summa↔C2A2 edges.
    if summa_path:
        summa_nodes = parse_summa_vault(summa_path)
        if summa_nodes:
            print(f"Summa: added {len(summa_nodes)} nodes (transcripts + synthesis + refs) from {summa_path}",
                  file=sys.stderr)
            files.extend(summa_nodes)

    timeline = build_timeline(files)
    connections = build_connections(files)
    connections["signal_edges"] = build_signal_edges(vault_path, files)

    # SEMANTIC EXTRACTION — the deep stuff
    changelogs = parse_changelogs(vault_path)
    findings = parse_findings(vault_path)
    decisions = parse_decisions(vault_path)
    crosses = parse_cross_connections(vault_path)
    cowork_summaries = parse_cowork_summary(vault_path)
    tradition_summaries = parse_tradition_summaries(vault_path)

    # Metadata
    dates = [f["date"] for f in files]
    directories = sorted(set(f["directory"] for f in files))
    all_refs = set()
    for f in files:
        all_refs.update(f["references"])
    ref_type_counts = defaultdict(int)
    for ref in all_refs:
        ref_type_counts[ref.split('-')[0]] += 1

    output = {
        "metadata": {
            "extraction_date": datetime.now().isoformat(),
            "vault_path": vault_path,
            "total_files": len(files),
            "date_range": {
                "start": min(dates) if dates else None,
                "end": max(dates) if dates else None,
            },
            "directories": directories,
            "reference_type_counts": dict(ref_type_counts),
            "total_references": len(all_refs),
        },
        "files": files,
        "timeline": timeline,
        "connections": connections,
        # SEMANTIC CONTENT
        "changelogs": changelogs,
        "findings": findings,
        "decisions": decisions,
        "cross_connections": crosses,
        "cowork_summaries": cowork_summaries,
        "tradition_summaries": tradition_summaries,
    }

    json.dump(output, sys.stdout, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    main()
