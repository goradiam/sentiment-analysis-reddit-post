# Blind-month test plan

Status: **DRAFT, not frozen.** Written 2026-12-28 from the two sampling months only (2018-08 and 2024-08). No blind-month value was opened to write it. The plan takes effect once the owner approves it and the freeze steps below are done.

## Decision needed: which month is blind

**Recommendation: use 2026-08, and retire 2026-03 as the blind month.**

| | 2026-03 | 2026-08 |
|---|---|---|
| Clickstream | Seen: all keywords were computed and committed (`2ea4f23`), then removed in `7dd3a08`. The numbers remain in the public git history | Not downloaded |
| Pageviews | Seen for at least ASML, Philips Electronics, Philips Lighting, Signify and Respironics | Downloaded earlier for Philips and Respironics only |
| Edit counts | Not opened | Not downloaded |
| Titles | One title was once chosen using March evidence | Untouched |
| Season | March, against two Augusts | August, like both sampling months |
| Files available | Yes | Yes |

If 2026-03 is kept, tests 1 and 2 are only partly blind, because readership was seen and edits were not. Test 3 is not blind at all and must be reported as descriptive. The report must say so.

The rest of this plan assumes 2026-08.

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

**Freeze commit:** _not set_

**Opening**

5. Download the files and check integrity only: size, checksum, row count and share of malformed rows (stop if above 0.1%).
6. Run the frozen script once and save the full output.

**After opening**

7. Report all three results, pass or fail, with the two excluded keywords shown separately.
8. If a bug is found, keep the first output, fix it, rerun, and publish both with the reason. Results after a fix are labelled "not blind".
9. Do not change keywords, titles, rules or thresholds because of the result. The month is then used up, and any new idea needs a new month.

## Limits

- One month and 29 hand-picked keywords. A pass does not generalise beyond them.
- Most edit counts are small, and about half of the keywords have zero edits in a month.
- The thresholds are judgement calls set below the sampling baselines, not taken from a published standard.
- This covers attention measures only. It does not test the Reddit sentiment model or MIND labelling.
