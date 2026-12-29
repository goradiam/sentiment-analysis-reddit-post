# Validation of the MediaWiki keyword counts

Sections 1 to 5 use the sampling months only, 2018-08 and 2024-08. The blind test on 2026-08 was run once, separately: see `docs/BLIND_MONTH_TEST_PLAN.md`. It confirmed that edits and views rank articles similarly within a month (0.66), and did not show that their changes move together (9 of 22).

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

## 5. Pageview check (titles combined)

Monthly pageviews (all-access, all-agents) for 2018-08 and 2024-08 only. Views are recorded under the title a reader requested, so each keyword sums the same set of old and new titles in both months. Titles come from `terms.tsv` and `terms_by_period.tsv`.

Script: `pageview_comparison.py`. Views per title: `pageviews_by_title.json` (CC0).

| Keyword | Views 2018-08 | Views 2024-08 | Edits 2018-08 | Edits 2024-08 | Same direction |
|---|---|---|---|---|---|
| Philips | 119,352 | 58,831 | 4 | 6 | no |
| Eindhoven | 24,140 | 20,817 | 7 | 3 | yes |
| Signify N.V. | 855 | 5,226 | 0 | 0 | - |
| Respironics | 2,402 | 1,344 | 3 | 0 | yes |
| Hillhouse Investment | 3,449 | 4,801 | 0 | 0 | - |
| Gerard Philips | 3,511 | 3,520 | 3 | 0 | no |
| Anton Philips | 1,488 | 2,476 | 0 | 0 | - |
| Frits Philips | 1,681 | 2,131 | 1 | 0 | no |
| Philips (family) | 774 | 1,190 | 0 | 0 | - |
| Feike Sijbesma | 283 | 1,374 | 0 | 0 | - |
| Frans van Houten | 1,726 | 724 | 0 | 0 | - |
| Philishave | 1,162 | 1,309 | 0 | 0 | - |
| Philips Norelco | 2,607 | 3,322 | 0 | 0 | - |
| Magnavox | 6,165 | 6,801 | 0 | 1 | yes |
| CD-i | 11,155 | 12,474 | 23 | 0 | no |
| Compact disc | 45,752 | 45,923 | 20 | 20 | - |
| Cassette tape | 34,152 | 34,379 | 5 | 6 | yes |
| Home appliance | 17,146 | 19,095 | 0 | 2 | yes |
| Health technology | 4,935 | 7,515 | 16 | 0 | no |
| PSV Eindhoven | 97,422 | 89,493 | 34 | 17 | yes |
| ASML Holding | 15,158 | 54,193 | 1 | 4 | yes |
| NXP Semiconductors | 19,264 | 16,085 | 0 | 13 | no |
| Exor (company) | 20,927 | 23,926 | 3 | 2 | no |
| Grundig | 7,512 | 7,808 | 5 | 13 | yes |
| Sleep apnea | 80,005 | 46,383 | 9 | 2 | yes |
| CPAP | 26,836 | 14,655 | 1 | 0 | yes |
| Ventilator | 52,176 | 24,230 | 1 | 2 | no |
| FDA | 48,104 | 40,894 | 1 | 2 | no |
| ProPublica | 16,425 | 14,432 | 25 | 6 | yes |
| Peter Navarro | 34,223 | 21,739 | 2 | 3 | no |
| Lumileds | 3,091 | 1,882 | 0 | 0 | - |

- **Directions:** 11 keywords agree and 10 differ. That is no better than a coin toss, so *changes* in edits do not follow *changes* in readership here.
- **Within one month the two do line up:** across the 31 keywords, articles with more views also have more edits (Spearman correlation 0.60 in 2018-08 and 0.79 in 2024-08). An earlier version said edits do not track readership at all, which was too strong. A later check narrows this: counting only topics with at least one edit, the correlation was 0.04, 0.09 and 0.68 in August 2018, 2024 and 2026, so the link may mostly separate edited from unedited topics (`docs/BLIND_TEST_PLAN_2027_03.md`).
- **Renames explained the Cassette tape and CD-i jumps.** Cassette tape goes from 1,419 to 34,152 views in 2018-08 and is flat (34,379 in 2024-08). CD-i is up 12%, not nearly five times.
- **Ventilator fell by about half** (52,176 to 24,230). It looked like growth of nearly nine times on the first title, and 3% before `Medical_ventilator` was added.
- **ASML Holding still grows** (15,158 to 54,193), so that rise is not a rename effect.
- `Ventilator` and `Mechanical_ventilation` are separate articles that share one keyword.
- This is two months per keyword, and most edit changes are one to three edits. It is a description, not a correlation.

## Reading the results

- The headline counts are stable under the selection rules. Two keywords (Health technology and Respironics, 2018-08) depend on the rules by one event each.
- The basket's median fell by about 28%, but single basket articles range from 0.10 to 5.4 times their 2018 rate. Every keyword ratio (0.19 to 3.45 before adjustment) falls inside that range, so no keyword change stands out from ordinary article-level variation.
- The basket only holds articles with at least 20 edits in both months, so it is busier than most keywords and is not a like-for-like control.
- Low-count keywords are not reliable for ratios.
- These are edit counts, not readership. The pageview comparison is two points per keyword and does not establish a relationship.

## Sources

| What | Source | Saved here as |
|---|---|---|
| Edits | [MediaWiki history files](https://dumps.wikimedia.org/other/mediawiki_history/readme.html) | `results_2018_08_2024_08.json`, `blind_edits_2026_08.json` |
| Page views | [Wikimedia pageviews API](https://doc.wikimedia.org/generated-data-platform/aqs/analytics-api/documentation/access-policy.html) | `pageviews_by_title.json`, `pageview_trends_raw.json`, `redirect_views_raw.json` |
| The page each name led to | [Pageview complete files](https://dumps.wikimedia.org/other/pageview_complete/readme.html), page histories and move log | `redirect_page_ids.json`, `redirect_history.json`, `redirect_logs.json` |
| Reasons for peaks | Linked one by one in `PEAKS.md` | `data/static/wikipedia_peak_notes.csv` |

The files and the API are CC0: [Wikimedia's licence page](https://dumps.wikimedia.org/legal.html), checked on 2026-12-29. Correlations, ratios and pass rules are our own calculations from them. A reason for a peak is a hint, not a measurement.
