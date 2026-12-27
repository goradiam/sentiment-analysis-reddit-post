# Sample: clickstream drift for Philips-related pages

Tracks how traffic to Philips-related Wikipedia pages changes between months, using the monthly clickstream dumps.

Files:
- `terms.tsv`: each keyword, the Wikipedia titles it maps to, and its group. Titles change over time (for example `ASML` vs `ASML_Holding`, `Philips_Lighting` vs `Signify_N.V.`), so check this mapping before reading a zero as a real drop.
- `build.py`: counts inbound and outbound clicks per keyword and month, then writes the outputs below.
- `philips_keywords.tsv`: counts for 2018-08, 2024-08 and 2026-03, sorted by 2026-03 inbound clicks, with a final `TOTAL_ALL_CLICKS` row.
- `drift_summary.md` and `drift_metrics.json`: inbound clicks per million total clicks, plus total variation (TVD) and Jensen-Shannon divergence (JSD) between months.

Run from the repository root after downloading the dumps (about 350-500 MB each, not committed):

```text
mkdir -p data/clickstream
# download clickstream-enwiki-2018-08.tsv.gz, clickstream-enwiki-2024-08.tsv.gz and
# clickstream-enwiki-2026-03.tsv.gz from https://dumps.wikimedia.org/other/clickstream/
python samples/clickstream_drift/build.py --dumps-dir data/clickstream
```

Interpretation limits: clickstream shows where readers go, not what people think of the company, so these numbers are attention data, not sentiment. Only links with enough traffic are included.

## Proposal: labelling clickstream data

Status: not implemented. Clickstream has no labels today. This section records options for turning it into labelled examples.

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

### Decision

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

Results (revision-create events per million revisions, 2018 then 2024): PSV Eindhoven 7.6 then 3.5; CD-i 5.4 then 0; ProPublica 5.9 then 1.1; Compact disc 4.3 then 3.7; Health technology 3.9 then 0; Grundig 1.3 then 2.4; NXP Semiconductors 1.1 then 2.4; Philips 1.1 then 1.5; ASML Holding 0.2 then 0.7; Respironics 0.4 then 0.

Cross-validation for Philips: the Wikipedia API gives the revision IDs for the current `Philips` article.
- August 2018: the API has 4 revisions; all 4 are in the dump. The dump has 1 extra.
- August 2024: the API has 6 revisions; all 6 are in the dump. The dump has 2 extra.
- The extra revisions are on different page IDs that carried the title "Philips" at the time. Matching by title alone over-counts.

Fix to apply before any count is reported: match on the page ID of the current article as well as the title, and report page-ID matches separately from title matches.

Caveats: the counts are edits, not readership. They can't be compared across months without normalising. Only the two sampling months are used; the 2026-03 file is held out.

### Checklist: events that break keyword-to-article links

Check each of these for every keyword and month before reporting counts. Items marked "seen" are confirmed in our data; the rest come from the dump documentation and still need a test.

- [ ] **Rename (move)**, seen: `Respironics` to `Philips_Respironics`, 2025-05-08. Match on page ID, not only title.
- [ ] **Delete and restore**, seen: `Health_technology` deleted and restored 2020-06-15. Keep the page ID and report the gap.
- [ ] **Delete and recreate**, seen in the logs for several keywords. A new page ID takes over the title; report it as a new article.
- [ ] **Redirect left behind**: clicks on the old title land on the target. Check the redirect flag, and count clicks under the target.
- [ ] **Disambiguation page**, seen: `ASML` to `ASML_(disambiguation)`, 2026-03-28. Check whether the title now points to a disambiguation page.
- [ ] **Split or merge**: the event type is `merge`. Not yet seen for our keywords; check each month.
- [ ] **Title form**: case, punctuation, diacritics or suffix (for example `Compact_disc` and `Compact_Disc`). Record which form matched.
- [ ] **Namespace change**: article moved out of the main namespace (to draft or user space). Check the namespace field before counting.
- [ ] **Same title, different page**, seen: the extra Philips revisions in the cross-check. Match on the current page ID for the month.

Pipeline rule: a keyword count is reported only with its page-ID match, and the list of move, delete, restore and merge events for the month is reported alongside it.

### Results with the page-ID match (revision-create events)

Page ID is the current article's ID for each keyword, from the Wikipedia API. Title counts are shown beside the page-ID counts. Rates are per million revision-create events in the month (August 2018: 4,601,984; August 2024: 5,465,097).

| Keyword | Aug 2018 title | Aug 2018 page ID | per M | Aug 2024 title | Aug 2024 page ID | per M |
|---|---:|---:|---:|---:|---:|---:|
| PSV Eindhoven | 35 | 34 | 7.4 | 19 | 17 | 3.1 |
| CD-i | 25 | 23 | 5.0 | 0 | 0 | 0.0 |
| ProPublica | 27 | 25 | 5.4 | 6 | 6 | 1.1 |
| Compact disc | 20 | 20 | 4.3 | 20 | 20 | 3.7 |
| Health technology | 18 | 15 | 3.3 | 0 | 0 | 0.0 |
| Sleep apnea | 9 | 9 | 2.0 | 2 | 2 | 0.4 |
| Eindhoven | 7 | 7 | 1.5 | 3 | 3 | 0.5 |
| Grundig | 6 | 5 | 1.1 | 13 | 13 | 2.4 |
| Cassette tape | 6 | 5 | 1.1 | 6 | 6 | 1.1 |
| NXP Semiconductors | 5 | 0 | 0.0 | 13 | 13 | 2.4 |
| Philips | 5 | 4 | 0.9 | 8 | 6 | 1.1 |
| ASML Holding | 1 | 1 | 0.2 | 4 | 4 | 0.7 |
| Respironics | 3 | 2 | 0.4 | 0 | 0 | 0.0 |

Other keywords (Exor, Gerard Philips, Peter Navarro, FDA, Ventilator, CPAP, Frits Philips, Home appliance, Magnavox) have 0 to 3 events in either month and are not separated from noise.

What the page-ID match changes:
- **Philips** now agrees with the API in both months (4 and 6).
- **NXP Semiconductors** has 5 title matches in 2018 and none by page ID. The current article's page ID did not exist in 2018, so those 5 revisions belong to an earlier page under the same title. This is a delete-and-recreate case (checklist item 3).
- **CD-i**, **Health technology**, **PSV Eindhoven** and **ProPublica** lose a few events each, which are title matches on other page IDs.

Not yet done: the page-ID match uses only the current article's ID. A page deleted and recreated in a later month would be missed in the earlier month, so the NXP and Health technology rows need the per-month ID check from the checklist.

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
| Health technology | 15 | 4.7 | 0 | 0.0 |
| Sleep apnea | 9 | 2.8 | 2 | 0.5 |
| Eindhoven | 7 | 2.2 | 3 | 0.8 |
| Cassette tape | 5 | 1.6 | 6 | 1.6 |
| Grundig | 5 | 1.6 | 13 | 3.5 |
| Philips | 4 | 1.3 | 6 | 1.6 |
| Gerard Philips | 3 | 0.9 | 0 | 0.0 |
| Exor (company) | 3 | 0.9 | 2 | 0.5 |
| Peter Navarro | 2 | 0.6 | 3 | 0.8 |
| Respironics | 2 | 0.6 | 0 | 0.0 |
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
- **Health technology** is 15 in 2018, including a page created and deleted on 2018-08-25. The deleted page is skipped, so the count is 15, not 16.
- **Respironics** is 2 in 2018. Its `Philips_Respironics` page (created and deleted in August 2018) is also skipped.
- **Cassette tape** is 5 in 2018 and 6 in 2024. Its April 2020 recreated pages are the case that the rule was built for; that month is a test only and is not reported here.
- Discussion activity (all namespaces) is kept in the module output as `discussion_*` fields, for the talk-page and controversy analysis.
