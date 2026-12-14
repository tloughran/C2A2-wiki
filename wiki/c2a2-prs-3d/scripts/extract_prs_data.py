#!/usr/bin/env python3
"""
extract_prs_data.py — Extract PRS-triplet visualization data from the C2A2 vault.

Emits a single JSON bundle (PRS_TRIPLETS, CROSS_CONNECTIONS, FINDINGS, COILS,
plus the THINKER_* maps and a summary) that generate_prs_3d.py injects into
prs_3d.html.

Design notes / standing decisions (2026-05-19):
  * pub_year is NOT stored in the source markdown. We source it, in order:
      1. carry-forward map (existing values baked into the prior prs_3d.html)
      2. citation year regex-extracted from the Resource text
      3. fall back to the Date-Added year  -> recorded as a FALLBACK (fail loud)
    The merged map is written to master/prs_pub_years.json so it is inspectable,
    hand-editable, and stable across nightly runs.
  * COILS (synergistic coils) are derived deterministically as the
    structural-bridge subset of the canonical cross-program connections.
Usage:
  python3 extract_prs_data.py <vault_root> [--carryforward carryforward_pub_years.json] \
      [--out prs_data.json]
"""
import argparse
import datetime
import json
import os
import re
import sys
import unicodedata

# NOTE: these three maps are preserved verbatim from the prior prs_3d.html so the
# discipline-wedge layout and colors stay identical across regenerations.
THINKER_COLORS = {
    # participants:begin prs3d-colors (generated from wiki/participants.json by scripts/sync_participants.py; do not hand-edit)
    "levin": "#C45B5B",
    "friston": "#5A8EAF",
    "hoffman": "#C08B3E",
    "kastrup": "#8B5DAB",
    "mcgilchrist": "#3D9E89",
    "hawkins": "#B87D3E",
    "wolfram": "#4A5E6D",
    "carroll": "#4E8A5E",
    "arkanihamed": "#A85D3A",
    "fredrickson": "#C47A9A",
    "stump": "#A8923A",
    "rohr": "#9A7A5A",
    "wright": "#5A72A8",
    "macintyre": "#7A6B8A",
    "loughran": "#4A8A7A",
    "fields": "#7C8F3E",
    # participants:end prs3d-colors
    "master": "#C9A84C",
}
THINKER_DISPLAY = {
    # participants:begin prs3d-display (generated from wiki/participants.json by scripts/sync_participants.py; do not hand-edit)
    "levin": "Levin",
    "friston": "Friston",
    "hoffman": "Hoffman",
    "kastrup": "Kastrup",
    "mcgilchrist": "McGilchrist",
    "hawkins": "Hawkins",
    "wolfram": "Wolfram",
    "carroll": "Carroll",
    "arkanihamed": "Arkani-Hamed",
    "fredrickson": "Fredrickson",
    "stump": "Stump",
    "rohr": "Rohr",
    "wright": "Wright",
    "macintyre": "MacIntyre",
    "loughran": "Loughran",
    "fields": "Fields",
    # participants:end prs3d-display
    "master": "C2A2 Master",
}
# Primary discipline per tradition (drives the Disciplines cut-axis).
THINKER_DISC = {
    # participants:begin prs3d-disc (generated from wiki/participants.json by scripts/sync_participants.py; do not hand-edit)
    "levin": "Developmental Biology",
    "friston": "Computational Neuroscience",
    "hoffman": "Cognitive Science",
    "kastrup": "Philosophy of Mind",
    "mcgilchrist": "Neuropsychiatry",
    "hawkins": "Computational Neuroscience",
    "wolfram": "Mathematical Physics",
    "carroll": "Theoretical Physics",
    "arkanihamed": "Theoretical Physics",
    "fredrickson": "Positive Psychology",
    "stump": "Analytic Theology",
    "rohr": "Contemplative Theology",
    "wright": "Historical Theology",
    "macintyre": "Moral Philosophy",
    "loughran": "Systems Integration",
    "fields": "Information Physics",
    # participants:end prs3d-disc
    "master": "Systems Integration",
}

# Substrings that mark a cross-connection as a synergistic coil (a shared
# Resource bridging multiple Problem->Solution chains across traditions).
COIL_MARKERS = (
    "structural analog", "structural homolog", "structural identit",
    "structural equivalen", "structural bridge", "explanatory bridge",
    "architectural homolog", "formal equivalen", "formal chain",
    "mechanistic bridge", "isomorph", "structural homo", "deep structural",
    "post-spacetime_convergence", "ontological_convergence",
    "structural_bridge", "bridge_candidate", "bridge_upgrade",
)

YEAR_RE = re.compile(r"\b(1[5-9]\d\d|20[0-2]\d)\b")
CUR_YEAR = datetime.date.today().year


def parse_blocks(text, id_prefix, allow_unindented=False):
    """Yield (id_num, {field: value}) blocks for lines like '<PREFIX>-NN:'.
    Triplet/cross fields are indented; the findings file is NOT, so pass
    allow_unindented=True there (otherwise its fields parse as empty)."""
    head = re.compile(r"^" + re.escape(id_prefix) + r"-(\d+)\s*:\s*$")
    indent = r"\s{0,4}" if allow_unindented else r"\s{1,4}"
    field = re.compile(r"^" + indent + r"([A-Za-z][A-Za-z /]*?):\s*(.*)$")
    cur_id, cur, last_key = None, None, None
    for raw in text.splitlines():
        m = head.match(raw)
        if m:
            if cur_id is not None:
                yield cur_id, cur
            cur_id, cur, last_key = m.group(1), {}, None
            continue
        if cur is None:
            continue
        fm = field.match(raw)
        if fm:
            last_key = fm.group(1).strip().lower()
            cur[last_key] = fm.group(2).strip()
        elif last_key and raw.strip():
            cur[last_key] += " " + raw.strip()
        elif not raw.strip():
            last_key = None
    if cur_id is not None:
        yield cur_id, cur


def derive_pub_year(resource, date_added):
    """Citation year from Resource text; else Date-Added year. Returns (year, is_fallback)."""
    cands = [int(y) for y in YEAR_RE.findall(resource or "") if int(y) <= CUR_YEAR]
    if cands:
        # Prefer a year in a citation-like context (", YYYY" or "(... YYYY)").
        cited = [int(y) for y in re.findall(r"[,(][^,()]*?\b(1[5-9]\d\d|20[0-2]\d)\b", resource or "")
                 if int(y) <= CUR_YEAR]
        return (cited[-1] if cited else cands[-1]), False
    if date_added:
        ym = re.match(r"(\d{4})", date_added)
        if ym:
            return int(ym.group(1)), True
    return CUR_YEAR, True


def _prs_int(num):
    """Triplet number -> int for joining the WS2 yield series; None if non-numeric."""
    try:
        return int(str(num).strip())
    except (TypeError, ValueError):
        return None


def _load_yield_map(vault):
    """Map (tradition, prs_int) -> git first-seen date from the WS2 yield metric
    (architecture/metrics/prs_yield_detail.csv). Single source of truth: produced
    by prs_yield.py, not recomputed here. Returns {} (and warns) if absent."""
    import csv as _csv
    path = os.path.join(vault, "architecture", "metrics", "prs_yield_detail.csv")
    if not os.path.isfile(path):
        sys.stderr.write("WARN: %s missing; triplets get empty first_seen\n" % path)
        return {}
    m = {}
    with open(path, encoding="utf-8") as fh:
        for row in _csv.DictReader(fh):
            n = _prs_int(str(row["prs_id"]).replace("PRS-", ""))
            if n is not None:
                m[(row["tradition"], n)] = row["first_seen_date"]
    return m


def extract_triplets(vault, carryforward):
    triplets, fallbacks, seen_ids = [], [], {}
    sources = []
    yield_map = _load_yield_map(vault)
    trad_dir = os.path.join(vault, "traditions")
    for thinker in sorted(os.listdir(trad_dir)):
        p = os.path.join(trad_dir, thinker, "prs_triplets.md")
        if os.path.isfile(p):
            sources.append((thinker, p))
    master = os.path.join(vault, "master", "C2A2_prs_triplets.md")
    if os.path.isfile(master):
        sources.append(("master", master))

    for thinker, path in sources:
        text = open(path, encoding="utf-8", errors="replace").read()
        for num, fields in parse_blocks(text, "PRS"):
            tid = "%s-PRS-%s" % (thinker, num)
            if tid in seen_ids:  # duplicate id within a tradition (e.g. arkanihamed PRS-10)
                seen_ids[tid] += 1
                tid = "%s-dup%d" % (tid, seen_ids[tid])
                fallbacks.append("DUPLICATE ID rewritten -> %s (in %s)" % (tid, path))
            else:
                seen_ids[tid] = 0
            resource = fields.get("resource", "")
            date_added = fields.get("date added", "")
            cf = carryforward.get(tid) or carryforward.get("%s-PRS-%s" % (thinker, num))
            if cf and isinstance(cf.get("pub_year"), int):
                pub_year, is_fb = cf["pub_year"], False
            else:
                pub_year, is_fb = derive_pub_year(resource, date_added)
                if is_fb:
                    fallbacks.append("pub_year fallback (Date-Added) -> %s = %d" % (tid, pub_year))
            triplets.append({
                "id": tid, "thinker": thinker, "prs_num": num,
                "label": fields.get("label", ""),
                "problem": fields.get("problem", ""),
                "resource": resource,
                "solution": fields.get("solution", ""),
                "date": (cf or {}).get("date") or date_added,
                "pub_year": pub_year,
                "pub_year_fallback": is_fb,
                "confidence": fields.get("confidence", ""),
                "first_seen": yield_map.get((thinker, _prs_int(num)), ""),
            })
    return triplets, fallbacks


CROSS_HEAD = re.compile(r"^CROSS-(\d+)\s*(?::|[—–-])\s*(.*)$")
CROSS_FIELD = re.compile(r"^\s{1,4}([A-Za-z][A-Za-z /]*?):\s*(.*)$")


def programs_from_title(title):
    """Em-dash entries encode programs as 'Levin x Hoffman x Wolfram (...)'."""
    head = re.split(r"[(—]", title, 1)[0]  # text before '(' or em-dash subtitle
    parts = [p.strip() for p in re.split(r"[×x]\s|\s[×x]\s|×", head) if p.strip()]
    return ", ".join(p + (" Agent" if not p.endswith(("Agent", "core", "C2A2")) else "") for p in parts)


def extract_cross(vault):
    """Handle BOTH header schemas: 'CROSS-NN:' (colon) and 'CROSS-NN - Title' (em-dash).
    Dedupe by id keeping the LAST (newer/richer em-dash) occurrence; flag dups."""
    p = os.path.join(vault, "master", "cross_program_index.md")
    text = open(p, encoding="utf-8", errors="replace").read()
    blocks, dups = {}, []
    cur_id, inline, cur, last_key = None, "", None, None
    order = []
    for raw in text.splitlines():
        m = CROSS_HEAD.match(raw)
        if m:
            if cur_id is not None:
                if cur_id in blocks:
                    dups.append(cur_id)
                blocks[cur_id] = (inline, cur)
                if cur_id not in order:
                    order.append(cur_id)
            cur_id, inline, cur, last_key = m.group(1), m.group(2).strip(), {}, None
            continue
        if cur is None:
            continue
        fm = CROSS_FIELD.match(raw)
        if fm:
            last_key = fm.group(1).strip().lower()
            cur[last_key] = fm.group(2).strip()
        elif last_key and raw.strip():
            cur[last_key] += " " + raw.strip()
        elif not raw.strip():
            last_key = None
    if cur_id is not None:
        if cur_id in blocks:
            dups.append(cur_id)
        blocks[cur_id] = (inline, cur)
        if cur_id not in order:
            order.append(cur_id)

    out = []
    for num in sorted(order, key=int):
        inline, f = blocks[num]
        nature = f.get("nature of connection") or f.get("type") or ""
        question = f.get("question/insight") or f.get("question") or f.get("insight") or inline
        programs = f.get("programs involved") or f.get("programs") or ""
        if not programs and inline:
            programs = programs_from_title(inline)
        # Discovery year: latest year mentioned in the entry (First appeared /
        # Source / Status / Notes / title). Drives coil altitude. Defaults 2026.
        blob = " ".join([inline] + [str(v) for v in f.values()])
        yrs = [int(y) for y in re.findall(r"\b(19\d\d|20[0-2]\d)\b", blob) if int(y) <= CUR_YEAR]
        year = max(yrs) if yrs else 2026
        out.append({
            "id": "CROSS-%s" % num,
            "question": question,
            "programs": programs,
            "nature": nature,
            "year": year,
            "notes": f.get("notes", ""),
        })
    out_dups = sorted(set(dups), key=int)
    return out, out_dups


def extract_findings(vault):
    p = os.path.join(vault, "flags", "pattern_detector_findings.md")
    text = open(p, encoding="utf-8", errors="replace").read()
    out = []
    for num, f in parse_blocks(text, "FINDING", allow_unindented=True):
        # The file carries two schemas: older entries use 'Finding:'; newer ones
        # use 'Title:' + 'Signal:'. Fall back across both so every entry has text.
        finding_text = f.get("finding") or " - ".join(
            x for x in [f.get("title"), f.get("signal")] if x) or ""
        out.append({
            "id": "FINDING-%s" % num,
            "date": f.get("date evaluated") or f.get("date") or "",
            "programs": f.get("programs", ""),
            "type": f.get("evaluation type") or f.get("type") or "",
            "finding": finding_text,
        })
    return out


def coil_thinkers(programs):
    """Normalise a coil's 'programs' string to thinker keys.

    Mirrors the normalisation the template already does in buildCoilLines
    ('Levin Agent' -> 'levin'); kept identical on purpose so the Python check and
    the rendered arcs cannot disagree about which programs a coil connects.
    """
    out = []
    for p in re.split(r"[,;]", programs or ""):
        k = re.sub(r"\s*\(.*$", "", p.strip())
        k = re.sub(r"\s+Agent$", "", k).strip().lower()
        if k:
            out.append(k)
    return out


def derive_coils(cross, triplets=None):
    """A coil = a structural-bridge cross-connection. Returns coil records.

    Also asserts that the coil runs FORWARD in time (added 2026-09-01). A
    synergistic coil claims that several programs draw on a shared resource
    discovered in coil['year']; for that to be a claim about causal history rather
    than a decoration, each program it links must have done work at or after that
    year. A coil dated later than everything a program ever produced asserts a
    resource that postdates every use of it.

    This is weaker than the generative check on purpose. A coil names PROGRAMS, not
    individual triplets, so the strongest statement available is 'this program has
    at least one triplet at or after the coil year'. It annotates rather than drops:
    coils are hand-authored in cross_program_index.md, and silently discarding a
    curated bridge would hide an editorial decision inside a build step.
    """
    latest = {}
    for t in (triplets or []):
        y = t.get("pub_year")
        if isinstance(y, int):
            latest[t["thinker"]] = max(latest.get(t["thinker"], y), y)
    coils = []
    for c in cross:
        nat = (c.get("nature") or "").lower()
        if any(m in nat for m in COIL_MARKERS):
            progs = [p.strip() for p in re.split(r"[,;]", c.get("programs", "")) if p.strip()]
            year = c.get("year", 2026)
            known = [k for k in coil_thinkers(c.get("programs", "")) if k in latest]
            stale = [k for k in known if latest[k] < year]
            coils.append({
                "id": "COIL-" + c["id"].split("-", 1)[1],
                "cross_id": c["id"],
                "label": c["question"],
                "nature": c["nature"],
                "programs": c["programs"],
                "program_count": len(progs),
                "year": year,
                "notes": c.get("notes", ""),
                # forward: every linked program has work at or after the coil year.
                # unknown: none of the linked programs resolved to a tradition we
                # have triplets for, so the question was not asked -- never call
                # that a pass.
                "forward": (None if not known else not stale),
                "programs_predating_coil": stale,
            })
    return coils


GEN_STOP = set((
    "the a an of to and or in on for with as is are be by that this it its their his her "
    "from at into not but which can may also more such these those one two through over "
    "across each both per via they them then than what when where how why who whom whose "
    "we our you your i me my he she his hers theirs all any some no nor so if then else "
    "model models theory account framework approach problem resource solution agent agents "
    "system systems process processes level levels structure structures within between "
    "human humans world reality without using used use new same other another rather"
).split())


def _deaccent(s):
    """NFKD-fold so accented words survive the [a-z] token regex intact.

    Without this, "Schrodinger" written with an umlaut splits into the fragments
    'schr' and 'dinger', both of which then count as shared evidence. That is
    visible in the shipped build: one live edge's entire justification is
    ['dinger', 'equation', 'schr'].
    """
    return "".join(c for c in unicodedata.normalize("NFKD", s or "")
                   if not unicodedata.combining(c))


def name_tokens(thinker):
    """The tokens that are just this tradition's own name."""
    raw = [thinker, THINKER_DISPLAY.get(thinker, "")]
    out = set()
    for r in raw:
        for w in re.findall(r"[a-z]{3,}", _deaccent(r).lower()):
            out.add(w)
    return out


def gen_tokens(s, drop=None):
    """Significant tokens. `drop` removes a triplet's OWN tradition name.

    Deliberately narrow: only the triplet's own name is removed, never every
    thinker's name. A Levin resource that names Friston is real evidence of
    dependency and must survive; a Carroll solution matching a Carroll resource
    on the token 'carroll' is an artifact of the author writing about themselves.
    Dropping all names would delete the first along with the second.
    """
    drop = drop or set()
    return set(w for w in re.findall(r"[a-z]{4,}", _deaccent(s).lower())
               if w not in GEN_STOP and w not in drop)


def gen_direction(a, b):
    """Is A's solution EARLIER than B's resource? Returns (direction, basis).

    direction is 'forward' (A before B -- the only ordering a generative coil may
    claim), 'backward', or 'same'. basis names the evidence the ordering rests on,
    because the two are not equally good: pub_year is a curated or cited publication
    year, whereas a Date-Added fallback records when WE filed the triplet and says
    nothing about when the work happened. An edge ordered on filing dates is a much
    weaker claim than one ordered on publication, and callers need to be able to
    tell them apart rather than reading one confidence number over both.
    """
    ya, yb = a.get("pub_year"), b.get("pub_year")
    solid = not (a.get("pub_year_fallback") or b.get("pub_year_fallback"))
    if isinstance(ya, int) and isinstance(yb, int) and ya != yb:
        return ("forward" if ya < yb else "backward",
                "pub_year" if solid else "pub_year_with_fallback")
    # Same year (or no year): fall back to the date string, which is finer-grained
    # but is Date-Added for most of the corpus. Tag it so nobody mistakes it.
    da, db = (a.get("date") or "")[:10], (b.get("date") or "")[:10]
    if da and db and da != db:
        return ("forward" if da < db else "backward", "date_string")
    return ("same", "none")


def gen_chains(triplets, min_shared=4, min_jaccard=0.18,
               cross_tradition_only=False, keep_backward=False):
    """Directed 'generative coil': triplet A's SOLUTION feeds triplet B's RESOURCE.

    Two standing decisions, both changed 2026-09-01 -- see the commit message:

      * WITHIN-tradition pairs are now considered. The old code skipped
        a.thinker == b.thinker, which made every within-tradition reuse invisible
        by construction. On the domino fixture, where each epoch is one 'thinker',
        that discarded all 180 within-epoch ordered pairs and left only cross-epoch
        pairs that share no vocabulary -- so it reported 0 generative coils and the
        zero looked like a fact about the corpus. Pass cross_tradition_only=True
        for the old behaviour.

      * The arrow is now asserted. Nothing previously compared dates, so 'directed'
        meant source->target in the loop, not older->newer. 15 of the 23 edges in
        the shipped live build ran backwards in time. Backward and same-date edges
        are dropped unless keep_backward=True, which emits them tagged for
        inspection rather than silently.

    Overlap is still Jaccard on significant tokens -- lexical, not semantic. It
    detects shared topic at least as readily as it detects reuse of a resource.
    """
    own = {t["id"]: name_tokens(t["thinker"]) for t in triplets}
    sol = {t["id"]: gen_tokens(t["solution"], own[t["id"]]) for t in triplets}
    res = {t["id"]: gen_tokens(t["resource"], own[t["id"]]) for t in triplets}
    by_id = {t["id"]: t for t in triplets}
    out, stats = [], {"forward": 0, "backward": 0, "same": 0}
    for a in triplets:
        sa = sol[a["id"]]
        if len(sa) < min_shared:
            continue
        for b in triplets:
            if a["id"] == b["id"]:
                continue
            if cross_tradition_only and a["thinker"] == b["thinker"]:
                continue
            rb = res[b["id"]]
            if len(rb) < min_shared:
                continue
            inter = sa & rb
            if len(inter) < min_shared:
                continue
            j = len(inter) / len(sa | rb)
            if j < min_jaccard:
                continue
            direction, basis = gen_direction(by_id[a["id"]], by_id[b["id"]])
            stats[direction] += 1
            if direction != "forward" and not keep_backward:
                continue
            out.append({
                "source": a["id"], "target": b["id"],
                "thinker_source": a["thinker"], "thinker_target": b["thinker"],
                "same_tradition": a["thinker"] == b["thinker"],
                "direction": direction, "direction_basis": basis,
                "pub_year_source": a.get("pub_year"), "pub_year_target": b.get("pub_year"),
                "shared": sorted(inter)[:6], "score": round(j, 3),
                "_key": (b["id"], frozenset(inter)),
            })
    # Collapse duplicate-prose edges. Two sources whose solutions match the same
    # target on the SAME token set are one finding, not two -- in the shipped build
    # carroll-PRS-20 and carroll-PRS-43 both reached carroll-PRS-23 on the identical
    # set {cyclic, exactly, periodic, quantum, universe}, which is repeated text
    # rather than two dependencies. Keep the best-scoring source and record the rest
    # on it, so the collapse is inspectable instead of a silent deletion.
    best = {}
    for e in out:
        k = e["_key"]
        if k not in best or e["score"] > best[k]["score"]:
            best[k] = e
    for e in out:
        k = e["_key"]
        if best[k] is not e:
            best[k].setdefault("duplicate_prose_sources", []).append(e["source"])
    stats["duplicate_prose_collapsed"] = len(out) - len(best)
    deduped = [e for e in out if best[e["_key"]] is e]
    for e in deduped:
        del e["_key"]
    return deduped, stats


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("vault")
    ap.add_argument("--carryforward", default="")
    ap.add_argument("--out", default="prs_data.json")
    ap.add_argument("--thinker-map", default="",
                    help="JSON {colors:{},display:{},disc:{}} merged over the built-in "
                         "tradition maps. For fixture corpora (see c2a2-prs-3d/testcorpus) "
                         "so a test tradition gets a real colour and discipline wedge "
                         "without being added to the live maps.")
    ap.add_argument("--keep-backward", action="store_true",
                    help="Emit generative coils that run backwards or level in time, "
                         "tagged with their direction, instead of dropping them. For "
                         "inspection; the renderer's legend claims a forward arrow.")
    ap.add_argument("--links", default="",
                    help="Tiered link list from build_tiered_links.py. Replaces the lexical "
                         "GENERATIVE layer with links carrying a `tier` (named / inherited / "
                         "reconstructed / ruled_out). Fixture only for now: the live corpus "
                         "has no answer key and its dates are mostly filing dates.")
    ap.add_argument("--write-pubmap", action="store_true",
                    help="Persist merged pub_year map into <vault>/master/prs_pub_years.json")
    args = ap.parse_args()

    carryforward = {}
    if args.carryforward and os.path.isfile(args.carryforward):
        carryforward = json.load(open(args.carryforward))

    if args.thinker_map:
        tm = json.load(open(args.thinker_map))
        THINKER_COLORS.update(tm.get("colors", {}))
        THINKER_DISPLAY.update(tm.get("display", {}))
        THINKER_DISC.update(tm.get("disc", {}))
        print("thinker-map: merged %d colour / %d display / %d discipline entries from %s"
              % (len(tm.get("colors", {})), len(tm.get("display", {})),
                 len(tm.get("disc", {})), args.thinker_map))

    triplets, fallbacks = extract_triplets(args.vault, carryforward)
    cross, cross_dups = extract_cross(args.vault)
    findings = extract_findings(args.vault)
    coils = derive_coils(cross, triplets)
    generative, gen_stats = gen_chains(triplets, min_shared=3, min_jaccard=0.15,
                                       keep_backward=args.keep_backward)
    if args.links:
        ids = {t["id"] for t in triplets}
        generative = json.load(open(args.links, encoding="utf-8"))
        unknown = [l for l in generative if l["source"] not in ids or l["target"] not in ids]
        if unknown:
            raise SystemExit("FAIL: %d tiered links name triplets not in this vault, e.g. %s -> %s"
                             % (len(unknown), unknown[0]["source"], unknown[0]["target"]))
        by_id = {t["id"]: t for t in triplets}
        for l in generative:
            a, b = by_id[l["source"]], by_id[l["target"]]
            l["direction"], l["direction_basis"] = gen_direction(a, b)
            l.update({"thinker_source": a["thinker"], "thinker_target": b["thinker"],
                      "same_tradition": a["thinker"] == b["thinker"],
                      "pub_year_source": a.get("pub_year"), "pub_year_target": b.get("pub_year")})
        print("links: replaced lexical GENERATIVE with %d tiered links from %s"
              % (len(generative), args.links))
    if cross_dups:
        fallbacks.append("CROSS dup headers (kept newer em-dash form): " + ", ".join("CROSS-" + d for d in cross_dups))

    # Persist the merged pub_year map for inspection / hand-curation.
    pubmap = {t["id"]: {"date": t["date"], "pub_year": t["pub_year"]} for t in triplets}
    if args.write_pubmap:
        pubpath = os.path.join(args.vault, "master", "prs_pub_years.json")
        try:
            json.dump(pubmap, open(pubpath, "w"), indent=0)
            print("wrote %s" % pubpath)
        except OSError as e:
            print("WARN: could not write %s (%s)" % (pubpath, e), file=sys.stderr)

    disciplines = sorted({THINKER_DISC.get(t["thinker"], "Integration") for t in triplets})
    bundle = {
        "PRS_TRIPLETS": triplets,
        "CROSS_CONNECTIONS": cross,
        "FINDINGS": findings,
        "COILS": coils,
        "GENERATIVE": generative,
        "DISCIPLINES": disciplines,
        "THINKER_DISC": {t["thinker"]: THINKER_DISC.get(t["thinker"], "Integration") for t in triplets},
        "THINKER_COLORS": {t["thinker"]: THINKER_COLORS.get(t["thinker"], "#888888") for t in triplets},
        "THINKER_DISPLAY": {t["thinker"]: THINKER_DISPLAY.get(t["thinker"], t["thinker"]) for t in triplets},
        "summary": {
            "triplets": len(triplets),
            "traditions": len({t["thinker"] for t in triplets}),
            "cross_connections": len(cross),
            "coils": len(coils),
            "coils_backward": sum(1 for c in coils if c["forward"] is False),
            "coils_direction_unknown": sum(1 for c in coils if c["forward"] is None),
            "generative": len(generative),
            "generative_within_tradition": sum(1 for g in generative if g["same_tradition"]),
            "generative_candidates": gen_stats["forward"] + gen_stats["backward"] + gen_stats["same"],
            "generative_duplicate_prose_collapsed": gen_stats["duplicate_prose_collapsed"],
            "generative_backward_rejected": gen_stats["backward"],
            "generative_same_date_rejected": gen_stats["same"],
            "findings": len(findings),
            "pub_year_fallbacks": len(fallbacks),
            "generated": datetime.datetime.now().isoformat(timespec="seconds"),
        },
    }
    json.dump(bundle, open(args.out, "w"), ensure_ascii=False)

    s = bundle["summary"]
    print("=== extract_prs_data summary ===")
    for k in ("triplets", "traditions", "cross_connections", "coils", "generative", "findings", "pub_year_fallbacks"):
        print("  %-20s %s" % (k, s[k]))
    # The arrow's own audit. A generative coil that runs backwards in time is not a
    # weak edge, it is the opposite of the claim its legend makes -- so the count of
    # what was rejected is reported next to what survived, never just the survivors.
    print("--- generative coil direction (solution must precede resource) ---")
    if args.links:
        # The lexical counts below describe the layer that was REPLACED. The tiered
        # layer is not filtered on direction -- a ruled-out link keeps its own order --
        # so state its directions outright instead of letting "kept (forward)" claim it.
        tiers = {}
        for g in generative:
            k = (g.get("tier", "?"), g["direction"])
            tiers[k] = tiers.get(k, 0) + 1
        print("  TIERED LAYER from --links (%d links); lexical counts below are the replaced layer"
              % len(generative))
        for k in sorted(tiers):
            print("    %-14s %-9s %d" % (k[0], k[1], tiers[k]))
    print("  candidates over threshold %d" % s["generative_candidates"])
    if not args.links:
        print("  kept (forward)            %d  (%d within-tradition, %d across)"
              % (s["generative"], s["generative_within_tradition"],
                 s["generative"] - s["generative_within_tradition"]))
    print("  rejected (backward)       %d" % s["generative_backward_rejected"])
    print("  rejected (same date)      %d" % s["generative_same_date_rejected"])
    print("  collapsed (duplicate prose to the same target) %d"
          % s["generative_duplicate_prose_collapsed"])
    basis = {}
    for g in generative:
        basis[g["direction_basis"]] = basis.get(g["direction_basis"], 0) + 1
    for b in sorted(basis):
        print("    ordered on %-24s %d" % (b, basis[b]))
    if s["coils_backward"] or s["coils_direction_unknown"]:
        print("--- synergistic coil direction (resource must precede its use) ---")
        print("  coils predating a linked program's whole output  %d" % s["coils_backward"])
        print("  coils whose programs resolve to no tradition     %d" % s["coils_direction_unknown"])
        for c in coils:
            if c["forward"] is False:
                print("    %s (%s) predates: %s" % (c["id"], c["year"],
                                                    ", ".join(c["programs_predating_coil"])))
    print("  pub_year carried-fwd  %d / %d" % (
        sum(1 for t in triplets if t["id"] in carryforward), len(triplets)))
    if fallbacks:
        print("--- FALLBACKS / FLAGS (fail loud) ---")
        for f in fallbacks:
            print("  " + f)


if __name__ == "__main__":
    main()
