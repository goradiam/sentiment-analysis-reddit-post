# Sentiment lexicons: licence check

Purpose: decide which sentiment word lists the project may use, and under what terms, before any of them enters a shared output. This is a licence check, not an accuracy comparison.

How each entry was read: from search excerpts (summaries of the licence, or quoted licence text), not from the full primary licence file. Entries marked **checked** were read from the primary page in the second check. Others are still from search excerpts and need the primary read before use.

| Resource | Licence (as found) | Commercial use | Redistribution | Source of reading | Status |
|---|---|---|---|---|---|
| VADER lexicon | MIT License | Yes | Yes, with the copyright notice | GitHub LICENSE.txt (quoted), VADER docs | Usable with the notice |
| WordNet 3.0 | Princeton permissive licence (no fee, any purpose, keep the notice) | Yes | Yes, with the notice | Princeton WordNet licence page (primary; the licence text quoted from an earlier excerpt) | Usable with the notice. The page advises attorney review for commercial use |
| SentiWordNet 3.0 | CC BY-SA 4.0 (the repository's licence section, read on the main repository page; the LICENSE and README file URLs return 404) | Yes, with attribution to the authors | Yes, under the same licence (share-alike); user feedback data is also CC BY-SA 4.0 | GitHub repository main page, licence section (primary, checked) | Checked. Share-alike applies to derived lexicons |
| AFINN-165 word list | Likely Apache 2.0 (the repository licence covers the data folder; the DTU portal also lists Apache 2.0). ODbL 1.0 is a third-party reading (R `corpus` package) and is the cautious assumption until the authors confirm. | Yes, with attribution (Apache) | Yes, with the licence and notices kept (Apache); ODbL would also require share-alike | Repository LICENSE (Apache 2.0, read); DTU portal; corpus package (third party) | Likely Apache 2.0, unconfirmed by the authors. Confirm in writing before publishing a derivative |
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

What this means for the project: if we publish a derivative of AFINN (an edited or extended word list), we must share it under ODbL and offer the alteration file. Using AFINN only to score text, with no published copy of the list, does not trigger s.4.4 for the list itself. Whether a word list counts as a database under ODbL depends on the jurisdiction. Get a legal read before publishing a derivative list.

## AFINN word list: file read

Read from the repository's `afinn/data` folder (the `master` branch):

- **Files in the folder:** AFINN-111, AFINN-96, AFINN-da-32, AFINN-emoticon-8, AFINN-en-165 (the English list used here), AFINN-fi-165, AFINN-fr-165, AFINN-pl-165, AFINN-sv-165, AFINN-tr-165, and a `CITATION` file.
- **Format of AFINN-en-165:** one entry per line, a word or phrase, a tab, then an integer score from -5 to 5. Entries are lowercase, with some multi-word phrases.
- **Licence file in the folder:** none. A separate `AFINN-LICENSE.txt` returned 404. The repository-level licence is Apache 2.0 (code). The ODbL 1.0 claim for the word list still rests on the corpus package documentation, and the `CITATION` file was not read.
- **Content note:** the list contains slurs and strong profanity scored -4 and -5. Filter them, or keep them out of any published output, before use in a shared sample.

**CITATION file, read:** it asks scientists who use the word lists to cite Nielsen (2011), "A new ANEW: evaluation of a word list for sentiment analysis in microblogs", ESWC2011 Workshop, CEUR Vol. 718. It contains no licence statement, and no licence is named there.

## AFINN word list: licence search

Searched for a licence statement from the authors (Finn Årup Nielsen, DTU).

- **Author's DTU publication page** (pubs/6010): lists the zip download and BibTeX, with no licence or usage terms.
- **Distribution zip** (`imm6010.zip`): could not be read by the fetch tool, so any README or licence inside it is unchecked.
- **Author's blog (2011):** says the list was distributed for use, with no licence named.
- **GitHub repository:** licensed Apache 2.0 (code). Its CITATION file asks for a citation, with no licence.

Secondary statements disagree:
- The R `corpus` package documentation says **ODbL 1.0**.
- The `stdlib` documentation says the data is under **ODC-By 1.0** (Open Data Commons Attribution), with the contents under **CC BY 4.0**, and the software under Apache 2.0.
- The DTU open-data portal (sprogteknologi.dk) lists the AFINN dataset as **Apache 2.0**.

So the authors have not published a licence statement for the word list that we could find.

**Likely licence: Apache 2.0.** The repository licence (Apache 2.0) covers every file in it, including `afinn/data`, and the folder has no licence file of its own. The DTU portal also lists Apache 2.0. The ODbL claim comes only from a third-party package. Under Apache 2.0 the word list may be used, modified and redistributed, including derived lists, with no share-alike. We must keep the licence and copyright notices and mark changes. Apache 2.0 is normally a software licence, so the authors should confirm that it applies to the word-list data.

Working position: Apache 2.0 is the likely authors' licence, and ODbL is the cautious reading until the authors confirm it in writing or the zip's contents are read. The three secondary sources give different licences. Before any use in a shared output, get a written statement from the authors or read the zip's contents. Until then, the working assumption stays ODbL (the most restrictive of the sources), and we should not publish a derivative word list.

Open: a licence statement from the authors for the word list itself. Until one is found, the most restrictive reading (ODbL) is the cautious assumption, and a legal read is needed before publishing a derivative.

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
- Before adoption, read the primary licence file for each word list (SentiWordNet and AFINN word-list files still need it) and mark the row as checked.

## Not covered

- Accuracy of any lexicon on the project's Reddit or Wikipedia text. That needs a separate evaluation.
- The MIND dataset, which has its own terms (non-commercial research only).
