#!/usr/bin/env python3
"""Tests for scripts/sync_participants.py.

Why these matter: the manifest exists so that adding a thinker is one edit and
every surface follows. If a surface could silently miss a thinker, or a thinker
could silently appear with no vault folder, we are back to hand-kept rosters
drifting apart (Pathway 28). Each test below fails if that promise breaks.

Run: python3 scripts/test_sync_participants.py   (no network, no vault writes;
works on a temporary copy of the repo's consumer files)
"""
import copy
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sync_participants as sp  # noqa: E402

ROOT = sp.ROOT
FAILS = []


def check(cond, msg):
    print(("  ok   " if cond else "  FAIL ") + msg)
    if not cond:
        FAILS.append(msg)


def scratch_repo(parts):
    d = tempfile.mkdtemp(prefix="sync_participants_test_")
    for rel in {c[0] for c in sp.CONSUMERS}:
        os.makedirs(os.path.join(d, os.path.dirname(rel)), exist_ok=True)
        shutil.copy(os.path.join(ROOT, rel), os.path.join(d, rel))
    trad = os.path.join(d, "wiki", "traditions")
    for p in parts:
        if p.get("active"):
            os.makedirs(os.path.join(trad, p["key"]))
            open(os.path.join(trad, p["key"], "wiki.md"), "w").close()
    return d, trad


def read(d, rel):
    with open(os.path.join(d, rel), encoding="utf-8") as fh:
        return fh.read()


def main():
    parts = sp.load_manifest()

    print("the repo as committed is in sync with the manifest")
    check(sp.sync(parts, check=True) == [], "no stale blocks in the real repo")
    check(sp.roster_problems(parts) == [], "real traditions/ folders match the manifest")

    # Baseline for the scratch tests: the manifest with Fields switched off,
    # so his activation can be exercised whether or not he is live today.
    base = copy.deepcopy(parts)
    next(p for p in base if p["key"] == "fields")["active"] = False

    print("a staged (inactive) participant appears on no surface")
    d, trad = scratch_repo(base)
    staged = [p for p in base if not p.get("active")]
    check(len(staged) >= 1, "manifest has at least one staged entry (Fields)")
    sp.sync(base, root=d)
    for p in staged:
        for rel in {c[0] for c in sp.CONSUMERS}:
            check(p["color"] not in read(d, rel), "%s color absent from %s" % (p["key"], rel))

    print("activating a participant is one flag, and every surface follows")
    on = copy.deepcopy(base)
    fields = next(p for p in on if p["key"] == "fields")
    fields["active"] = True
    os.makedirs(os.path.join(trad, "fields"))
    open(os.path.join(trad, "fields", "wiki.md"), "w").close()
    check(sp.roster_problems(on, traditions=trad) == [], "no roster problems once folder exists")
    sp.sync(on, root=d)
    for rel, bid, _pre, _suf, fn in sp.CONSUMERS:
        text = read(d, rel)
        body = sp.block_re(bid).search(text).group("body")
        if bid in ("sociogram-labels",):
            continue  # Fields titles cleanly; no override row expected
        if bid == "vault-mention-patterns":
            check("Chris Fields" in body, "%s: full-name pattern present" % bid)
            continue
        hit = ("fields" in body) or ("Fields" in body) or (fields["color"] in body)
        check(hit, "%s: Fields present in %s" % (bid, rel))
    for name in ("sociogram", "prs3d", "plots", "vault_life"):
        keys = [p["key"] for p in sp.ordered(on, name)]
        check(keys[-1] == "fields", "%s order: Fields appended last, others unmoved" % name)
        check(keys[:-1] == [p["key"] for p in sp.ordered(base, name)], "%s order unchanged for existing 15" % name)

    print("a common-word surname is matched by full name, not bare word")
    pats = {p["key"]: sp.match_pattern(p) for p in on}
    rx = re.compile("(?<![a-z])(" + pats["fields"] + ")(?![a-z])")
    check(rx.search("morphogenetic fields guide regeneration") is None, "plots pattern ignores 'morphogenetic fields'")
    check(rx.search("traditions/fields/wiki.md") is not None, "plots pattern finds the tradition path")
    check(rx.search("as chris fields argues") is not None, "plots pattern finds 'chris fields'")
    mention = dict(re.findall(r'"(\w[\w-]*)": r"(.*?)",', sp.block_re("vault-mention-patterns")
                              .search(read(d, "wiki/c2a2-wiki-narration/scripts/extract_vault_data.py")).group("body")))
    check(re.search(mention["Fields"], "Vector Fields and Gauge Fields") is None, "vault mention ignores 'Vector Fields'")
    check(re.search(mention["Fields"], "Chris Fields (2022) shows") is not None, "vault mention finds 'Chris Fields'")

    print("the check fails loud")
    open(os.path.join(d, "prototypes", "build_prototype.py"), "a").close()
    check(sp.sync(base, root=d, check=True) != [], "stale blocks reported after the manifest changes")
    os.makedirs(os.path.join(trad, "newthinker"))
    probs = sp.roster_problems(base, traditions=trad)
    check(any("newthinker" in p for p in probs), "a folder with no manifest entry is reported")
    gone = copy.deepcopy(on)
    gone.append(dict(fields, key="ghost", color="#000001"))
    probs = sp.roster_problems(gone, traditions=trad)
    check(any("ghost" in p and "wiki.md" in p for p in probs), "an active entry with no folder is reported")
    dup = copy.deepcopy(base)
    dup[1]["color"] = dup[0]["color"]
    check(any("share color" in p for p in sp.roster_problems(dup, traditions=trad)), "two thinkers sharing a color is reported")

    shutil.rmtree(d)
    print("\n%s" % ("all checks passed" if not FAILS else "%d FAILED" % len(FAILS)))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
