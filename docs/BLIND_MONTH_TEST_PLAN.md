# Blind-month test plan

Status: **APPROVED 2026-12-28 by the repository owner, FROZEN and RUN 2026-12-28.** The month is used up. Blind month: **2026-08**. Written from the two sampling months only (2018-08 and 2024-08). No blind-month value was opened to write the plan. The pass rules below are fixed.

## Result

Run once with the frozen script at `77f1abd`. No bug was found, and nothing was rerun or changed after opening.

| # | Claim | Result | Pass rule | Outcome | Predicted |
|---|---|---|---|---|---|
| **1 (primary)** | Articles read more are edited more, within a month | Correlation **0.66**, p = 0.0002, 29 keywords | At least 0.50 and p below 0.05 | **Pass** | Pass |
| 2 | Changes in edits follow changes in views | **9 of 22** agree | At least 16 of 22 | **Not shown** | Fail |
| 3 | The readership ranking is stable | Correlation **0.98** | At least 0.80 | **Pass** | Pass |

What this supports:

- Edit counts give a rough ranking of which of these articles get more attention in a month.
- Edit counts should not be used to say whether attention to an article went up or down.
- It says nothing about sentiment, or about articles outside these 29 keywords.

Kept out of the scoring, as planned: Philips (views 58,831 to 52,015, edits 6 to 10) and Respironics (views 1,344 to 1,831, edits 0 to 0), from 2024-08 to 2026-08.

Data check: 6,454,966 rows, none malformed; file size 570,705,272 bytes; SHA-256 `a091ee96e4849baac12f9f95b120bbd5bce474066bcaa84acd6f8c38ca0b8dc3`. All 44 titles returned pageviews. The full output is in `samples/validation/blind_result_2026_08.json`, with its inputs in `blind_edits_2026_08.json` and `blind_views_2026_08.json`.

## Why 2026-08 and not 2026-03

**Decision: use 2026-08. 2026-03 is retired as the blind month.** It stays unused in outputs.

| | 2026-03 | 2026-08 |
|---|---|---|
| Clickstream | Seen: all keywords were computed and committed (`2ea4f23`), then removed in `7dd3a08`. The numbers remain in the public git history | Not downloaded |
| Pageviews | Seen for at least ASML, Philips Electronics, Philips Lighting, Signify and Respironics | Downloaded earlier for Philips and Respironics only |
| Edit counts | Not opened | Not downloaded |
| Titles | One title was once chosen using March evidence | Untouched |
| Season | March, against two Augusts | August, like both sampling months |
| Files available | Yes | Yes |

## What is being tested

The claims come from the sampling months. Each has one measure and one pass rule, fixed now.

Keywords: the 31 in `terms.tsv`, minus **Philips** and **Respironics**, whose 2026-08 pageviews may already have been seen. That leaves 29. The two are reported separately and do not count towards any result.

| # | Claim | Measure | Sampling baseline | Pass rule |
|---|---|---|---|---|
| **1 (primary)** | Within a month, articles that are read more are edited more | Spearman correlation of edits and pageviews across the 29 keywords | 0.63 (2018-08), 0.78 (2024-08) | Correlation of at least 0.50 **and** one-sided permutation p below 0.05 (10,000 shuffles, seed 42) |
| 2 | The *change* in edits follows the *change* in views | Keywords moving in the same direction from 2024-08 to the blind month | 10 of 19 | At least the count in the table below |
| 3 | The readership ranking is stable | Spearman correlation of pageviews, 2024-08 against the blind month | 0.92 | At least 0.80 |

**Expected results:** 1 passes, 2 fails, 3 passes. Test 1 alone decides the headline. Tests 2 and 3 are secondary.

Pass count for test 2 (one-sided binomial, 5%), where n is the number of keywords whose edits and views both changed:

| n | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 | 27 | 28 | 29 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Needed | 10 | 10 | 11 | 12 | 12 | 13 | 13 | 14 | 15 | 15 | 16 | 16 | 17 | 18 | 18 | 19 | 19 | 20 |

Below n = 12, report test 2 as "not enough data". The test is weak: with n = 19 it would miss a true 70% agreement about half the time. A fail means "not shown", not "no link exists".

## Fixed method

- **Edits:** revision creates in the article namespace, with the default selection rules (deleted-page skip on, same-month recreations on, the current two-page exemption list). No new exemptions.
- **Pageviews:** `all-access`, `all-agents`, full calendar month, all known titles summed.
- **Ties and zeros:** zero edits stay in as zero. Ties get average ranks. A keyword with no pageview data under any title is dropped from tests 1 to 3 and named.
- **Sources:** the 2026-08 MediaWiki history file from the 2026-11 snapshot, and the pageviews API. Record file size and checksum.
- **Snapshot difference:** the sampling-month edit counts came from the snapshot recorded in `samples/clickstream_drift/README.md`. If the snapshot differs, rerun the sampling months on the new one first and record any change.

## Steps

**Before opening any blind value**

1. The owner approves the month and the pass rules.
2. Update the title mapping for 2026-08 from the **move log only**. Every new title needs a logged move dated on or before 2026-08-31. Do not look at counts to choose titles.
3. Extend the scripts to accept the blind month, and write the test script. Check that it reproduces the baselines above from the sampling months.
4. Run the full test suite, commit, and record the commit hash here as the freeze point.

**Freeze commit:** `77f1abd29fb300272f24b826a77e1ffdf4e38f6a`

Checks at the freeze:

- **Titles:** the move log to 2026-08-31 needs no new titles. Cassette tape, Respironics and ASML Holding moved since 2024-08, and their old and new names are already mapped.
- **Results:** `blind_test.py baseline` gives 0.63, 0.78, 10 of 19 and 0.92, as in the table above.
- **Counting:** run on both sampling dumps from the 2026-11 snapshot, `blind_test.py edits` gives the same edit counts and article totals as the committed results, with no malformed rows.
- **Guard:** the script refuses the blind month if any file in its `FROZEN` list differs from the freeze commit, and it never overwrites an edit count or result file. It does not stop someone from editing the plan or the guard itself; git history would show that.

**Opening**

5. Download the files and check integrity only: size, checksum, row count and share of malformed rows (stop if above 0.1%).
6. Run the frozen script once and save the full output:

   ```text
   python -m samples.validation.blind_test edits --month 2026-08 --dump FILE --out samples/validation/blind_edits_2026_08.json
   python -m samples.validation.blind_test views --month 2026-08 --out samples/validation/blind_views_2026_08.json
   python -m samples.validation.blind_test evaluate --edits samples/validation/blind_edits_2026_08.json --views samples/validation/blind_views_2026_08.json --out samples/validation/blind_result_2026_08.json
   ```


**After opening**

7. Report all three results, pass or fail, with the two excluded keywords shown separately.
8. If a bug is found, keep the first output, fix it, rerun, and publish both with the reason. Results after a fix are labelled "not blind".
9. Do not change keywords, titles, rules or thresholds because of the result. The month is then used up, and any new idea needs a new month.

## Limits

- One month and 29 hand-picked keywords. A pass does not generalise beyond them.
- Most edit counts are small, and about half of the keywords have zero edits in a month.
- The thresholds are judgement calls set below the sampling baselines, not taken from a published standard.
- This covers attention measures only. It does not test the Reddit sentiment model or MIND labelling.
