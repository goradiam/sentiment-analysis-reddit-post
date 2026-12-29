# Blind test plan for March 2027

Status: **DRAFT, written 2026-12-29. Not approved, not frozen.** Blind month: **2027-03**, approved by the owner on 2026-12-29. It had not happened when this was written. How it was chosen: `BLIND_MONTH_HISTORY.md`.

The month cannot be reused, so nothing below may change after the freeze.

| Month | Status |
|---|---|
| 2026-03 | Disqualified: its click counts were seen before it was chosen |
| 2026-08 | Used up by the first test, `BLIND_MONTH_TEST_PLAN.md` |
| **2027-03** | **Blind.** Checked on 2026-12-29: no saved data goes past 2026-11 |

## Why test again

The counting method has changed since the first test. Other names for an article are added, and months in which a name led to a different article are left out. The dashboard uses this method, and it has never had a blind test. The first test's result stays as it is.

## What is being tested

| # | Claim | Measure in 2027-03 | Pass rule | Seen in open months | Expected |
|---|---|---|---|---|---|
| **1 (primary)** | Articles read more are edited more, within a month | Spearman correlation of edits and views, 30 topics | At least 0.50 **and** one-sided permutation p below 0.05 (10,000 shuffles, seed 42) | 0.55 (2018-08, 29 topics), 0.78 (2024-08), 0.67 (2026-08) | Pass |
| 2 | The alarm for unusual months stays quiet in an ordinary month | Topics whose one-month alarm goes off, of 29 | At most 3 | At most 3 in 33 of 35 months; 1.6 on average; never more than 5 | Pass |
| 3 | The alarm notices a doubling | Share of the 29 topics where a planted doubling sets it off | At least 80% (24 of 29) | 86% to 97% in all 35 months | Pass |
| 4 | The readership ranking is stable | Spearman correlation of views, 2026-08 against 2027-03, 30 topics | At least 0.90 | 0.95 to 0.98 for August to the next March, 8 pairs | Pass |

**Test 1 alone decides the headline.** Tests 2 to 4 are secondary and are reported one by one, not added up.

- **Test 1 can fail by bad luck.** If the true link is as strong as in 2026-08, it passes about 88% of the time (4,000 bootstrap samples of that month).
- **Test 2 can fail for a good reason.** A real event, such as news about several topics, also sets off the alarm. The result is reported as a fail either way. Causes may be looked into afterwards, but do not change it.
- **Tests 3 and 4 are easy to pass.** They would catch a broken method, not prove a good one.

## What is not tested, and why

**"Changes in edits follow changes in views" is dropped.** It was not shown in 2026-08 (9 of 22 agreed, 16 needed). With this many topics, the same test would miss a true 70% agreement about half the time. A better version needs several months of edits. That is a separate piece of work, and it must not be decided after seeing this month.

This plan says nothing about sentiment.

## Topics

- **PSV Eindhoven is left out everywhere.** It is seasonal: about 44% fewer views in March than in August.
- **Signify N.V. is also left out of tests 2 and 3.** Its article is too young to set an alarm level.
- **Philips and Respironics are included this time**, because nobody has seen their March 2027 views.
- That leaves 30 topics for tests 1 and 4, and 29 for tests 2 and 3.

## Fixed method

- **Views:** without known bots (`user`), the same as the dashboard's trend charts. The names counted are the main titles plus the redirects in `saved_counted()` at the freeze. Views including bots are reported beside them but not scored.
- **Edits:** the same rules as the first test, `count_edits` in `blind_test.py`. No new exceptions.
- **Alarm:** as in `planted_jumps.py`. The level for each topic comes from 2021-05 to 2023-12. March 2027 is compared with the median of 2026-03 to 2027-02. Views are per million views of English Wikipedia.
- **Renamed articles:** new names come only from logged moves dated on or before 2027-03-31.
- **Names that led elsewhere:** a name that pointed to another article on any day of March 2027 is left out for that month, judged from the page history and move log only.
- **Ties and zeros:** zero edits count as zero, and ties get average ranks. A topic without views is dropped from the tests and named.

The first test used views including bots, so the two results for test 1 are not exactly comparable.

## Steps

**Before the month ends**

1. The owner approves the claims and pass rules.
2. Write the test script with its own frozen-file list. It must reproduce the figures in the table above from open months.
3. Test the script on invented data, including a topic without views and a missing file.
4. Commit, and record the freeze commit here. **Deadline: 2027-02-28**, so that everything is fixed before the month begins.

**Freeze commit:** none yet

**After the month ends**

5. Extend the charts to 2027-02 at most. The alarm needs those months.
6. Check moves and redirects for 2027-03, from the logs only. Commit the list of names before fetching any views.
7. Download the edit file when Wikimedia publishes it, some weeks after the month. Check its size, checksum, number of rows and share of malformed rows (stop if above 0.1%).
8. Run the script once and save the full output.

**After opening**

9. Report all four results, pass or fail.
10. If a bug is found, keep the first output, fix it, rerun, and publish both. Anything after a fix is labelled "not blind".
11. Then, and only then, move `NEXT_BLIND_MONTH` and update the charts past February 2027.

## Until then

- Do not look up March 2027 views or edits for these topics, on any website.
- Do not use news about these topics in March 2027 to change the plan.

## Limits

- One month and 30 hand-picked topics. A pass does not carry over to other articles.
- About a third to a half of the topics have no edits in a month.
- The pass rules are judgement calls, set with the open months in view.
- The open months were also used to build the method, so they make it look better than it may be. That is why this test is needed.
