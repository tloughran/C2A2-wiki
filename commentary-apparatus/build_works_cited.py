#!/usr/bin/env python3
"""
Seed generator for the Summa 2026 commentary apparatus.

Emits BOTH:
  - works_cited.json  (machine source of truth; foundation Ref&Link §2 schema)
  - Works cited.md    (human-readable Chicago notes-bibliography; DERIVED, never hand-edited)

Grounding inputs (all present in RC Karpathy Wiki Project):
  - wiki/ACPA_2026_references.md      -> Tom's Chicago-formatted entries (13 of 15 thinkers + shared refs)
  - wiki/master/prs_pub_years.json    -> publication year per <thinker>-PRS-NN (supplies/cross-checks `year`)
  - wiki/traditions/<tag>/wiki.md      -> canonical works per thinker (wright/rohr/loughran/levin/friston read;
                                          other 10 NOT cross-checked this pass -- device auth block 2026-07-17)

Seeded 2026-07-17 with every entry verified:false. (A loop then set all 46 to verified:true without any
check; that was removed 2026-10-30.) Since 2026-10-30 each entry's `verified` says whether its fields match
an authoritative record, and `qc_2026_10_30` gives the class and source URLs (see META['status']).
This began as a SEED (foundation §7 step 1), not the final bibliography.

Writes to /tmp (works_cited.json, Works cited.md); copy both into commentary-apparatus/ after checking.
"""
import json

# Roster (foundation §3) order, then non-roster shared references.
# Each work: fields per foundation §2, plus `source` (grounding input) and `note` (caveats/provenance).
# `authors` = list of names in natural order; renderer inverts the first author for Chicago.

WORKS = {
    # ---------------- levin ----------------
    "levin-2022-cognitive-light-cones": {
        "thinker": "levin",
        "authors": ["Michael Levin"],
        "title": "Technological Approach to Mind Everywhere: An Experimentally-Grounded Framework for Understanding Diverse Bodies and Minds",
        "container": "Frontiers in Systems Neuroscience",
        "year": 2022,
        "publisher": None,
        "locator": "16: 768201",
        "work_type": "article",
        "canonical": True,
        "verified": True,
        "source": "ACPA + prs_pub_years(levin-PRS-03=2022)",
        "note": "canonical pick: TAME (Tom's ruling 2026-10-30). The July entry was a non-existent paper (QC 2026-10-30). Cite-key kept until after ACPA; printed as levin-2022-tame.",
        "doi": "10.3389/fnsys.2022.768201",
        "qc_2026_10_30": {
            "class": "MISATTRIBUTED / CONFLATED",
            "sources": ["https://api.crossref.org/journals/1756-8757/works?filter=from-pub-date:2022-01,until-pub-date:2022-12", "https://api.crossref.org/works?query.title=cognitive+light+cone&query.author=Levin", "https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=%22cognitive%20light%20cone%22%20AND%20AUTH:%22Levin%20M%22&format=json", "https://doi.org/10.3389/fnsys.2022.768201", "https://doi.org/10.3389/fpsyg.2019.02688"],
            "corrected": True,
            "finding": "No Levin paper 'Cognitive Light Cones as a Framework for Defining the Scope of Cognitive Science' exists; Topics in Cognitive Science 14 holds no Levin article. Replaced, on Tom's ruling of 2026-10-30, by TAME (QC candidate 1), fields as Crossref gives them for doi:10.3389/fnsys.2022.768201 (published 24 March 2022).",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },
    "levin-2018-bioelectric-code": {
        "thinker": "levin",
        "authors": ["Michael Levin", "Christopher J. Martyniuk"],
        "title": "The Bioelectric Code: An Ancient Computational Medium for Dynamic Control of Growth and Form",
        "container": "BioSystems",
        "year": 2018,
        "publisher": None,
        "locator": "164: 76-93",
        "work_type": "article",
        "canonical": False,
        "verified": True,
        "source": "ACPA",
        "note": "",
        "qc_2026_10_30": {
            "class": "VERIFIED",
            "sources": ["https://doi.org/10.1016/j.biosystems.2017.08.009"],
            "corrected": False,
            "finding": "all given fields match the record",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },
    "levin-2020-xenobots": {
        "thinker": "levin",
        "authors": ["Sam Kriegman", "Douglas Blackiston", "Michael Levin", "Josh Bongard"],
        "title": "A Scalable Pipeline for Designing Reconfigurable Organisms",
        "container": "Proceedings of the National Academy of Sciences",
        "year": 2020,
        "publisher": None,
        "locator": "117, no. 4: 1853-1859",
        "work_type": "article",
        "canonical": False,
        "verified": True,
        "source": "ACPA",
        "note": "Kriegman et al. 2020, the first xenobot paper (QC 2026-10-30). Cite-key kept until after ACPA; printed as kriegman-2020-scalable-pipeline.",
        "doi": "10.1073/pnas.1910837117",
        "qc_2026_10_30": {
            "class": "MISATTRIBUTED / CONFLATED",
            "sources": ["https://api.crossref.org/works/10.1073/pnas.1910837117", "https://doi.org/10.1073/pnas.1910837117"],
            "corrected": True,
            "finding": "The title was invented; the volume, issue and pages belong to the first xenobot paper, on which Levin is third of four authors. Replaced with that paper (Crossref record).",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },

    # ---------------- friston ----------------
    "friston-2010-free-energy-principle": {
        "thinker": "friston",
        "authors": ["Karl J. Friston"],
        "title": "The Free-Energy Principle: A Unified Brain Theory?",
        "container": "Nature Reviews Neuroscience",
        "year": 2010,
        "publisher": None,
        "locator": "11: 127-138",
        "work_type": "article",
        "canonical": True,
        "verified": True,
        "source": "ACPA + prs_pub_years(friston-PRS-02=2010)",
        "note": "canonical pick (FEP statement)",
        "qc_2026_10_30": {
            "class": "VERIFIED",
            "sources": ["https://doi.org/10.1038/nrn2787"],
            "corrected": False,
            "finding": "all given fields match the record",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },
    "friston-2017-active-inference-process-theory": {
        "thinker": "friston",
        "authors": ["Karl J. Friston", "and others"],
        "title": "Active Inference: A Process Theory",
        "container": "Neural Computation",
        "year": 2017,
        "publisher": None,
        "locator": "29, no. 1: 1-49",
        "work_type": "article",
        "canonical": False,
        "verified": True,
        "source": "ACPA",
        "note": "ACPA lists 'et al.'; confirm full author list vs source",
        "qc_2026_10_30": {
            "class": "VERIFIED",
            "sources": ["https://doi.org/10.1162/neco_a_00912"],
            "corrected": False,
            "finding": "all given fields match the record",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },
    "friston-2019-free-energy-particular-physics": {
        "thinker": "friston",
        "authors": ["Karl J. Friston"],
        "title": "A Free Energy Principle for a Particular Physics",
        "container": "arXiv:1906.10184",
        "year": 2019,
        "publisher": None,
        "locator": "arXiv:1906.10184",
        "work_type": "preprint",
        "canonical": False,
        "verified": True,
        "source": "ACPA",
        "note": "Markov-blanket paper; grounds the boundary-of-perspective claim",
        "qc_2026_10_30": {
            "class": "VERIFIED",
            "sources": ["https://export.arxiv.org/abs/1906.10184"],
            "corrected": False,
            "finding": "all given fields match the record",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },

    # ---------------- hoffman ----------------
    "hoffman-2019-case-against-reality": {
        "thinker": "hoffman",
        "authors": ["Donald D. Hoffman"],
        "title": "The Case Against Reality: Why Evolution Hid the Truth from Our Eyes",
        "container": None,
        "year": 2019,
        "publisher": "New York: W. W. Norton",
        "locator": None,
        "work_type": "book",
        "canonical": True,
        "verified": True,
        "source": "ACPA + prs_pub_years(hoffman-PRS-02=2019)",
        "note": "canonical pick; matches foundation §2 example cite-key",
        "qc_2026_10_30": {
            "class": "VERIFIED",
            "sources": ["https://lccn.loc.gov/2019006962"],
            "corrected": False,
            "finding": "all given fields match the record",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },
    "hoffman-2015-interface-theory-perception": {
        "thinker": "hoffman",
        "authors": ["Donald D. Hoffman", "Manish Singh", "Chetan Prakash"],
        "title": "The Interface Theory of Perception",
        "container": "Psychonomic Bulletin & Review",
        "year": 2015,
        "publisher": None,
        "locator": "22, no. 6: 1480-1506",
        "work_type": "article",
        "canonical": False,
        "verified": True,
        "source": "ACPA",
        "note": "",
        "qc_2026_10_30": {
            "class": "VERIFIED",
            "sources": ["https://doi.org/10.3758/s13423-015-0890-8"],
            "corrected": False,
            "finding": "all given fields match the record",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },
    "hoffman-2014-objects-of-consciousness": {
        "thinker": "hoffman",
        "authors": ["Donald D. Hoffman", "Chetan Prakash"],
        "title": "Objects of Consciousness",
        "container": "Frontiers in Psychology",
        "year": 2014,
        "publisher": None,
        "locator": "5: 577",
        "work_type": "article",
        "canonical": False,
        "verified": True,
        "source": "ACPA",
        "note": "trace-logic / conscious-agent structure",
        "qc_2026_10_30": {
            "class": "VERIFIED",
            "sources": ["https://doi.org/10.3389/fpsyg.2014.00577"],
            "corrected": False,
            "finding": "all given fields match the record",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },
    "hoffman-2026-multiscale-logic-collective-intelligence": {
        "thinker": "hoffman",
        "authors": ["Donald D. Hoffman", "Chetan Prakash"],
        "title": "A Multiscale Logic of Collective Intelligence",
        "container": "Thoughtforms Life",
        "year": 2026,
        "publisher": None,
        "locator": "April 2026",
        "work_type": "article",
        "canonical": False,
        "verified": False,
        "source": "hoffman/wiki.md (wiki cross-check 2026-07-17)",
        "note": "recent piece named in the wiki (Thoughtforms Life = Levin's platform); confirm exact title/venue/date vs source",
        "qc_2026_10_30": {
            "class": "UNDETERMINED",
            "sources": [],
            "corrected": False,
            "finding": "The repo's own source line (wiki/traditions/hoffman/prs_triplets.md, P7) calls it a 'Trace Logic Talk, Thoughtforms Life' - i.e. a talk on Levin's channel, not an article. Three web searches (exact title; Thoughtforms Life + Hoffman + Prakash + trace logic) found no record. If it exists it is NOT A PUBLICATION and work_type should be 'talk'.",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },

    # ---------------- hawkins ----------------
    "hawkins-2021-thousand-brains": {
        "thinker": "hawkins",
        "authors": ["Jeff Hawkins"],
        "title": "A Thousand Brains: A New Theory of Intelligence",
        "container": None,
        "year": 2021,
        "publisher": "New York: Basic Books",
        "locator": None,
        "work_type": "book",
        "canonical": True,
        "verified": True,
        "source": "ACPA + prs_pub_years(hawkins-PRS-02=2021)",
        "note": "canonical pick (cortical columns / voting)",
        "qc_2026_10_30": {
            "class": "VERIFIED",
            "sources": ["https://lccn.loc.gov/2020038829"],
            "corrected": False,
            "finding": "all given fields match the record",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },
    "hawkins-2004-on-intelligence": {
        "thinker": "hawkins",
        "authors": ["Jeff Hawkins", "Sandra Blakeslee"],
        "title": "On Intelligence",
        "container": None,
        "year": 2004,
        "publisher": "New York: Times Books",
        "locator": None,
        "work_type": "book",
        "canonical": False,
        "verified": True,
        "source": "prs_pub_years(hawkins-PRS-01=2004)",
        "note": "not in ACPA; author/publisher from domain knowledge -- verify vs source",
        "qc_2026_10_30": {
            "class": "VERIFIED",
            "sources": ["https://lccn.loc.gov/2004051640"],
            "corrected": False,
            "finding": "all given fields match the record",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },

    # ---------------- mcgilchrist ----------------
    "mcgilchrist-2009-master-and-his-emissary": {
        "thinker": "mcgilchrist",
        "authors": ["Iain McGilchrist"],
        "title": "The Master and His Emissary: The Divided Brain and the Making of the Western World",
        "container": None,
        "year": 2009,
        "publisher": "New Haven: Yale University Press",
        "locator": "Expanded ed. 2019",
        "work_type": "book",
        "canonical": True,
        "verified": True,
        "source": "ACPA + prs_pub_years(mcgilchrist-PRS-01=2009)",
        "note": "canonical pick",
        "qc_2026_10_30": {
            "class": "VERIFIED",
            "sources": ["https://lccn.loc.gov/2009011977", "https://search.worldcat.org/title/1085890369"],
            "corrected": False,
            "finding": "all given fields match the record",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },
    "mcgilchrist-2021-matter-with-things": {
        "thinker": "mcgilchrist",
        "authors": ["Iain McGilchrist"],
        "title": "The Matter with Things: Our Brains, Our Delusions, and the Unmaking of the World",
        "container": None,
        "year": 2021,
        "publisher": "London: Perspectiva Press",
        "locator": "2 vols.",
        "work_type": "book",
        "canonical": False,
        "verified": True,
        "source": "ACPA + prs_pub_years(mcgilchrist-PRS-02=2021)",
        "note": "",
        "qc_2026_10_30": {
            "class": "VERIFIED",
            "sources": ["https://search.worldcat.org/zh-tw/title/1287050088", "https://openlibrary.org/works/OL26353853W"],
            "corrected": False,
            "finding": "all given fields match the record",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },

    # ---------------- fredrickson ----------------
    "fredrickson-2013-love-2-0": {
        "thinker": "fredrickson",
        "authors": ["Barbara L. Fredrickson"],
        "title": "Love 2.0: How Our Supreme Emotion Affects Everything We Think, Do, Feel, and Become",
        "container": None,
        "year": 2013,
        "publisher": "New York: Hudson Street Press",
        "locator": None,
        "work_type": "book",
        "canonical": True,
        "verified": True,
        "source": "ACPA + prs_pub_years(fredrickson-PRS-02=2013)",
        "note": "canonical pick (positivity resonance); first edition, per Tom 2026-10-30",
        "qc_2026_10_30": {
            "class": "CORRECTABLE",
            "sources": ["https://lccn.loc.gov/2012018970", "https://openlibrary.org/works/OL18823112W", "https://www.loc.gov/item/2012018970/"],
            "corrected": True,
            "finding": "The subtitle given belonged to the Plume paperback. On Tom's ruling of 2026-10-30 the entry is the first edition (New York: Hudson Street Press, 2013), subtitle as the Library of Congress record 2012018970 gives it ('Love 2.0 : how our supreme emotion affects everything we think, do, feel, and become', read 2026-10-30 at https://www.loc.gov/item/2012018970/).",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },
    "fredrickson-1998-what-good-positive-emotions": {
        "thinker": "fredrickson",
        "authors": ["Barbara L. Fredrickson"],
        "title": "What Good Are Positive Emotions?",
        "container": "Review of General Psychology",
        "year": 1998,
        "publisher": None,
        "locator": "2, no. 3: 300-319",
        "work_type": "article",
        "canonical": False,
        "verified": True,
        "source": "prs_pub_years(fredrickson-PRS-01=1998)",
        "note": "broaden-and-build classic; locator from the DOI record (QC 2026-10-30)",
        "doi": "10.1037/1089-2680.2.3.300",
        "qc_2026_10_30": {
            "class": "CORRECTABLE",
            "sources": ["https://doi.org/10.1037/1089-2680.2.3.300", "https://api.crossref.org/works/10.1037/1089-2680.2.3.300"],
            "corrected": True,
            "finding": "locator added from the DOI record",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },
    "fredrickson-2025-loving-moments-strangers": {
        "thinker": "fredrickson",
        "authors": ["Taylor N. West", "Barbara L. Fredrickson"],
        "title": "Why Loving Moments With Strangers Carry Lasting Benefits",
        "container": "Greater Good Magazine",
        "year": 2025,
        "publisher": None,
        "locator": "December 10, 2025",
        "work_type": "article",
        "canonical": False,
        "verified": True,
        "source": "ACPA",
        "note": "magazine article reporting early, unpublished findings; not a published RCT (QC 2026-10-30). Cite-key kept until after ACPA; printed as west-2025-loving-moments-strangers.",
        "url": "https://greatergood.berkeley.edu/article/item/why_loving_moments_with_strangers_carry_lasting_benefits",
        "qc_2026_10_30": {
            "class": "CORRECTABLE",
            "sources": ["https://greatergood.berkeley.edu/article/item/why_loving_moments_with_strangers_carry_lasting_benefits"],
            "corrected": True,
            "finding": "West is first on the byline (Taylor N. West); dated 10 December 2025. The article reports a three-week study as early, unpublished findings and does not call it an RCT.",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },

    # ---------------- carroll ----------------
    "carroll-2016-big-picture": {
        "thinker": "carroll",
        "authors": ["Sean Carroll"],
        "title": "The Big Picture: On the Origins of Life, Meaning, and the Universe Itself",
        "container": None,
        "year": 2016,
        "publisher": "New York: Dutton",
        "locator": None,
        "work_type": "book",
        "canonical": True,
        "verified": True,
        "source": "ACPA + prs_pub_years(carroll-PRS-02=2016)",
        "note": "canonical pick (poetic naturalism)",
        "qc_2026_10_30": {
            "class": "VERIFIED",
            "sources": ["https://lccn.loc.gov/2015050590"],
            "corrected": False,
            "finding": "all given fields match the record",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },
    "carroll-2019-something-deeply-hidden": {
        "thinker": "carroll",
        "authors": ["Sean Carroll"],
        "title": "Something Deeply Hidden: Quantum Worlds and the Emergence of Spacetime",
        "container": None,
        "year": 2019,
        "publisher": "New York: Dutton",
        "locator": None,
        "work_type": "book",
        "canonical": False,
        "verified": True,
        "source": "prs_pub_years(carroll-PRS-18=2019)",
        "note": "not in ACPA; subtitle/publisher from domain knowledge -- verify vs source",
        "qc_2026_10_30": {
            "class": "VERIFIED",
            "sources": ["https://openlibrary.org/works/OL20128006W"],
            "corrected": False,
            "finding": "all given fields match the record",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },

    # ---------------- arkanihamed ----------------
    "arkanihamed-2014-amplituhedron": {
        "thinker": "arkanihamed",
        "authors": ["Nima Arkani-Hamed", "Jaroslav Trnka"],
        "title": "The Amplituhedron",
        "container": "Journal of High Energy Physics",
        "year": 2014,
        "publisher": None,
        "locator": "2014, no. 10: 30",
        "work_type": "article",
        "canonical": True,
        "verified": True,
        "source": "ACPA + prs_pub_years(arkanihamed-PRS-02=2013)",
        "note": "canonical pick; ACPA dates JHEP publication 2014 (preprint 2013)",
        "qc_2026_10_30": {
            "class": "VERIFIED",
            "sources": ["https://doi.org/10.1007/JHEP10(2014"],
            "corrected": False,
            "finding": "all given fields match the record",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },
    "arkanihamed-1998-hierarchy-problem-new-dimensions": {
        "thinker": "arkanihamed",
        "authors": ["Nima Arkani-Hamed", "Savas Dimopoulos", "Gia Dvali"],
        "title": "The Hierarchy Problem and New Dimensions at a Millimeter",
        "container": "Physics Letters B",
        "year": 1998,
        "publisher": None,
        "locator": "429, no. 3-4: 263-272",
        "work_type": "article",
        "canonical": False,
        "verified": True,
        "source": "prs_pub_years(arkanihamed-PRS-01=1998)",
        "note": "large-extra-dimensions paper; locator from the DOI record (QC 2026-10-30)",
        "doi": "10.1016/S0370-2693(98)00466-3",
        "qc_2026_10_30": {
            "class": "CORRECTABLE",
            "sources": ["https://doi.org/10.1016/S0370-2693(98)00466-3"],
            "corrected": True,
            "finding": "locator added from the DOI record",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },

    # ---------------- wolfram ----------------
    "wolfram-2020-project-fundamental-theory": {
        "thinker": "wolfram",
        "authors": ["Stephen Wolfram"],
        "title": "A Project to Find the Fundamental Theory of Physics",
        "container": None,
        "year": 2020,
        "publisher": "Wolfram Media",
        "locator": "https://www.wolframphysics.org",
        "work_type": "book",
        "canonical": True,
        "verified": True,
        "source": "ACPA + prs_pub_years(wolfram-PRS-02=2020)",
        "note": "canonical pick",
        "qc_2026_10_30": {
            "class": "VERIFIED",
            "sources": ["https://openlibrary.org/works/OL20785985W"],
            "corrected": False,
            "finding": "all given fields match the record",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },
    "wolfram-2022-observer-theory": {
        "thinker": "wolfram",
        "authors": ["Stephen Wolfram"],
        "title": "Observer Theory",
        "container": "Stephen Wolfram Writings",
        "year": 2023,
        "publisher": None,
        "locator": "December 11, 2023",
        "work_type": "web essay",
        "canonical": False,
        "verified": True,
        "source": "ACPA",
        "note": "web essay (QC 2026-10-30). Cite-key kept until after ACPA; printed as wolfram-2023-observer-theory.",
        "doi": "10.31855/afd076b9-7b8",
        "url": "https://writings.stephenwolfram.com/2023/12/observer-theory/",
        "qc_2026_10_30": {
            "class": "CORRECTABLE",
            "sources": ["https://writings.stephenwolfram.com/2023/12/observer-theory/", "https://writings.stephenwolfram.com/2023/12/", "https://www.complex-systems.com/issues/31-4/"],
            "corrected": True,
            "finding": "Venue, year and volume were invented (Complex Systems 31 no. 4); the essay is real, on Wolfram's own site, with a DOI.",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },
    "wolfram-2002-new-kind-of-science": {
        "thinker": "wolfram",
        "authors": ["Stephen Wolfram"],
        "title": "A New Kind of Science",
        "container": None,
        "year": 2002,
        "publisher": "Champaign, IL: Wolfram Media",
        "locator": None,
        "work_type": "book",
        "canonical": False,
        "verified": True,
        "source": "prs_pub_years(wolfram-PRS-01=2002)",
        "note": "not in ACPA; from domain knowledge -- verify vs source",
        "qc_2026_10_30": {
            "class": "VERIFIED",
            "sources": ["https://lccn.loc.gov/2001046603"],
            "corrected": False,
            "finding": "all given fields match the record",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },
    "wolfram-2026-metaphysics-and-the-ruliad": {
        "thinker": "wolfram",
        "authors": ["Stephen Wolfram"],
        "title": "What Ultimately Is There? Metaphysics and the Ruliad",
        "container": "Stephen Wolfram Writings",
        "year": 2026,
        "publisher": None,
        "locator": "February 2026",
        "work_type": "web essay",
        "canonical": False,
        "verified": True,
        "source": "wolfram/wiki.md (wiki cross-check 2026-07-17)",
        "note": "web essay; the commentary's short title is 'Metaphysics and the Ruliad' (QC 2026-10-30)",
        "url": "https://writings.stephenwolfram.com/2026/02/what-ultimately-is-there-metaphysics-and-the-ruliad/",
        "qc_2026_10_30": {
            "class": "CORRECTABLE",
            "sources": ["https://writings.stephenwolfram.com/2026/02/what-ultimately-is-there-metaphysics-and-the-ruliad/embed/"],
            "corrected": True,
            "finding": "The title was truncated; it is a web essay. The exact day in February is not shown on the page.",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },

    # ---------------- kastrup ----------------
    "kastrup-2019-idea-of-the-world": {
        "thinker": "kastrup",
        "authors": ["Bernardo Kastrup"],
        "title": "The Idea of the World: A Multi-Disciplinary Argument for the Mental Nature of Reality",
        "container": None,
        "year": 2019,
        "publisher": "Winchester: Iff Books",
        "locator": None,
        "work_type": "book",
        "canonical": True,
        "verified": True,
        "source": "ACPA + prs_pub_years(kastrup-PRS-02=2019)",
        "note": "canonical pick; matches foundation §2 example cite-key",
        "qc_2026_10_30": {
            "class": "VERIFIED",
            "sources": ["https://vaski.finna.fi/Record/vaski.4155402"],
            "corrected": False,
            "finding": "all given fields match the record",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },
    "kastrup-2020-decoding-schopenhauer": {
        "thinker": "kastrup",
        "authors": ["Bernardo Kastrup"],
        "title": "Decoding Schopenhauer's Metaphysics: The Key to Understanding How It Solves the Hard Problem of Consciousness and the Paradoxes of Quantum Mechanics",
        "container": None,
        "year": 2020,
        "publisher": "Winchester, UK: Iff Books",
        "locator": None,
        "work_type": "book",
        "canonical": False,
        "verified": True,
        "source": "ACPA",
        "note": "subtitle from the HHU catalogue record (QC 2026-10-30)",
        "qc_2026_10_30": {
            "class": "CORRECTABLE",
            "sources": ["https://katalog.ulb.hhu.de/Record/9947446403206443", "https://openlibrary.org/works/OL21164351W"],
            "corrected": True,
            "finding": "subtitle added from the catalogue record",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },
    "kastrup-2014-why-materialism-is-baloney": {
        "thinker": "kastrup",
        "authors": ["Bernardo Kastrup"],
        "title": "Why Materialism Is Baloney: How True Skeptics Know There Is No Death and Fathom Answers to Life, the Universe, and Everything",
        "container": None,
        "year": 2014,
        "publisher": "Winchester: Iff Books",
        "locator": None,
        "work_type": "book",
        "canonical": False,
        "verified": True,
        "source": "prs_pub_years(kastrup-PRS-01=2014)",
        "note": "not in ACPA; from domain knowledge -- verify subtitle vs source",
        "qc_2026_10_30": {
            "class": "VERIFIED",
            "sources": ["https://openlibrary.org/works/OL20033271W"],
            "corrected": False,
            "finding": "all given fields match the record",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },

    # ---------------- stump ----------------
    "stump-2010-wandering-in-darkness": {
        "thinker": "stump",
        "authors": ["Eleonore Stump"],
        "title": "Wandering in Darkness: Narrative and the Problem of Suffering",
        "container": None,
        "year": 2010,
        "publisher": "Oxford: Oxford University Press",
        "locator": None,
        "work_type": "book",
        "canonical": True,
        "verified": True,
        "source": "ACPA + prs_pub_years(stump-PRS-02=2010)",
        "note": "canonical pick; per TRV memory PRS-05=union, PRS-11=Franciscan second-person knowledge map here",
        "qc_2026_10_30": {
            "class": "VERIFIED",
            "sources": ["https://lccn.loc.gov/2010927167"],
            "corrected": False,
            "finding": "all given fields match the record",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },
    "stump-2003-aquinas": {
        "thinker": "stump",
        "authors": ["Eleonore Stump"],
        "title": "Aquinas",
        "container": None,
        "year": 2003,
        "publisher": "London: Routledge",
        "locator": None,
        "work_type": "book",
        "canonical": False,
        "verified": True,
        "source": "ACPA + prs_pub_years(stump-PRS-01=2003)",
        "note": "soul-as-form / agent causation",
        "qc_2026_10_30": {
            "class": "VERIFIED",
            "sources": ["https://lccn.loc.gov/2002036629"],
            "corrected": False,
            "finding": "all given fields match the record",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },

    # ---------------- wright ----------------
    "wright-1992-new-testament-people-of-god": {
        "thinker": "wright",
        "authors": ["N. T. Wright"],
        "title": "The New Testament and the People of God",
        "container": "Christian Origins and the Question of God, vol. 1",
        "year": 1992,
        "publisher": "London: SPCK; Minneapolis: Fortress Press",
        "locator": None,
        "work_type": "book",
        "canonical": True,
        "verified": True,
        "source": "wright/wiki.md (critical realism + five-act) + prs_pub_years(wright-PRS-01=1992)",
        "note": "canonical pick; publisher from domain knowledge -- verify vs source",
        "qc_2026_10_30": {
            "class": "VERIFIED",
            "sources": ["https://lccn.loc.gov/92019348", "https://openlibrary.org/works/OL13538425W"],
            "corrected": False,
            "finding": "all given fields match the record",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },
    "wright-2003-resurrection-son-of-god": {
        "thinker": "wright",
        "authors": ["N. T. Wright"],
        "title": "The Resurrection of the Son of God",
        "container": "Christian Origins and the Question of God, vol. 3",
        "year": 2003,
        "publisher": "London: SPCK; Minneapolis: Fortress Press",
        "locator": None,
        "work_type": "book",
        "canonical": False,
        "verified": True,
        "source": "foundation §2 example cite-key + wright/wiki.md",
        "note": "grounds resurrection-as-history claim; publisher from domain knowledge -- verify",
        "qc_2026_10_30": {
            "class": "VERIFIED",
            "sources": ["https://lccn.loc.gov/2003446601"],
            "corrected": False,
            "finding": "all given fields match the record",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },
    "wright-2008-surprised-by-hope": {
        "thinker": "wright",
        "authors": ["N. T. Wright"],
        "title": "Surprised by Hope: Rethinking Heaven, the Resurrection, and the Mission of the Church",
        "container": None,
        "year": 2008,
        "publisher": "New York: HarperOne",
        "locator": None,
        "work_type": "book",
        "canonical": False,
        "verified": True,
        "source": "wright/wiki.md (PRS-05/06: salvation vs disembodied-heaven escapism)",
        "note": "grounds the ingested salvation open-questions; from domain knowledge -- verify vs source",
        "qc_2026_10_30": {
            "class": "VERIFIED",
            "sources": ["https://lccn.loc.gov/2008297998"],
            "corrected": False,
            "finding": "all given fields match the record",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },

    # ---------------- rohr ----------------
    "rohr-2019-universal-christ": {
        "thinker": "rohr",
        "authors": ["Richard Rohr"],
        "title": "The Universal Christ: How a Forgotten Reality Can Change Everything We See, Hope For, and Believe",
        "container": None,
        "year": 2019,
        "publisher": "New York: Convergent Books",
        "locator": None,
        "work_type": "book",
        "canonical": True,
        "verified": True,
        "source": "rohr/wiki.md (Universal Christ theology) + foundation §2 example cite-key",
        "note": "canonical pick; publisher from domain knowledge -- verify vs source",
        "qc_2026_10_30": {
            "class": "VERIFIED",
            "sources": ["https://openlibrary.org/works/OL20161518W"],
            "corrected": False,
            "finding": "all given fields match the record",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },
    "rohr-2009-naked-now": {
        "thinker": "rohr",
        "authors": ["Richard Rohr"],
        "title": "The Naked Now: Learning to See as the Mystics See",
        "container": None,
        "year": 2009,
        "publisher": "New York: Crossroad",
        "locator": None,
        "work_type": "book",
        "canonical": False,
        "verified": True,
        "source": "rohr/wiki.md (non-dual awareness) + prs_pub_years(rohr-PRS-01=2009)",
        "note": "publisher from domain knowledge -- verify vs source",
        "qc_2026_10_30": {
            "class": "VERIFIED",
            "sources": ["https://lccn.loc.gov/2009030838"],
            "corrected": False,
            "finding": "all given fields match the record",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },
    "rohr-2011-falling-upward": {
        "thinker": "rohr",
        "authors": ["Richard Rohr"],
        "title": "Falling Upward: A Spirituality for the Two Halves of Life",
        "container": None,
        "year": 2011,
        "publisher": "San Francisco: Jossey-Bass",
        "locator": None,
        "work_type": "book",
        "canonical": False,
        "verified": True,
        "source": "rohr/wiki.md (order-disorder-reorder; two halves of life) + prs_pub_years(rohr-PRS-02=2011)",
        "note": "publisher from domain knowledge -- verify vs source",
        "qc_2026_10_30": {
            "class": "VERIFIED",
            "sources": ["https://lccn.loc.gov/2010049429"],
            "corrected": False,
            "finding": "all given fields match the record",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },

    # ---------------- loughran (PRS-form author) ----------------
    "loughran-2026-prs-synergistic-coil-form": {
        "thinker": "loughran",
        "authors": ["Thomas Loughran"],
        "title": "The Problem-Resource-Solution (PRS) Triplet and Synergistic Coil Method",
        "container": "C2A2 / Resurrecting Civility (Karpathy wiki)",
        "year": 2026,
        "publisher": "University of Notre Dame (unpublished / in preparation)",
        "locator": "wiki/traditions/loughran/",
        "work_type": "preprint",
        "canonical": True,
        "verified": False,
        "source": "loughran/wiki.md + foundation §3 (loughran = PRS-form scaffolding)",
        "note": "the FORM itself: a PRS-id endnote resolves to Loughran as author of the form, distinct from the underlying thinker work",
        "qc_2026_10_30": {
            "class": "NOT A PUBLICATION",
            "sources": [],
            "corrected": False,
            "finding": "Internal C2A2 wiki material (wiki/traditions/loughran/ exists in the repo). The 'University of Notre Dame' publisher line implies an institutional publication; Tom to decide whether to keep it. Left as is for now on Tom's ruling of 2026-10-30.",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },
    "loughran-2021-computational-natural-law": {
        "thinker": "loughran",
        "authors": ["Thomas Loughran"],
        "title": "Toward a Computational Natural Law Defense of the Sanctity of Human Life",
        "container": "de Nicola Center for Ethics and Culture, University of Notre Dame",
        "year": 2021,
        "publisher": "University of Notre Dame (paper submitted 2021)",
        "locator": None,
        "work_type": "preprint",
        "canonical": False,
        "verified": True,
        "source": "ACPA + prs_pub_years(loughran-PRS-01=2021)",
        "note": "unpublished submitted paper; title and year confirmed by Tom Loughran, 2026-10-30 (author's confirmation, not a catalogue check)",
        "qc_2026_10_30": {
            "class": "CONFIRMED BY AUTHOR",
            "sources": [],
            "corrected": False,
            "qc_class": "UNDETERMINED",
            "finding": "Unpublished submitted paper (de Nicola Center for Ethics and Culture, University of Notre Dame, 2021); the QC classed it UNDETERMINED and did not check it, by instruction. Title and year confirmed by Tom Loughran, 2026-10-30. Not checked against any catalogue.",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
        "accepted_by": "Title and year confirmed by Tom Loughran, 2026-10-30",
    },

    # ---------------- macintyre ----------------
    "macintyre-1981-after-virtue": {
        "thinker": "macintyre",
        "authors": ["Alasdair MacIntyre"],
        "title": "After Virtue: A Study in Moral Theory",
        "container": None,
        "year": 1981,
        "publisher": "Notre Dame: University of Notre Dame Press",
        "locator": "3rd ed. 2007",
        "work_type": "book",
        "canonical": True,
        "verified": True,
        "source": "ACPA + prs_pub_years(macintyre-PRS-02=1981)",
        "note": "canonical pick; living-tradition definition, practice-virtue-institution triad",
        "qc_2026_10_30": {
            "class": "VERIFIED",
            "sources": ["https://lccn.loc.gov/80053073", "https://lccn.loc.gov/2006102640", "https://bookshare.org/browse/book/277914"],
            "corrected": False,
            "finding": "all given fields match the record",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },
    "macintyre-1988-whose-justice": {
        "thinker": "macintyre",
        "authors": ["Alasdair MacIntyre"],
        "title": "Whose Justice? Which Rationality?",
        "container": None,
        "year": 1988,
        "publisher": "Notre Dame: University of Notre Dame Press",
        "locator": None,
        "work_type": "book",
        "canonical": False,
        "verified": True,
        "source": "ACPA",
        "note": "second-first-language; tradition-constituted rationality",
        "qc_2026_10_30": {
            "class": "VERIFIED",
            "sources": ["https://lccn.loc.gov/87040354"],
            "corrected": False,
            "finding": "all given fields match the record",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },
    "macintyre-1990-three-rival-versions": {
        "thinker": "macintyre",
        "authors": ["Alasdair MacIntyre"],
        "title": "Three Rival Versions of Moral Enquiry: Encyclopaedia, Genealogy, and Tradition",
        "container": None,
        "year": 1990,
        "publisher": "Notre Dame: University of Notre Dame Press",
        "locator": None,
        "work_type": "book",
        "canonical": False,
        "verified": True,
        "source": "ACPA",
        "note": "3RV; print date = 1990 (Tom's call 2026-07-17; delivered as 1988 Gifford Lectures, in print 1990)",
        "qc_2026_10_30": {
            "class": "VERIFIED",
            "sources": ["https://lccn.loc.gov/89029275"],
            "corrected": False,
            "finding": "all given fields match the record",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },
    "macintyre-1977-epistemological-crises": {
        "thinker": "macintyre",
        "authors": ["Alasdair MacIntyre"],
        "title": "Epistemological Crises, Dramatic Narrative and the Philosophy of Science",
        "container": "The Monist",
        "year": 1977,
        "publisher": None,
        "locator": "60, no. 4: 453-472",
        "work_type": "article",
        "canonical": False,
        "verified": True,
        "source": "prs_pub_years(macintyre-PRS-01=1977)",
        "note": "classic epistemological-crisis paper; locator from the DOI record (QC 2026-10-30)",
        "doi": "10.5840/monist197760427",
        "qc_2026_10_30": {
            "class": "CORRECTABLE",
            "sources": ["https://doi.org/10.5840/monist197760427"],
            "corrected": True,
            "finding": "locator added from the DOI record",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },
    "macintyre-2016-natural-law-response": {
        "thinker": "macintyre",
        "authors": ["Alasdair MacIntyre"],
        "title": "From Answers to Questions: A Response to the Responses",
        "container": "Intractable Disputes about the Natural Law: Alasdair MacIntyre and Critics",
        "year": 2009,
        "publisher": "Notre Dame, IN: University of Notre Dame Press",
        "locator": "313-351",
        "work_type": "chapter",
        "canonical": False,
        "verified": True,
        "source": "ACPA",
        "note": "MacIntyre's reply in Cunningham, ed., 2009 (QC 2026-10-30). Cite-key kept until after ACPA; printed as macintyre-2009-answers-to-questions.",
        "container_editors": "Lawrence S. Cunningham",
        "qc_2026_10_30": {
            "class": "MISATTRIBUTED / CONFLATED",
            "sources": ["https://muse.jhu.edu/book/6004", "https://search.law.villanova.edu/Record/89370/TOC", "https://api.crossref.org/journals/1051-3558/works?filter=from-pub-date:2016-01,until-pub-date:2016-12"],
            "corrected": True,
            "finding": "No such item: ACPQ 90 no. 2 (2016) is the Anscombe issue and Crossref lists no MacIntyre item in ACPQ 2016. Replaced, on Tom's ruling of 2026-10-30, by MacIntyre's reply to his critics in the 2009 Cunningham volume.",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },

    # ============ non-roster shared reference works (cited/quoted across the corpus) ============
    "aquinas-summa-theologiae": {
        "thinker": "aquinas",
        "authors": ["Thomas Aquinas"],
        "title": "Summa Theologica",
        "container": None,
        "year": 1981,
        "publisher": "Translated by the Fathers of the English Dominican Province. Westminster, MD: Christian Classics",
        "locator": "5 vols. Reprint of the Benziger Bros. edition, New York, 1947",
        "work_type": "book",
        "canonical": True,
        "verified": True,
        "source": "ACPA",
        "note": "PRIMARY TEXT the whole corpus comments on; cite in text by Part, Question, Article. Tom believes this English Dominican translation is the one the commentary quotes, but is not certain (2026-10-30): to be confirmed.",
        "qc_2026_10_30": {
            "class": "CORRECTABLE",
            "sources": ["https://opac.ucu.edu.ua/bib/227220", "https://www.abebooks.com/9780870610639/Summa-Theologica-Aquinas-Saint-Thomas-0870610635/plp", "https://nantilus.univ-nantes.fr/vufind/Record/PPN073206245?lng=en"],
            "corrected": True,
            "finding": "The 1981 set is titled Summa Theologica, and 1981 is the Christian Classics reprint date of the Benziger Bros. edition (New York, 1947; one catalogue gives 1948); the translation first appeared in 1911.",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },
    "kuhn-1962-structure-scientific-revolutions": {
        "thinker": "kuhn",
        "authors": ["Thomas S. Kuhn"],
        "title": "The Structure of Scientific Revolutions",
        "container": None,
        "year": 1962,
        "publisher": "Chicago: University of Chicago Press",
        "locator": "4th ed. 2012",
        "work_type": "book",
        "canonical": True,
        "verified": True,
        "source": "ACPA",
        "note": "non-roster; paradigm-shift reference",
        "qc_2026_10_30": {
            "class": "VERIFIED",
            "sources": ["https://lccn.loc.gov/62019621", "https://www.press.uchicago.edu/ucp/books/book/chicago/S/bo13179781.html"],
            "corrected": False,
            "finding": "all given fields match the record",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },
    "cunningham-2007-intractable-disputes": {
        "thinker": "cunningham",
        "authors": ["Lawrence S. Cunningham"],
        "title": "Intractable Disputes about the Natural Law: Alasdair MacIntyre and Critics",
        "container": None,
        "year": 2009,
        "publisher": "Notre Dame, IN: University of Notre Dame Press",
        "locator": None,
        "work_type": "book",
        "canonical": True,
        "verified": True,
        "source": "ACPA",
        "note": "edited volume: MacIntyre's lead essay 'Intractable Moral Disagreements' (pp. 1-52), eight responses, his reply (pp. 313-351). ISBN 978-0-268-02300-3 (MUSE). Paired with macintyre-2016-natural-law-response. Cite-key kept until after ACPA; printed as cunningham-2009-intractable-disputes.",
        "role": "editor",
        "qc_2026_10_30": {
            "class": "MISATTRIBUTED / CONFLATED",
            "sources": ["https://muse.jhu.edu/book/6004", "https://colectivo.uloyola.es/Record/T189278?lng=en", "https://search.law.villanova.edu/Record/89370/TOC", "https://api.crossref.org/journals/1051-3558/works?filter=from-pub-date:2007-01,until-pub-date:2007-04", "https://doi.org/10.5840/acpq200781145"],
            "corrected": True,
            "finding": "No such ACPQ article (ACPQ 81 no. 1 pp. 1-20 is Hause). Replaced, on Tom's ruling of 2026-10-30, by the 2009 Notre Dame Press volume that holds the real MacIntyre exchange.",
            "report": "ACPA-2026-print/works_cited/qc/qc_report.md",
        },
    },
}

# `verified` is set per entry (above). In the July version a loop here set every entry to
# verified:true without checking it; see META['status'] for what was found on 2026-10-30.

ROSTER = ["levin", "friston", "hoffman", "hawkins", "mcgilchrist", "fredrickson",
          "carroll", "arkanihamed", "wolfram", "kastrup", "stump",
          "wright", "rohr", "loughran", "macintyre"]
NONROSTER = ["aquinas", "kuhn", "cunningham"]

DISPLAY = {
    "levin": "Michael Levin", "friston": "Karl Friston", "hoffman": "Donald Hoffman",
    "hawkins": "Jeff Hawkins", "mcgilchrist": "Iain McGilchrist",
    "fredrickson": "Barbara Fredrickson", "carroll": "Sean Carroll",
    "arkanihamed": "Nima Arkani-Hamed", "wolfram": "Stephen Wolfram",
    "kastrup": "Bernardo Kastrup", "stump": "Eleonore Stump", "wright": "N. T. Wright",
    "rohr": "Richard Rohr", "loughran": "Thomas Loughran", "macintyre": "Alasdair MacIntyre",
    "aquinas": "Thomas Aquinas", "kuhn": "Thomas S. Kuhn", "cunningham": "Lawrence S. Cunningham",
}

META = {
    "schema": "commentary-apparatus/works_cited v1 (foundation Ref&Link §2)",
    "generated": "2026-07-17",
    "generator": "commentary-apparatus/build_works_cited.py",
    "status": "CORRECTED 2026-10-30. The July status line read: 'all 46 entries CONFIRMED by Tom 2026-07-17 (verified:true)'. That was not true: the verified:true flags were set in bulk by this generator (a loop setting every entry to true), without any entry being checked against a source. On 2026-10-30 every entry was checked against an authoritative record (Crossref DOI records, Library of Congress, Open Library, publisher and library catalogue pages): see ACPA-2026-print/works_cited/qc/qc_report.md and qc_corrections.json beside it (Tom's ACPA print folder, next to this repo). Each entry's `qc_2026_10_30` field gives its class and source URLs. `verified` is now true only where the fields match an authoritative record, or the author has confirmed his own unpublished work: 44 of 46 (30 as they stood; 9 after correcting details from the cited record; 4 misattributed or conflated entries replaced by the real works, on Tom's rulings of 2026-10-30; 1 confirmed by its author, Tom Loughran, 2026-10-30, not by a catalogue check: loughran-2021-computational-natural-law). verified:false: hoffman-2026-multiscale-logic-collective-intelligence, loughran-2026-prs-synergistic-coil-form (undetermined, or internal and not a publication). 3RV print date = 1990 per Tom. Per-entry `note` fields were updated where an entry was corrected; elsewhere they keep their July provenance, and a 'verify vs source' there is answered by `qc_2026_10_30`.",
    "grounding_inputs": ["wiki/ACPA_2026_references.md", "wiki/master/prs_pub_years.json", "wiki/traditions/<all 15 tags>/wiki.md (cross-checked 2026-07-17)"],
    "caveats": ["wiki.md cross-check COMPLETE for all 15 roster tags 2026-07-17 (device re-auth cleared the mid-session 'untrusted' block). Cross-check confirmed every canonical pick; it added hoffman-2026-multiscale-logic and wolfram-2026-metaphysics-and-the-ruliad (recent named works), and confirmed the arkanihamed amplituhedron date convention (cite-key uses 2014 JHEP publication per ACPA; wiki cites the 2013 arXiv preprint).", "`canonical:true` marks one designated primary work per roster thinker -- these are seed picks, NOT confirmed against the oracle/guardrail memories; Tom confirms.", "Scripture, Catechism, and council/magisterial texts are NOT enumerated here -- they are added per verbatim quote in the reconcile / quote-verification pass (foundation §6.5).", "New optional fields since 2026-10-30: `doi`, `url`, `role` ('editor'/'editors'), `container_editors` (for a chapter), and work_type values 'chapter' and 'web essay'; render_entry handles them."],
    "cite_key_convention": "surname-year-shortslug, lowercase ASCII, hyphen-minus only; first-author key; collisions -a/-b",
    "roster_tags": ROSTER,
    "nonroster_reference_tags": NONROSTER,
    "corrected": "2026-10-30",
    "qc_report": "ACPA-2026-print/works_cited/qc/qc_report.md",
    "cite_key_renames_deferred": "Cite-keys are unchanged on purpose: a rename ripples into reconciliation.json, reconcile_decisions.json (the review gate) and the PRS-to-key maps. Deferred until after ACPA 2026 (Tom, 2026-10-30). Keys whose year or first author no longer matches their entry, with the key the ACPA printing displays instead (ACPA-2026-print/works_cited/display_keys.json): levin-2022-cognitive-light-cones -> levin-2022-tame; levin-2020-xenobots -> kriegman-2020-scalable-pipeline; cunningham-2007-intractable-disputes -> cunningham-2009-intractable-disputes; macintyre-2016-natural-law-response -> macintyre-2009-answers-to-questions; wolfram-2022-observer-theory -> wolfram-2023-observer-theory; fredrickson-2025-loving-moments-strangers -> west-2025-loving-moments-strangers.",
}


def chicago_authors(names):
    """First author inverted to 'Last, First'; the rest natural order. 'and others' -> 'et al.'."""
    if not names:
        return ""
    def invert(n):
        parts = n.rsplit(" ", 1)
        return f"{parts[1]}, {parts[0]}" if len(parts) == 2 else n
    names = [("et al." if n == "and others" else n) for n in names]
    if names[0] == "et al.":
        return "et al."
    first = invert(names[0])
    rest = names[1:]
    if not rest:
        return first
    if rest == ["et al."]:
        return f"{first}, et al."
    if len(rest) == 1:
        return f"{first}, and {rest[0]}"
    return first + ", " + ", ".join(rest[:-1]) + f", and {rest[-1]}"


def _term(s):
    """Ensure exactly one terminal period, but leave ? and ! as-is."""
    s = s.rstrip()
    return s if s.endswith((".", "?", "!")) else s + "."


def _q_title(t):
    """Title in quotes, Chicago: period inside quotes unless title ends in ? or !."""
    return f'"{t}"' if t.endswith(("?", "!")) else f'"{t}."'


def _access(w):
    """Chicago access line: the DOI as a URL (preferred), else the URL; '' if neither is recorded."""
    if w.get("doi"):
        return f"https://doi.org/{w['doi']}."
    if w.get("url"):
        return f"{w['url']}."
    return ""


def render_entry(k, w):
    author_seg = chicago_authors(w["authors"]).rstrip(".") + "."
    if w.get("role") in ("editor", "editors"):        # added 2026-10-30: edited volumes
        author_seg = chicago_authors(w["authors"]) + (", eds." if len(w["authors"]) > 1 else ", ed.")
    title = w["title"]
    yr = w["year"]
    loc = w.get("locator")
    cont = w.get("container")
    pub = w.get("publisher")
    wt = w["work_type"]

    # work types added 2026-10-30 (existing types below render exactly as before)
    if wt == "chapter":
        eds = f", edited by {w['container_editors']}" if w.get("container_editors") else ""
        s = f"{author_seg} {_q_title(title)} In *{cont}*{eds}, {loc}. {pub}, {yr}."
    elif wt in ("web essay", "podcast"):
        s = _term(f"{author_seg} {_q_title(title)} *{cont}*, {loc}")
    elif wt == "talk":
        s = _term(f"{author_seg} {_q_title(title)} {cont}, {loc}")
    elif wt == "podcast series":
        s = _term(f"{author_seg} *{title}*. Podcast series. {pub}, {loc}")
    elif wt == "article":
        if loc and ": " in loc:                 # "vol, no. N: pages"
            volpart, pages = loc.split(": ", 1)
            mid = f"*{cont}* {volpart} ({yr}): {pages}"
        elif loc and not loc[0].isdigit():       # date-style (magazine)
            mid = f"*{cont}*, {loc}"
        elif loc:                                 # volume only, no pages
            mid = f"*{cont}* {loc} ({yr})"
        else:
            mid = f"*{cont}* ({yr})"
        s = _term(f"{author_seg} {_q_title(title)} {mid}")
    elif wt == "preprint":
        s = _term(f"{author_seg} {_q_title(title)} {cont or ''} ({yr})".replace("  ", " "))
    else:  # book (with or without a series in `container`)
        segs = [author_seg, f"*{title}*."]
        if cont:
            segs.append(f"{cont}.")
        segs.append(f"{pub}, {yr}." if pub else f"{yr}.")
        if loc:
            segs.append(_term(loc))
        s = " ".join(segs)
    if _access(w):                                  # only entries that record a doi/url (added 2026-10-30)
        s = f"{s} {_access(w)}"

    flags = []
    if w["canonical"]:
        flags.append("**canonical**")
    if not w["verified"]:
        flags.append("unverified")
    tag = f"  \n  `{k}`" + (f" — {', '.join(flags)}" if flags else "")
    note = w.get("note")
    if note:
        tag += f" — _{note}_"
    return f"- {s}{tag}"


def main():
    doc = {"_meta": META, "works": WORKS}
    with open("/tmp/works_cited.json", "w") as f:
        json.dump(doc, f, indent=2, ensure_ascii=False)

    n_ver = sum(1 for w in WORKS.values() if w["verified"])
    unver = sorted(k for k, w in WORKS.items() if not w["verified"])
    auth = sorted(k for k, w in WORKS.items() if (w.get("qc_2026_10_30") or {}).get("class") == "CONFIRMED BY AUTHOR")
    lines = []
    lines.append("---")
    lines.append("title: Works Cited — Summa 2026 Commentary")
    lines.append(f"generated: {META['generated']}")
    lines.append(f"corrected: {META.get('corrected', '')}")
    lines.append("source: commentary-apparatus/works_cited.json (DERIVED — do not hand-edit)")
    lines.append(f"status: {n_ver - len(auth)} of {len(WORKS)} entries match an authoritative record (QC "
                 f"{META.get('corrected', '')}); {len(auth)} confirmed by its author; {len(unver)} unverified")
    lines.append("---")
    lines.append("")
    lines.append("# Works Cited — Summa 2026 Commentary")
    lines.append("")
    lines.append("_Chicago notes-bibliography style. **Generated from** `works_cited.json` — never hand-edit this file "
                 "(edit the JSON, re-run `build_works_cited.py`). Per-entry `note` fields are retained as provenance._")
    lines.append("")
    lines.append(f"**{len(WORKS)}** works across **{len(ROSTER)}** roster thinkers + **{len(NONROSTER)}** shared "
                 "reference sources. `canonical` marks the designated primary work per thinker.")
    lines.append("")
    lines.append(f"> **Correction ({META.get('corrected', '')}).** This file used to say every entry had been confirmed by "
                 "Tom on 2026-07-17. That was not so: the July `verified` flags were set in bulk without checking. "
                 f"On {META.get('corrected', '')} each entry was checked against an authoritative record "
                 f"(report: `{META.get('qc_report', '')}`). {n_ver - len(auth)} now match one, after correction where needed; "
                 f"{len(auth)} unpublished work{'s' if len(auth) != 1 else ''} ({', '.join(auth)}) "
                 f"{'is' if len(auth) == 1 else 'are'} verified on the author's own confirmation, not a catalogue; "
                 f"the {len(unver)} marked _unverified_ are not matched to any record: undetermined, or an internal "
                 f"working document rather than a publication ({', '.join(unver)}). "
                 "Cite-keys are unchanged for now; some no longer match their entry's year or first author "
                 "(see `_meta.cite_key_renames_deferred` in the JSON). "
                 "Grounding: `wiki/ACPA_2026_references.md` + `wiki/master/prs_pub_years.json` + the 15 "
                 "`wiki/traditions/<tag>/wiki.md`.")
    lines.append("")

    lines.append("## Roster thinkers")
    lines.append("")
    for tag in ROSTER:
        ks = [k for k, w in WORKS.items() if w["thinker"] == tag]
        ks.sort(key=lambda k: WORKS[k]["year"])
        lines.append(f"### {DISPLAY[tag]}  \n`{tag}`")
        lines.append("")
        for k in ks:
            lines.append(render_entry(k, WORKS[k]))
        lines.append("")

    lines.append("## Shared reference sources (non-roster)")
    lines.append("")
    for tag in NONROSTER:
        ks = [k for k, w in WORKS.items() if w["thinker"] == tag]
        ks.sort(key=lambda k: WORKS[k]["year"])
        lines.append(f"### {DISPLAY[tag]}  \n`{tag}`")
        lines.append("")
        for k in ks:
            lines.append(render_entry(k, WORKS[k]))
        lines.append("")

    lines.append("---")
    lines.append("")
    lines.append("### Not yet enumerated (added in the reconcile / quote-verification pass, foundation §6.5)")
    lines.append("")
    lines.append("Scripture (by cited translation), the *Catechism* (by paragraph), and council/magisterial texts are "
                 "registered per verbatim quotation as the corpus is harvested — not seeded here, to avoid speculative "
                 "entries.")
    lines.append("")

    with open("/tmp/Works cited.md", "w") as f:
        f.write("\n".join(lines))

    # sanity checks
    assert len(WORKS) == len(set(WORKS.keys())), "duplicate cite_key"
    for k in WORKS:
        assert k == k.lower(), f"cite_key not lowercase: {k}"
        assert all(c.isalnum() or c == "-" for c in k), f"cite_key has non-ASCII/non-hyphen: {k}"
    for tag in ROSTER:
        cans = [k for k, w in WORKS.items() if w["thinker"] == tag and w["canonical"]]
        assert len(cans) == 1, f"roster tag {tag} has {len(cans)} canonical works (want exactly 1)"
        assert any(w["thinker"] == tag for w in WORKS.values()), f"roster tag {tag} has 0 works"
    print(f"OK: {len(WORKS)} works, {len(ROSTER)} roster tags each with exactly 1 canonical, "
          f"{len(NONROSTER)} non-roster tags.")
    from collections import Counter
    c = Counter(w["thinker"] for w in WORKS.values())
    for tag in ROSTER + NONROSTER:
        print(f"  {tag}: {c[tag]}")


if __name__ == "__main__":
    main()
