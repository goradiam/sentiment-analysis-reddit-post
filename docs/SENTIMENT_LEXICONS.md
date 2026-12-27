# Sentiment lexicons: licence check

Purpose: decide which sentiment word lists the project may use, and under what terms, before any of them enters a shared output. This is a licence check, not an accuracy comparison.

How each entry was read: from search excerpts (summaries of the licence, or quoted licence text), not from the full primary licence file. Entries marked **verify** need the primary licence read before use.

| Resource | Licence (as found) | Commercial use | Redistribution | Source of reading | Status |
|---|---|---|---|---|---|
| VADER lexicon | MIT License | Yes | Yes, with the copyright notice | GitHub LICENSE.txt (quoted), VADER docs | Usable with the notice |
| WordNet 3.0 | Princeton permissive licence (no fee, any purpose, keep the notice) | Yes | Yes, with the notice | Princeton WordNet licence page (quoted) | Usable with the notice |
| SentiWordNet 3.0 | CC BY-SA 4.0 | Yes, with attribution | Yes, under the same licence (share-alike) | GitHub repository licence section | Usable; share-alike applies to derived lexicons |
| AFINN-165 | ODbL 1.0 (open database licence) | Yes, with attribution | Yes; derived databases must stay open under a similar licence | corpus package documentation (excerpt) | Share-alike applies; verify before use |
| NRC Emotion / Sentiment lexicons | Non-commercial research use free; commercial use needs a paid licence | No (free licence) | Do not redistribute; point others to the NRC page | NRC access page (quoted terms) | **Not usable in a commercial output without the commercial licence** |
| Wikidata | CC0 (public domain dedication) | Yes | Yes | Not read in this check | **Verify** |

## Decisions

- The project's current outputs use no lexicon, so nothing changes in `main` by this document.
- The NRC lexicons are non-commercial. Any use requires a research-only statement or the commercial licence.
- Any lexicon with share-alike (AFINN, SentiWordNet) must be attributed, and derived word lists must carry the same licence.
- Before adoption, read each primary licence file and mark its row as checked.

## Not covered

- Accuracy of any lexicon on the project's Reddit or Wikipedia text. That needs a separate evaluation.
- The MIND dataset, which has its own terms (non-commercial research only).
