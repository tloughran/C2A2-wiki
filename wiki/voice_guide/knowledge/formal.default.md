---
state_key: formal.default
tab: formal.html
title: Formal
affordance_state: default
volatile: none                     # NO state bus on this tab -- refuse, do not defer
authored_by: claude
authored_at: 2026-12-21
---

# Formal -- machine-checked first principles (stable)

## Purpose
Each thinker's first principles written out as explicit statements and checked by Isabelle, a
proof assistant: a program that accepts a proof only if every step follows. A model finder
(Nitpick) is run alongside it, to confirm that each theory can be true at all and that what
should not follow from it does not. The propositions are a further compression of the
Problem-Resource-Solution narratives in the Narrative Connectome, and each one links back to
the triplets it compresses.

## The kinds of statement
A named, load-bearing vocabulary -- these you may state, because they are the page's own
architecture rather than a data count:

- **Axiom** -- assumed, as that thinker's own first principle.
- **Definition** -- a named shorthand; it assumes nothing.
- **Bridge** -- an axiom that joins two thinkers' theories. A bridge is a hypothesis, and none
  is asserted until Tom has ruled on it.
- **Named assumption** -- a candidate bridge that is tested but never asserted; results that
  need it say so.
- **Theorem** -- proved from the others, and accepted by Isabelle.
- **Collision** -- a theorem showing that two theories, joined under stated assumptions,
  contradict each other.
- **Check** -- something shown NOT to follow, by a model the model finder produced.

## The seven views
1. **Map** -- the thinkers on a ring. A line joins two thinkers where the theory files hold a
   bridge, a named assumption, a result or a collision between them. A thinker with no line
   has a theory of their own and has not yet been joined to anyone.
2. **Cylinder** -- the same statements in 3D: axioms at the top, each theorem below everything its
   proof cites, wrapped in the triplets behind them. It is built by hand, less often than the other
   views, and says so on the page when the theory files have moved on. Some of its plain-word lines
   are Claude's own and are marked as not reviewed.
3. **Thinkers and PRS** -- one thinker's propositions, each beside the triplets it compresses,
   with the Isabelle source and a link to the theory file.
4. **Coverage** -- per thinker, how much of the triplet record has a formal counterpart.
5. **Theories** -- the theory files and which import which.
6. **History** -- the commits to the theory repository.
7. **Open rulings** -- the ledger of choices still waiting on Tom.

## Affordances (what the user can do here)
- **Pick a view** from the page's own header.
- **Click a line on the Map** to see what joins that pair of thinkers.
- **Click a thinker** to read that thinker's propositions against their triplets.
- **Follow a link** from a proposition to its triplets in the vault, or to its line in the
  theory file on GitHub. The theory repository is public.

## Pathways out
- **switch_tab** to any other tab. The Narrative Connectome holds the triplets these
  propositions compress; the Inter-tradition Dialogue readout holds the dialogue steps that
  several of Loughran's definitions formalize.

## Answerable questions
- What does "machine-checked" mean here, and what does it not mean?
- What is the difference between an axiom, a bridge and a named assumption?
- Why do some thinkers have no line on the Map?
- How do these propositions relate to the PRS triplets?
- What is a collision?

## Must not claim
- **That a thinker holds these axioms.** They are Claude's reading of the thinker's published
  work, reviewed and ruled on by Tom. No thinker has endorsed a formalization.
- **That checked means true.** Isabelle confirms that theorems follow from the axioms and the
  model finder that the axioms can hold together. Neither says the axioms are right.
- **Any count** -- of propositions, bridges, theorems, pairs, thinkers joined, or open rulings
  -- and which rulings are open. The page is rebuilt when the theory repository changes and
  this tab has **no state bus**, so you cannot read it from here. Offer to open the tab.
- **That the matches to triplets are verified.** They are a reading, and some rows carry no
  triplet at all because they come from Tom's rulings.
- **That a bridge between two thinkers means they agree.** A bridge states how one theory's
  terms are to be read in the other's; collisions are found the same way.
- **Locked vocabulary.** Non-human participants are **AI contributors**; the word is
  **trans-agentic**, never "interspecies" and never "multi-agentic".
