# Sentiment lexicons: licence check

Purpose: decide which sentiment word lists the project may use, and under what terms, before any of them enters a shared output. This is a licence check, not an accuracy comparison.

How each entry was read: from search excerpts (summaries of the licence, or quoted licence text), not from the full primary licence file. Entries marked **checked** were read from the primary page in the second check. Others are still from search excerpts and need the primary read before use.

| Resource | Licence (as found) | Commercial use | Redistribution | Source of reading | Status |
|---|---|---|---|---|---|
| VADER lexicon | MIT License | Yes | Yes, with the copyright notice | GitHub LICENSE.txt (quoted), VADER docs | Usable with the notice |
| WordNet 3.0 | Princeton permissive licence (no fee, any purpose, keep the notice) | Yes | Yes, with the notice | Princeton WordNet licence page (primary; the licence text quoted from an earlier excerpt) | Usable with the notice. The page advises attorney review for commercial use |
| SentiWordNet 3.0 | CC BY-SA 4.0 (the repository's licence section, read on the main repository page; the LICENSE and README file URLs return 404) | Yes, with attribution to the authors | Yes, under the same licence (share-alike); user feedback data is also CC BY-SA 4.0 | GitHub repository main page, licence section (primary, checked) | Checked. Share-alike applies to derived lexicons |
| AFINN-165 word list | ODbL 1.0 (open database licence), per the corpus package documentation. The `fnielsen/afinn` code repository is Apache 2.0, which covers the code only. | Yes, with attribution | Yes; derived databases must stay open under a similar licence | corpus package documentation (excerpt); repository LICENSE read (Apache 2.0, code) | Word list: share-alike applies. Read the ODbL text from the AFINN source before adoption |
| NRC Emotion / Sentiment lexicons | Non-commercial research use free; commercial use needs a paid NRC licence | No (free licence) | Do not redistribute; point others to the NRC page | NRC access page (primary, read this check) | **Not usable in a commercial output without the commercial licence** |
| Wikidata structured data | CC0 1.0 (public domain dedication), per Wikidata:Licensing | Yes | Yes | Wikidata:Licensing page (primary, read this check) | Checked. Text in other namespaces is CC BY-SA 4.0, not used here |

## Decisions

- The project's current outputs use no lexicon, so nothing changes in `main` by this document.
- The NRC lexicons are non-commercial. Any use requires a research-only statement or the commercial licence.
- Any lexicon with share-alike (AFINN, SentiWordNet) must be attributed, and derived word lists must carry the same licence.
- Before adoption, read the primary licence file for each word list (SentiWordNet and AFINN word-list files still need it) and mark the row as checked.

## Not covered

- Accuracy of any lexicon on the project's Reddit or Wikipedia text. That needs a separate evaluation.
- The MIND dataset, which has its own terms (non-commercial research only).
