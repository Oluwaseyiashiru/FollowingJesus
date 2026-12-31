# The School of Scriptures layout

A study teaches one passage so that anyone can follow it. Copy the shape of `studies/faith-receives.md` when the repo is there. Everyone can read these pages.

**Do not name, quote or link any teacher here.** The front matter has `group`, with initials only (PO, JP, PC, PP, PS), and the page says nothing more about it. Daily devotionals may quote teachers by name. Studies may not.

## Front matter

`title`, `about` (one line), `group`, `scripture`, `word` (the key words exactly as they stand in the original of the main verse, in the order of the key words), `topics`, `situations`, `sure` (Settled, Likely or Disputed).

## The page, in order

1. `# Title · Reference`
2. `## What it means`. Start with the answer in one line, in `***bold italics***`. Then the need, the KJV verse, and its setting.
3. `## 1. "Words from the verse"` and so on: three to five teaching points that walk through the passage. Make each key word tappable with its Strong's number, as in `[kainos](G2537)`. Give everyday pictures that are plainly pictures.
4. `## So ...?` or `## Then why ...?`: the honest question a thoughtful reader would ask, answered fairly.
5. `## Jesus is the centre of it`: how the passage speaks of Him and what He has finished.
6. `## Someone who ...`: one person from the Bible who shows it. Never an invented story.
7. `## How to live it`: numbered steps, each with an *example* in italics.
8. `## What to take away`: three to five short lines.
9. `## Pray`
10. `## Appendix`: `### A.` a table of the scriptures, each with its original word beside it, and `### B.` the questions people ask.
11. `## The main verse`: the five layers from `language-framework.md`, numbered `### 1.` to `### 5.`, with "How sure is this?" after layer 4.

## Checks

- Fill in the Greek and Hebrew with `tools/original.py`, so that nobody types it by hand.
- `python3 tools/build.py` runs the checks in `tools/teach.py`. It stops if a word is paired with the wrong English, a Strong's number does not exist, a word is not in the verse beside it, or the page points to an Appendix part that is missing.
- Read the page once as a person who has never been to church. Take out anything that person could not follow.
