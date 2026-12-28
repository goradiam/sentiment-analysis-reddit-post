# Sentiment lexicons: licence check

Purpose: decide which sentiment word lists the project may use, and under what terms, before any of them enters a shared output. This is a licence check, not an accuracy comparison.

How each entry was read: see the "Source of reading" column. Not legal advice. Project-wide rules are in `docs/LICENCE_RISK_REGISTER.md`.

| Resource | Licence (as found) | Commercial use | Redistribution | Source of reading | Status |
|---|---|---|---|---|---|
| VADER lexicon | MIT License | Yes | Yes, with the copyright notice | GitHub LICENSE.txt (quoted), VADER docs | Usable with the notice |
| WordNet 3.0 | Princeton permissive licence (no fee, any purpose, keep the notice) | Yes | Yes, with the notice | Princeton WordNet licence page (primary; the licence text quoted from an earlier excerpt) | Usable with the notice. The page advises attorney review for commercial use |
| SentiWordNet 3.0 | CC BY-SA 4.0 (the repository's licence section, read on the main repository page; the LICENSE and README file URLs return 404) | Yes, with attribution to the authors | Yes, under the same licence (share-alike); user feedback data is also CC BY-SA 4.0 | GitHub repository main page, licence section (primary, checked) | Checked. Share-alike applies to derived lexicons |
| AFINN word lists | **ODbL 1.0** "or a similar copyleft license", stated by the author in the README of the original download. The later GitHub repository, which holds AFINN-165, is Apache 2.0 and does not say whether that covers the lists | Yes, with attribution | Yes; a published derivative list must stay open under ODbL | `AFINN-README.txt` inside `imm6010.zip` (primary, read); repository LICENSE (read) | Treat every version as ODbL. Do not rely on Apache 2.0 unless the author confirms it |
| NRC Emotion / Sentiment lexicons | Non-commercial research use free; commercial use needs a paid NRC licence | No (free licence) | Do not redistribute; point others to the NRC page | NRC access page (primary, read this check) | **Not usable in a commercial output without the commercial licence** |
| Wikidata structured data | CC0 1.0 (public domain dedication), per Wikidata:Licensing | Yes | Yes | Wikidata:Licensing page (primary, read this check) | Checked. Text in other namespaces is CC BY-SA 4.0, not used here |

## AFINN word list: ODbL 1.0 key terms

Read from the primary ODbL 1.0 page (opendatacommons.org). Not legal advice.

- **Rights granted (s.3):** extraction and re-use of the whole or a substantial part, creation of derivative databases, creation of collective databases, distribution.
- **Notices (s.4.2):** if the database or a derivative is publicly conveyed, include a copy of the licence (or its URI) with it, in the database and in its documentation.
- **Share alike (s.4.4):** a derivative database that is publicly used must be under ODbL, a later similar version, or a compatible licence. Extracting a substantial part into a new database makes it a derivative.
- **Produced works (s.4.5):** using the database to create a produced work does not by itself create a derivative database.
- **Access (s.4.6):** if a derivative database or a produced work from it is publicly used, offer recipients a machine-readable copy of the derivative database, or of a file with the alterations or the method to make them, free of charge over the internet.
- **No added restrictions (s.4.7):** no technical measures or terms that restrict the ODbL rights.

What this means for the project: if we publish a derivative of AFINN (an edited or extended word list), we must share it under ODbL and offer the alteration file. Using AFINN only to score text, with no published copy of the list, does not trigger s.4.4 for the list itself. If scores made with AFINN are published, s.4.3 asks for a notice saying the database was used and that it is under ODbL. Whether a word list counts as a database under ODbL depends on the jurisdiction. Get a legal read before publishing a derivative list.

## AFINN word list: file read

Read from the repository's `afinn/data` folder (the `master` branch):

- **Files in the folder:** AFINN-111, AFINN-96, AFINN-da-32, AFINN-emoticon-8, AFINN-en-165 (the latest English list), AFINN-fi-165, AFINN-fr-165, AFINN-pl-165, AFINN-sv-165, AFINN-tr-165, and a `CITATION` file.
- **Format of AFINN-en-165:** one entry per line, a word or phrase, a tab, then an integer score from -5 to 5. Entries are lowercase, with some multi-word phrases.
- **Licence file in the folder:** none. A separate `AFINN-LICENSE.txt` returned 404. The repository-level licence is Apache 2.0.
- **Content note:** the list contains slurs and strong profanity scored -4 and -5. Filter them, or keep them out of any published output, before use in a shared sample.

**CITATION file, read:** it asks scientists who use the word lists to cite Nielsen (2011), "A new ANEW: evaluation of a word list for sentiment analysis in microblogs", ESWC2011 Workshop, CEUR Vol. 718. It contains no licence statement, and no licence is named there.

## AFINN word list: licence finding

**Correction:** an earlier version of this document called Apache 2.0 the likely licence and said the ODbL claim came only from a third party. That was wrong. The author states ODbL in the original download.

- **Author's download** (`imm6010.zip`, linked from the DTU publication page): `AFINN-README.txt` says the word database "is copyright protected and distributed under 'Open Database License (ODbL) v1.0' [...] or a similar copyleft license". It covers AFINN-96 and AFINN-111.
- **GitHub repository** (`fnielsen/afinn`): Apache 2.0 at repository level, with no separate statement for `afinn/data`. AFINN-165 is published only here among the sources read. The author may have relicensed the lists, but nothing read says so.
- **Third parties:** the R `corpus` package says ODbL 1.0, which matches the author. `stdlib` says ODC-By 1.0 with CC BY 4.0 contents, and the Danish language-technology portal (sprogteknologi.dk) says Apache 2.0.

Rule: treat all AFINN versions as ODbL. This is also safe if Apache 2.0 turns out to apply, because meeting ODbL is the stricter course.

## SentiWordNet word-list file: read

Read from `data/SentiWordNet_3.0.0.txt` on the `master` branch (13 MB; read through its raw file URL):

- **Licence in the file header:** "SentiWordNet is distributed under the Attribution-ShareAlike 4.0 Unported (CC BY-SA 4.0) license", with the CC BY-SA 4.0 URL. The file itself names the licence, so this is the primary statement for the data file.
- **Format:** tab-separated, one synset per line, after `#` comment lines. Columns: POS (a, n, v, r), synset ID, PosScore, NegScore, SynsetTerms (words with sense numbers, e.g. `word#1`), and Gloss (a dictionary definition, often with example sentences).
- **Note on glosses:** the glosses and synset terms come from WordNet. Using them, we keep WordNet's attribution with SentiWordNet's.
- **Scores:** PosScore and NegScore are per synset, each from 0 to 1. ObjScore = 1 − (PosScore + NegScore).

Consequence: any derived sentiment list from this file must carry CC BY-SA 4.0 and attribute SentiWordNet (Esuli, Sebastiani) and WordNet.

## Decisions

- The project's current outputs use no lexicon, so nothing changes in `main` by this document.
- The NRC lexicons are non-commercial. Any use requires a research-only statement or the commercial licence.
- Any lexicon with share-alike (AFINN, SentiWordNet) must be attributed, and derived word lists must carry the same licence.
- First choice if a lexicon is needed: VADER (MIT), which has no share-alike or non-commercial limit.

## Not covered

- Accuracy of any lexicon on the project's Reddit or Wikipedia text. That needs a separate evaluation.
- The MIND dataset, which has its own terms (non-commercial research only).
