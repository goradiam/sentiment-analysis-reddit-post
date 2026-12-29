# Sample: clickstream drift for Philips-related pages

Tracks how traffic to Philips-related Wikipedia pages changes between months, using the monthly clickstream dumps.

Files:
- `terms.tsv`: each keyword, the Wikipedia titles it maps to, and its group. Titles change over time (for example `ASML` vs `ASML_Holding`, `Philips_Lighting` vs `Signify_N.V.`), so check this mapping before reading a zero as a real drop.
- `build.py`: counts inbound and outbound clicks per keyword and month, then writes the outputs below.
- `philips_keywords.tsv`: counts for the sampling months, 2018-08 and 2024-08, with a final `TOTAL_ALL_CLICKS` row. The held-out month is not included.
- `terms_by_period.tsv` and `title_events.tsv`: the titles each renamed article had in each sampling month, with the logged move as evidence. These override `terms.tsv`. Cassette tape (`Compact_Cassette`), Ventilator (`Medical_ventilator`) and Hillhouse Investment (`Hillhouse_Capital_Group`) were added after their 2018-08 clicks were found missing or too low. Signify N.V. is still 0 in 2018-08 because none of its known titles had clicks that month.
- `drift_summary.md` and `drift_metrics.json`: inbound clicks per million total clicks, plus total variation (TVD) and Jensen-Shannon divergence (JSD) between months.

Run from the repository root after downloading the dumps (about 350-500 MB each, not committed):

```text
mkdir -p data/clickstream
# download clickstream-enwiki-2018-08.tsv.gz and clickstream-enwiki-2024-08.tsv.gz
# from https://dumps.wikimedia.org/other/clickstream/
python samples/clickstream_drift/build.py --dumps-dir data/clickstream
```

Interpretation limits: clickstream shows where readers go, not what people think of the company, so these numbers are attention data, not sentiment. Only links with enough traffic are included.

## Proposal: labelling clickstream data

Status: decided against for clickstream; see "Decision" below. Clickstream has no labels. This section records options for turning it into labelled examples.

### Why the current data can't be labelled

Each dump row is `(prev, curr, type, n)`: a referrer, a page, a link type and a count. The file has no user IDs, no timestamps within the month, no impressions, and no record of what a reader was shown and did not click. Without exposures, a "not clicked" label can't be defined. The only label available is an aggregate: how often a page was reached from another page.

### Option A: use an event dataset with exposures (recommended)

Use an event log that records impressions and outcomes, such as MIND (news) or Taobao UserBehavior (shopping). The click-label parser in `src/data/click_labels.py` already expands impressions into one labelled row per shown item.

- Pros: real negatives, per-item labels, and existing tooling.
- Cons: a different domain from Wikipedia traffic, and licence limits on redistribution (see the dataset pages before publishing outputs).

### Option B: proxy label from referral type

Label each (referrer, page) pair as positive when the referrer is a search engine or another Wikipedia page, and negative otherwise. Aggregate the counts to a per-page positive rate per month.

- Pros: uses the dumps already in hand, and keeps the Philips keyword set.
- Cons: a referral is not intent. The label measures how readers arrive, not what they want, and the dumps have no negatives for pages that get no traffic. Any model trained on it would learn referral patterns, not interest.

### Option C: aggregate trend only (current behaviour)

Keep the sample as a traffic-share and drift report, and do not train on it.

- Pros: honest about what the data shows, and no label is invented.
- Cons: no labelled examples for a classifier.

### Decision needed

Recommend Option A for any model work, and Option C for this sample. Option B needs a stated definition of positive before it is built, and a caveat in every output that uses it.

### Labelling source: MIND, in parallel with the Wikipedia work

Decision: the labelled data for model work comes from MIND (news clicks, with impressions and a clicked label per shown item). The MediaWiki and clickstream counts stay as attention measures and are not labelled. The two tracks run in parallel and are not joined into one dataset.

- **MIND track (labelling):** use the MIND impression log to build click labels. Each shown item becomes one row with a 0 or 1 label. Results are aggregate only (rates by category and position), under the MIND licence above.
- **Wikipedia track (counts):** the keyword counts in the sections above. No labels are created from Wikipedia data here. Any Wikipedia-derived text would fall under CC BY-SA and needs its own licence check first.
- **Held-out rule:** the blind month (now 2027-03, see `docs/BLIND_TEST_PLAN_2027_03.md`) is not used to build labels, choose thresholds or report results on either track.
- **Code:** `src/data/click_labels.py`, with tests. No MIND file is committed.
- **Before any MIND run:** confirm the use is non-commercial research, and that only aggregate outputs will be published.

### Decision

> Note: the click-label module for Option A is `src/data/click_labels.py`. Its invented sample is in `samples/click_labels/`.

- **This sample: Option C.** Clickstream stays a traffic-share and drift report, with no labels and no training.
- **Model work: Option A, MIND, only within its licence.** The Microsoft Research License Terms (MSR License_Data.pdf, in the MIND repository) allow:
  - use and modification for "non-commercial, non-revenue generating, research purposes" (section 1a), and analysis and testing (1b);
  - publishing papers or presentations on results, "provided that no material portion of the Dataset is included" (1c).

  They forbid distributing the dataset (section 2a), and they cover derived copies. So:
  - Do not commit MIND files or labelled MIND rows to git.
  - Publish only aggregate results, with no material portion of the data.
  - Do not use MIND for any revenue-generating purpose. This project is for Philips, so confirm the use is non-commercial before any MIND work.
  - The licence is "as is", with damages capped at US$5. Section 7 requires individual arbitration for US users.
- **Option B: not adopted.** It needs a written definition of positive first.

### Checks before any labelled output is used

- Confirm the licence for the source dataset, and whether labelled outputs can be shared.
- Report how many rows were dropped and why (missing exposures, unknown news IDs, malformed tokens).
- Keep the labelled set separate from the drift report, so an aggregate trend is never read as a label.

## MediaWiki history: keyword edit counts (August 2018 and August 2024)

Status: the counting module is in `src/data/mediawiki_history.py` and is tested (`tests/test_mediawiki_history.py`). Its CLI produces the headline numbers below. Results are for the two sampling months only; the held-out month is not used.

Steps:
1. Download one monthly enwiki file from the MediaWiki history dump (`2026-11.enwiki.YYYY-MM.tsv.bz2`). Each monthly file is about 0.5 GB compressed (the 2018-08 and 2024-08 files are 479 MB and 565 MB). The file has no header row; columns are positional.
2. Stream the file. For each row, keep it when the entity is `revision` or `page` and the historical or current page title equals a keyword title (spaces or underscores).
3. Count events per title, entity and event type.
4. Count all `revision|create` events in the month to get the denominator. August 2018: 4,601,984. August 2024: 5,465,097.
5. Normalise to revisions per million.

Cross-validation for Philips: the Wikipedia API gives the revision IDs for the current `Philips` article.
- August 2018: the API has 4 revisions; all 4 are in the dump. The dump has 1 extra.
- August 2024: the API has 6 revisions; all 6 are in the dump. The dump has 2 extra.
- The extra revisions are on different page IDs that carried the title "Philips" at the time. Matching by title alone over-counts.

Applied: the counts now use the selected article pages for each title and month, not title matches alone (see the current results below).

Caveats: the counts are edits, not readership. They can't be compared across months without normalising. Only the two sampling months are used. The first blind month (2026-08, used once in `docs/BLIND_MONTH_TEST_PLAN.md`) and the retired one (2026-03) were not used for any output, label, threshold or title choice in this file.

### Checklist: events that break keyword-to-article links

Check each of these for every keyword and month before reporting counts. Items marked "seen" are confirmed in our data; the rest come from the dump documentation and still need a test.

- [ ] **Rename (move)**, seen: `Respironics` to `Philips_Respironics`, 2025-05-08. Match on page ID, not only title.
- [x] **Move into a keyword title**, checked in August 2018 and August 2024. 2018: `Health_technology_in_the_United_States` moved to `Health_technology` (page 3255966), the page the Health technology count uses. 2024: none into or out of a keyword title. Counts are keyed by page ID, so revisions made under the old title are still counted. No code change; the match on the moved page is the same page ID.
- [ ] **Delete and restore**, seen: `Health_technology` deleted and restored 2020-06-15. Keep the page ID and report the gap.
- [ ] **Delete and recreate**, seen in the logs for several keywords. A new page ID takes over the title; report it as a new article.
- [ ] **Redirect left behind**: clicks on the old title land on the target. Limit: the dump flags redirects only at their current state (`page_is_redirect`), not per revision, so redirect revision creates cannot be separated from article creates from the dump alone. Redirect-creates are an upper bound on article creates until the revision text is parsed for redirect markup. The counts keep redirects as they are. Treat the redirect share as a robustness check, not a correction.
- [ ] **Split or merge**: the event type is `merge`. Not yet seen for our keywords; check each month.
- [ ] **Title form**: case, punctuation, diacritics or suffix (for example `Compact_disc` and `Compact_Disc`). Record which form matched.
- [ ] **Namespace change**: article moved out of the main namespace (to draft or user space). Check the namespace field before counting.
- [ ] **Same title, different page**, seen: the extra Philips revisions in the cross-check. Match on the current page ID for the month.

Pipeline rule: a keyword count is reported with its selected pages, and the list of move, delete, restore and merge events for the month is reported alongside it.

### Current results: article namespace, selected article pages

These are the headline numbers, from the module's CLI (`python -m src.data.mediawiki_history`). Keyword counts and the denominator are both article namespace (namespace 0). The denominator is 3,162,796 revision creates in August 2018 and 3,668,054 in August 2024. Rates are per million article revision creates in the month.

The selection rule, applied per title and per month:
- The active page for each title is the non-redirect page with the most revision creates that month. Ties go to the most recently created page.
- Other pages with the same title count when they were created in the same month, or have no creation date (a recreated article).
- Pages flagged as deleted in the dump are skipped.
- A keyword row with several titles sums the counts of its titles (for example Ventilator: `Ventilator` and `Mechanical_ventilation`).

| Keyword | Aug 2018 count | per M | Aug 2024 count | per M |
|---|---:|---:|---:|---:|
| PSV Eindhoven | 34 | 10.7 | 17 | 4.6 |
| ProPublica | 25 | 7.9 | 6 | 1.6 |
| CD-i | 23 | 7.3 | 0 | 0.0 |
| Compact disc | 20 | 6.3 | 20 | 5.5 |
| Health technology | 16 | 5.1 | 0 | 0.0 |
| Sleep apnea | 9 | 2.8 | 2 | 0.5 |
| Eindhoven | 7 | 2.2 | 3 | 0.8 |
| Cassette tape | 5 | 1.6 | 6 | 1.6 |
| Grundig | 5 | 1.6 | 13 | 3.5 |
| Philips | 4 | 1.3 | 6 | 1.6 |
| Gerard Philips | 3 | 0.9 | 0 | 0.0 |
| Exor (company) | 3 | 0.9 | 2 | 0.5 |
| Peter Navarro | 2 | 0.6 | 3 | 0.8 |
| Respironics | 3 | 0.9 | 0 | 0.0 |
| FDA | 1 | 0.3 | 2 | 0.5 |
| Ventilator | 1 | 0.3 | 2 | 0.5 |
| ASML Holding | 1 | 0.3 | 4 | 1.1 |
| Frits Philips | 1 | 0.3 | 0 | 0.0 |
| CPAP | 1 | 0.3 | 0 | 0.0 |
| NXP Semiconductors | 0 | 0.0 | 13 | 3.5 |
| Magnavox | 0 | 0.0 | 1 | 0.3 |
| Home appliance | 0 | 0.0 | 2 | 0.5 |

What changed from the earlier tables:
- **Philips** agrees with the Wikipedia API in both months (4 and 6 revisions).
- **NXP Semiconductors** is 0 in 2018 and 13 in 2024. The 5 title matches in 2018 were on talk, template and archive pages, not article edits, so they are not counted.
- **Health technology** is 16 in 2018. The page created and deleted on 2018-08-25 (`Health_technology`, page 58267156) is on the exemption list, so it is counted. Without the exemption the count is 15.
- **Respironics** is 3 in 2018. Its `Philips_Respironics` page (page 58070624, created 2018-08-04 and deleted later) is on the exemption list, so it is counted. Without the exemption the count is 2.
- **Cassette tape** is 5 in 2018 and 6 in 2024. Its April 2020 recreated pages are the case that the rule was built for; that month is a test only and is not reported here.
- Discussion activity (all namespaces) is kept in the module output as `discussion_*` fields, for the talk-page and controversy analysis.

## Sources

| What | Source | Licence |
|---|---|---|
| Clicks between articles, 2018-08 and 2024-08 | [Clickstream files](https://dumps.wikimedia.org/other/clickstream/readme.html) | CC0 |
| Edits and page IDs | [MediaWiki history files](https://dumps.wikimedia.org/other/mediawiki_history/readme.html), snapshot 2026-11 | CC0 |
| Moves and deletions | Wikipedia's logging file, [enwiki downloads](https://dumps.wikimedia.org/enwiki/latest/); evidence per title in `title_events.tsv` | Facts only; no article text is copied |
| Cross-check of the Philips revisions | Wikipedia's API | Facts only |
| MIND, not used | [Dataset page](https://msnews.github.io/) | Non-commercial research only |

Licence of the Wikimedia analytics files: [Wikimedia's licence page](https://dumps.wikimedia.org/legal.html), checked on 2026-12-29. The keyword list and the groups were chosen by hand.
