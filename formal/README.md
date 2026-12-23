# formal/ : the C2A2 Formal site (the Formal tab of the Explorer)

One self-contained page, built from the theory folder `~/C2A2-Formal` (read
only) and published as `wiki/formal.html`. The generator lives here, outside
`wiki/`, because the daily-run commit stages `wiki/` and Obsidian indexes it.

Keeping it current is `scripts/publish_formal.sh` (launchd
`com.c2a2.formal-publish`, daily 04:50): it builds to a temp file, checks the
result, and commits and pushes exactly `wiki/formal.html`, or holds. See the
script's header and the no-blind-push exception in CLAUDE.md. Tests:
`bash scripts/test_publish_formal.sh`.

By hand, to look at a build without publishing it:

    python3 formal/build_formal_site.py

writes `formal/c2a2_formal.html` (gitignored). `C2A2_FORMAL_OUT=<path>` writes
elsewhere. The page is only right when the PRS-Formal links json in
`~/C2A2-Formal/prs-formal-links` was regenerated after the last theory-file
change: it carries each proposition's line number.

- `build_formal_site.py`: parses and counts; no model pass. Refuses (exit 1,
  nothing written) on a PRS id the links json lacks or a proposition-count mismatch.
- `template.html`: the page; all CSS and JS inline (iframe-tab rule). One
  `/*DATA*/null` marker is replaced with the data.
- `_shots/`: headless-Chrome screenshots from the 2026-12-18 check (gitignored).

Every view is a link: `#v=map&a=levin&b=carroll`, `#v=thinker&t=stump&p=ST8`,
`#v=theories&f=C2A2_Integration_Wolfram`, `#v=coverage`, `#v=history`, `#v=rulings`, `#v=cylinder`.

The Cylinder view loads a second page, `wiki/formal_cylinder.html` (about 2 MB, only
when that view is opened). `publish_formal.sh` does NOT rebuild it: it carries plain-word
lines and layers written by hand. The generator stamps its address with a content hash
and counts the theory-side files changed since it was built, and the view says so when
the count is not zero. Without the file there is no Cylinder view.

A row of the links map is drawn on the Map between the thinkers its plain-words
line names; a dated attribution such as "(Tom, 2026-12-14)" does not count as
naming Loughran. A change to this generator or the template needs local review
at http://localhost:8080/explorer.html before it is committed.
