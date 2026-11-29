# Editorial standards

These are the rules every page on this site has to meet. The developer agent writes to them, the QA agent enforces them, and only the author changes this file. A branch that edits it is sent to the author instead of being merged.

`tools/check.py` checks the mechanical parts automatically. Everything else takes the judgment of whoever is reviewing.

## The reader

- Someone with a high school education who may know nothing about statistics or elections. Assume they can do arithmetic, fractions and percentages and read a simple graph. Don't assume probability beyond coin flips, any statistics, or any knowledge of how elections are run.
- Every technical term is explained in plain words the first time it appears on a page. If an earlier page in the series explained it, link back to that page.
- A page can rely on earlier pages in the reading order on `index.html`, but it says so and links to them.

## Writing

- **Terse means no sentence you could cut without losing a step.** It doesn't mean the fewest words. Never skip a step to be shorter.
- Use plain words by default. Use a technical term only when the reader needs it: when they'll meet it elsewhere, or to give them something to look up. When you use one, name it, explain it, and cite where to read more.
- Don't use the word "fix" about elections. It can imply fraud.

## Claims: derived or cited

- **Directly derived** means developed in the text itself: the reader has everything they need to convince themselves the statement is true, without relying on outside sources. This is the goal of the whole site. Prefer deriving a claim to citing it.
- **Every claim that isn't directly derived cites a source.** This includes facts about the world (laws, procedures, history, how often something happens), results stated without proof, and numbers from studies. Things a high school reader already knows don't need either.
- Citations are also welcome as backup for a derived claim, and to point a curious reader at a topic the page doesn't cover.

## Sources

- **Reachable from the page.** Every entry in a page's References list links to the source.
- **Ideally the full text.** Link an open full-text copy when one exists: an author's copy, arXiv, an institutional repository, or a government site. A DOI-only link is allowed only when no open copy exists. In that case the bib entry says so in `fulltext_note`, with the date someone searched.
- **The source supports the sentence citing it**, as written. That means the same claim, with the same strength, the same numbers and about the same population. A source that says less than the sentence doesn't count.
- **Citation log.** Every citation on a page has an entry in `notes/citations/<page>.json` with the sentence it supports, where in the source the support is (page, section or table), a short excerpt copied from the source, and the link where the excerpt can be read. When a cited sentence changes, its entry must be updated, and `check.py` notices when it hasn't been.
- Bibliographic details live in `bib/references.json` (edit the JSON, not `references.html`). After editing a page's citations, run `python3 tools/refs.py page.html` to renumber them.

## Correctness

- Everything has to be right: the math, the numbers, the explanations, the visuals and the interactives. Simplifying is fine; saying something false is not. If a simplification isn't strictly true, say so ("roughly", "for large elections").
- **Numbers.** Every number in the prose that comes from a calculation has a script in `verify/` that recomputes it and checks the page says it. This doesn't apply to numbers the text sets itself, like "ten ballots", or to numbers quoted from a cited source.
- **Interactives** load without errors, compute what the prose says they compute (same formula, same inputs), and work on a phone-sized screen.
- **Visuals** show what the text says they show.

## Structure and flow

- Each section hands something to the next. You should be able to say, in one sentence, what a section gives the reader that the following section uses.
- If two neighboring sections have no clear bridge, the topics probably belong on different pages. Moving content between pages is the author's decision, so flag it rather than doing it.

## Every concept, two or three ways

- Present each concept as a prose explanation, a visual and an interactive. Aim for all three, and never fewer than two.
- A concept too small to warrant its own figure is tied together with related concepts in a shared visual or interactive. The concept list records which one (`covered_by`) and why.
- An interactive figure counts as both the visual and the interactive.
- `notes/concepts.json` lists every concept on every page and which sections present it. Every prose and figure section belongs to a concept. New content means a new or updated entry.

## Only the author changes

- This file, `tools/`, `verify/_lib.py`, any `CLAUDE.md`, `.claude/`, `.mcp.json` and `.github/`.
- The "under construction" banner at the top of each page. It records which pages the author has reviewed, and no agent's approval counts as the author's review.

## What blocks a merge

**Blocks.** The branch can't merge until these are fixed:

- a `check.py` failure the branch introduced
- a claim that's neither derived on the page nor cited
- a citation that's missing, can't be reached, or doesn't support its sentence
- any error in the math, the numbers, a visual or an interactive
- a technical term used before it's explained, or a missing step in a derivation
- a section with no bridge into the next
- a concept presented fewer than two ways, with no stated reason
- an acceptance criterion in the ticket that isn't met

**Comments only.** These don't block:

- wording preferences and tighter phrasings
- readability scores
- ideas for extra visuals

**Needs the author.** These stop the work and go to the author:

- changes to anything in "Only the author changes"
- decisions to split a page or move content between pages
- a disagreement between developer and QA that a second round didn't settle
- a source nobody can get to
- a ticket that's ambiguous or conflicts with these standards

## Tools

```
python3 tools/check.py                         # check every page (static checks only)
python3 tools/check.py --full                  # also run verify/ scripts and load pages in a headless browser
python3 tools/check.py --base-ref origin/main  # report only what this branch changed
python3 tools/check.py --init-log PAGE         # add empty citation-log entries for citations without one
python3 tools/check.py --text PAGE             # print a page as plain text, figures marked
python3 tools/check.py --suggest-concepts PAGE # draft concept-list entries for unlisted sections
```
