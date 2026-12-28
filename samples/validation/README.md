# Validation of the MediaWiki keyword counts

Sampling months only: 2018-08 and 2024-08. The held-out month is not read.

Script: `mediawiki_validation.py` (fixed seed 42). Results: `results_2018_08_2024_08.json`. Live API check: `audit_api_check.json`.

## Headline counts (default rules, article namespace)

Denominators (article-namespace revision creates): 2018-08 = 3,162,796; 2024-08 = 3,668,054.

| Keyword | 2018-08 | 2024-08 |
|---|---|---|
| ASML Holding | 1 | 4 |
| CD-i | 23 | 0 |
| CPAP | 1 | 0 |
| Cassette tape | 5 | 6 |
| Compact disc | 20 | 20 |
| Eindhoven | 7 | 3 |
| Exor (company) | 3 | 2 |
| FDA | 1 | 2 |
| Frits Philips | 1 | 0 |
| Gerard Philips | 3 | 0 |
| Grundig | 5 | 13 |
| Health technology | 16 | 0 |
| Home appliance | 0 | 2 |
| Magnavox | 0 | 1 |
| NXP Semiconductors | 0 | 13 |
| PSV Eindhoven | 34 | 17 |
| Peter Navarro | 2 | 3 |
| Philips | 4 | 6 |
| ProPublica | 25 | 6 |
| Respironics | 3 | 0 |
| Sleep apnea | 9 | 2 |
| Ventilator | 1 | 2 |

## 1. Sensitivity to selection rules

Only two counts change under any rule, both in 2018-08, both by one event:
- Health technology: 16 with the default; 15 with the exemption list off, the recreated-page rule off, or both.
- Respironics: 3 with the default; 2 with the exemption list off (the page is a deleted page in the dump).

No 2024-08 count changes under any rule. Turning off the deleted-page skip changes nothing in either month once the exemption list is on, so the exemption list is what keeps the deleted pages in.

## 2. Control basket

30 unrelated article titles (none in `terms.tsv`, none containing "Philips"), drawn with seed 42 from titles with at least 20 creates in both months. The basket's creates per million fell by about 28% between the months (median ratio 0.72).

The keyword ratios (2024 over 2018, per million, divided by the basket's ratio) range from 0.27 (Sleep apnea) to 4.8 (ASML Holding). Keywords with fewer than about 10 events in either month swing the most, so their ratios are noisy. The basket shows that a common change across all articles is present, so a keyword's change should be read against the basket, not on its own.

## 3. Live API audit (20 rows, 10 per month)

Each row is one selected page, checked with a single `prop=info|revisions` call (first revision only, 1.5 s apart).
- 19 of 20 pages exist, with a first revision dated before 2018. None looks like a page created during the counted month.
- 1 page is missing: Respironics (page 58070624), which matches the dump's deleted flag.

This checks existence and first revision, not every revision in the month. The 10 rows per month are stratified across the count range, so they are not a random sample.

## 4. Event check

Keyword changes of 2 or more between the months, matched to logged moves in the window:
- CD-i (23 to 0): a move on 2019-10-24 (Philips_CD-i to CD-i) is in the window. Explains a title change, not a count change.
- Health technology (16 to 0): moves on 2018-08-25 and 2020-06-15 are in the window. Explains part of the change.
- ASML Holding, Eindhoven, Gerard Philips, Grundig, Home appliance, NXP Semiconductors, PSV Eindhoven, Philips, ProPublica, Respironics, Sleep apnea: no logged move in the window. These are edit-activity changes, not title changes.

## 5. Pageview check

Monthly pageviews (all-access, all-agents) for each keyword's first title in `terms.tsv`, for 2018-08 and 2024-08 only. Results: `pageviews.json` is kept in the scratchpad (not committed). Only two months are compared, so this is a descriptive comparison, not a correlation.

- 28 keywords have views in both months. Three returned no pageview data for that title in 2018-08 (Hillhouse Investment, Philips Norelco, Signify N.V.).
- Among the keywords whose count changed between the months, the direction of the count change matches the direction of the pageview change in 12 cases and differs in 9.
- Directions differ for CD-i, Exor (company), FDA, Frits Philips, Gerard Philips, Health technology, NXP Semiconductors, Peter Navarro and Philips. Most of these rest on changes of one to three edits.
- **Title limit:** views were fetched for the first title in `terms.tsv` only, not for the title in use that month. CD-i was at `Philips_CD-i` in 2018-08, so its 2018 views (2,088) are not the article's full views. Ventilator, ASML Holding, Respironics and Philips also have a second title that was not added. Read the view changes for these keywords as unreliable until the titles are combined.
- Edit counts and pageviews measure different things. The comparison shows where they diverge, not which one is right.

## Reading the results

- The headline counts are stable under the selection rules. Two keywords (Health technology and Respironics, 2018-08) depend on the rules by one event each.
- The basket's median fell by about 28%, but single basket articles range from 0.10 to 5.4 times their 2018 rate. Every keyword ratio (0.19 to 3.45 before adjustment) falls inside that range, so no keyword change stands out from ordinary article-level variation.
- The basket only holds articles with at least 20 edits in both months, so it is busier than most keywords and is not a like-for-like control.
- Low-count keywords are not reliable for ratios.
- These are edit counts, not readership. The pageview comparison is two points per keyword and does not establish a relationship.
