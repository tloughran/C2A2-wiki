#!/usr/bin/env python3
"""Generate every thinker-roster block in the repo from wiki/participants.json.

Pathway 28 (Single-Source Participant Registration): adding a thinker should be
one edit to the manifest, not ~20 hand edits that drift apart. Each consumer file
carries a marked block

    <comment> participants:begin <block-id>
    ...generated...
    <comment> participants:end <block-id>

and this script rewrites the inside of every block from the manifest.

Usage:
    python3 scripts/sync_participants.py           rewrite blocks in place
    python3 scripts/sync_participants.py --check   change nothing; exit 1 on any
                                                    stale block or roster problem

Only participants with "active": true are rendered. An inactive entry is
registered in advance (key, color, discipline reserved) but appears nowhere.

Ordering: blocks follow manifest order, except where a consumer's order carries
meaning (a ring layout, a legend). Those blocks list their established order in
ORDER_HINTS; any active key not in the hint is appended at the end, so a new
thinker never reshuffles the existing ones.

Roster checks (fail loud, Rule 12):
  * a folder wiki/traditions/<key>/ with no manifest entry
  * an active entry with no wiki/traditions/<key>/wiki.md
  * duplicate keys or colors among active entries
  * a key in an ORDER_HINTS list that is not in the manifest
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(ROOT, "wiki", "participants.json")
TRADITIONS = os.path.join(ROOT, "wiki", "traditions")

# Established orders, kept so today's pages render exactly as before.
ORDER_HINTS = {
    # sociogram filter rows / Explorer roster order
    "sociogram": ["levin", "friston", "hoffman", "kastrup", "mcgilchrist", "hawkins",
                  "wolfram", "carroll", "arkanihamed", "fredrickson", "stump",
                  "macintyre", "rohr", "wright", "loughran"],
    # PRS 3D legend order
    "prs3d": ["levin", "friston", "hoffman", "kastrup", "mcgilchrist", "hawkins",
              "wolfram", "carroll", "arkanihamed", "fredrickson", "stump", "rohr",
              "wright", "macintyre", "loughran"],
    # c2a2-plots.js thinker index order
    "plots": ["levin", "friston", "hoffman", "kastrup", "mcgilchrist", "hawkins",
              "wolfram", "carroll", "arkanihamed", "fredrickson", "stump", "rohr",
              "wright", "loughran", "macintyre"],
    # vault-life film: hub positions around the ring
    "vault_life": ["levin", "friston", "hoffman", "hawkins", "mcgilchrist",
                   "fredrickson", "stump", "carroll", "arkanihamed", "wolfram",
                   "kastrup", "macintyre", "rohr", "wright", "loughran"],
    # alphabetical by key (signal harvester)
    "alpha": None,
}


def load_manifest(path=MANIFEST):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)["participants"]


def active(parts):
    return [p for p in parts if p.get("active")]


def ordered(parts, hint_name):
    acts = active(parts)
    hint = ORDER_HINTS.get(hint_name)
    if hint is None:
        return sorted(acts, key=lambda p: p["key"])
    by_key = {p["key"]: p for p in acts}
    out = [by_key[k] for k in hint if k in by_key]
    out += [p for p in acts if p["key"] not in hint]
    return out


def dark(p):
    return p.get("color_on_dark", p["color"])


def match_pattern(p):
    """Regex alternation a text matcher should use for this participant."""
    if p.get("surname_is_common_word"):
        alts = ["traditions/" + p["key"], p["key"] + "_agent"]
        alts += [re.sub(r"[ .]+", "[ ._-]?", n.lower()) for n in p["full_names"]]
    else:
        alts = [p["key"]] + p.get("aliases", [])
    return "|".join(alts)


# ---------------------------------------------------------------- renderers --
# Each returns the block's inner lines (a list of strings, no trailing newline).

def r_sociogram_colors(parts):
    return ["    %-26s '%s'," % ("'traditions/%s':" % p["key"], p["color"])
            for p in ordered(parts, "sociogram")]


def r_sociogram_labels(parts):
    return ["    %-26s '%s'," % ("'traditions/%s':" % p["key"], p["name"])
            for p in ordered(parts, "sociogram") if p["name"] != p["key"].title()]


def r_sociogram_disc_js(parts):
    ps = ordered(parts, "prs3d")
    lines = ["var THINKER_DISC = {"]
    lines += ["  %-14s'%s'," % (p["key"] + ":", p["discipline"]) for p in ps]
    lines.append("};")
    discs = sorted({p["discipline"] for p in ps})
    lines.append("var DISCIPLINES = [")
    row = []
    for d in discs:
        row.append("'%s'" % d)
        if len(row) == 3:
            lines.append("  " + ", ".join(row) + ",")
            row = []
    if row:
        lines.append("  " + ", ".join(row) + ",")
    lines.append("];")
    return lines


def r_vault_paths(parts):
    return ['    %-16s "traditions/%s/wiki.md",' % ('"%s":' % p["name"], p["key"])
            for p in ordered(parts, "sociogram")]


def r_vault_aliases(parts):
    out = []
    for p in ordered(parts, "sociogram"):
        for n in p["full_names"]:
            out.append('    "%s": "%s",' % (n, p["name"]))
    return out


def r_prs3d_colors(parts):
    return ['    "%s": "%s",' % (p["key"], p["color"]) for p in ordered(parts, "prs3d")]


def r_prs3d_display(parts):
    return ['    "%s": "%s",' % (p["key"], p["name"]) for p in ordered(parts, "prs3d")]


def r_prs3d_disc(parts):
    return ['    "%s": "%s",' % (p["key"], p["discipline"]) for p in ordered(parts, "prs3d")]


def r_harvest_roster(parts):
    body = ",".join('"%s":"%s"' % (p["key"], p["name"]) for p in ordered(parts, "alpha"))
    return ["ROSTER = {" + body + "}"]


def r_extract_canon(parts):
    out = ["CANON = {"]
    for p in ordered(parts, "prs3d"):
        out.append('    "%s":"%s",' % (p["key"], p["name"]))
        for a in p.get("aliases", []):
            out.append('    "%s":"%s",' % (a, p["name"]))
    out.append("}")
    return out


def r_prototype_palette(parts):
    out = ["PALETTE = {"]
    out += [' "%s":"%s",' % (p["name"], p["color"]) for p in ordered(parts, "plots")]
    out.append("}")
    return out


def r_plots_js(parts):
    ps = ordered(parts, "plots")
    return [
        "  var O=" + json.dumps([p["key"] for p in ps], separators=(",", ":")) + ";",
        "  var TN=" + json.dumps([p["name"] for p in ps], separators=(",", ":")) + ";",
        "  var PAT=" + json.dumps([match_pattern(p) for p in ps], separators=(",", ":")) + ";",
    ]


def r_review_css(parts):
    return [".t-%s{color:%s}" % (p["key"], dark(p)) for p in ordered(parts, "plots")]


def _vl(parts):
    return ordered(parts, "vault_life")


def r_vault_life_pal(parts):
    return ["const PAL={" + ",".join("%s:'%s'" % (p["key"], p["color"]) for p in _vl(parts)) + "};"]


def r_vault_life_order(parts):
    return ["const ORDER=[" + ",".join("'%s'" % p["key"] for p in _vl(parts)) + "];"]


def r_vault_life_label(parts):
    return ["const LABEL={" + ",".join("%s:'%s'" % (p["key"], p["name"]) for p in _vl(parts)) + "};"]


def r_vault_life_slug(parts):
    slug = []
    for p in _vl(parts):
        names = [p["name"]]
        for v in (p["name"].replace("-", " "), p["name"].replace("-", "")):
            if v not in names:
                names.append(v)
        slug += ["'%s':'%s'" % (n, p["key"]) for n in names]
    return ["const SLUG={" + ",".join(slug) + "};"]


def r_vault_mention_patterns(parts):
    """Whole-word surname matching is wrong for a surname that is an ordinary
    word ("fields"), so those participants match by full name only."""
    out = []
    for p in ordered(parts, "sociogram"):
        if p.get("surname_is_common_word"):
            alts = "|".join(n.replace(".", r"\.") for n in p["full_names"])
            out.append('    "%s": r"\\b(?:%s)\\b",' % (p["name"], alts))
    return out


# file, block id, comment prefix, comment suffix, renderer
CONSUMERS = [
    ("wiki/c2a2-wiki-narration/scripts/generate_visualization.py", "sociogram-colors", "    # ", "", r_sociogram_colors),
    ("wiki/c2a2-wiki-narration/scripts/generate_visualization.py", "sociogram-labels", "    # ", "", r_sociogram_labels),
    ("wiki/c2a2-wiki-narration/scripts/generate_visualization.py", "sociogram-disc", "// ", "", r_sociogram_disc_js),
    ("wiki/c2a2-wiki-narration/scripts/extract_vault_data.py", "vault-paths", "    # ", "", r_vault_paths),
    ("wiki/c2a2-wiki-narration/scripts/extract_vault_data.py", "vault-aliases", "    # ", "", r_vault_aliases),
    ("wiki/c2a2-wiki-narration/scripts/extract_vault_data.py", "vault-mention-patterns", "    # ", "", r_vault_mention_patterns),
    ("wiki/c2a2-prs-3d/scripts/extract_prs_data.py", "prs3d-colors", "    # ", "", r_prs3d_colors),
    ("wiki/c2a2-prs-3d/scripts/extract_prs_data.py", "prs3d-display", "    # ", "", r_prs3d_display),
    ("wiki/c2a2-prs-3d/scripts/extract_prs_data.py", "prs3d-disc", "    # ", "", r_prs3d_disc),
    ("prototypes/harvest_signals.py", "signal-roster", "# ", "", r_harvest_roster),
    ("prototypes/extract_signals.py", "signal-canon", "# ", "", r_extract_canon),
    ("prototypes/build_prototype.py", "signal-palette", "# ", "", r_prototype_palette),
    ("wiki/lib/c2a2-plots.js", "plots-roster", "  // ", "", r_plots_js),
    ("scripts/assemble_review_log.py", "review-css", "/* ", " */", r_review_css),
    ("wiki/metabolism/scripts/vault_life_template.html", "vault-life-pal", "// ", "", r_vault_life_pal),
    ("wiki/metabolism/scripts/vault_life_template.html", "vault-life-order", "// ", "", r_vault_life_order),
    ("wiki/metabolism/scripts/vault_life_template.html", "vault-life-label", "// ", "", r_vault_life_label),
    ("wiki/metabolism/scripts/vault_life_template.html", "vault-life-slug", "// ", "", r_vault_life_slug),
]


def block_re(bid):
    return re.compile(
        r"(?P<head>^[^\n]*participants:begin " + re.escape(bid) + r"\b[^\n]*\n)"
        r"(?P<body>.*?)"
        r"(?P<tail>^[^\n]*participants:end " + re.escape(bid) + r"\b[^\n]*$)",
        re.S | re.M)


def sync(parts, root=ROOT, check=False):
    """Return a list of problems (strings). Rewrites files unless check."""
    problems = []
    by_file = {}
    for rel, bid, pre, suf, fn in CONSUMERS:
        by_file.setdefault(rel, []).append((bid, fn))
    for rel, blocks in by_file.items():
        path = os.path.join(root, rel)
        if not os.path.exists(path):
            problems.append("missing consumer file: " + rel)
            continue
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        new = text
        for bid, fn in blocks:
            rx = block_re(bid)
            hits = rx.findall(new)
            if len(hits) != 1:
                problems.append("%s: expected one '%s' block, found %d" % (rel, bid, len(hits)))
                continue
            body = "\n".join(fn(parts)) + "\n"
            new = rx.sub(lambda m: m.group("head") + body + m.group("tail"), new, count=1)
        if new != text:
            if check:
                problems.append("stale block(s) in " + rel + " (run scripts/sync_participants.py)")
            else:
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(new)
    return problems


def roster_problems(parts, traditions=TRADITIONS):
    problems = []
    keys = [p["key"] for p in parts]
    for k in sorted({k for k in keys if keys.count(k) > 1}):
        problems.append("duplicate key in manifest: " + k)
    acts = active(parts)
    colors = [p["color"].lower() for p in acts]
    for c in sorted({c for c in colors if colors.count(c) > 1}):
        problems.append("two active participants share color " + c)
    on_disk = sorted(d for d in os.listdir(traditions)
                     if os.path.isdir(os.path.join(traditions, d)) and not d.startswith((".", "_")))
    for d in on_disk:
        if d not in keys:
            problems.append("traditions/%s/ exists but has no manifest entry" % d)
    for p in acts:
        if not os.path.exists(os.path.join(traditions, p["key"], "wiki.md")):
            problems.append("active participant '%s' has no traditions/%s/wiki.md" % (p["key"], p["key"]))
    for name, hint in ORDER_HINTS.items():
        for k in hint or []:
            if k not in keys:
                problems.append("ORDER_HINTS['%s'] names '%s', which is not in the manifest" % (name, k))
    return problems


def main(argv):
    check = "--check" in argv
    parts = load_manifest()
    problems = roster_problems(parts) + sync(parts, check=check)
    for p in problems:
        print("PROBLEM: " + p, file=sys.stderr)
    if problems:
        return 1
    print("participants: %d registered, %d active; all blocks %s"
          % (len(parts), len(active(parts)), "current" if check else "written"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
