# Blind test plan for March 2027

Status: **DRAFT 2, 2026-12-29. Not approved, not frozen.** Blind month: **2027-03**, approved by the owner on 2026-12-29, before it had happened. How it was chosen: `BLIND_MONTH_HISTORY.md`. Draft 1 was reviewed independently; what changed is listed at the end.

The month cannot be reused, so nothing below may change after the freeze.

| Month | Status |
|---|---|
| 2026-03 | Disqualified: its click counts were seen before it was chosen |
| 2026-08 | Used up by the first test, `BLIND_MONTH_TEST_PLAN.md` |
| **2027-03** | **Blind.** Checked on 2026-12-29: no saved data goes past 2026-11 |

## What this test is for

Two separate questions:

1. **Do the earlier findings hold in a new month?** Tests 1, 3, 4 and 5.
2. **Do the names we count lead to the right article?** Test 2. This is the only test of the redirect correction. The others score almost the same with or without it: test 1 gives 0.669 with it and 0.670 without it in 2026-08.

It says nothing about sentiment.

## The tests

| # | Claim | Measure in 2027-03 | Pass rule | Seen in open months | Expected |
|---|---|---|---|---|---|
| **1 (primary)** | More-read articles tend to be the more-edited ones | Spearman correlation of edits and views, 30 topics | At least 0.50 **and** one-sided permutation p below 0.05 (10,000 shuffles, seed 42) | 0.55 (2018-08, 29 topics), 0.78 (2024-08), 0.67 (2026-08) | Pass |
| **2** | The names we count lead to the right article | For each of the 30 topics, the share of counted views with a page ID that reached the topic's own page | At least 95% for **every** topic | Lowest topic: 99.8% (2018-08), 99.9% (2026-08) | Pass |
| 3 | The alarm for unusual months stays quiet in an ordinary month | Topics whose one-month alarm goes off, of 29 | At most 3 | At most 3 in 33 of 35 months; 1.6 on average; never more than 5 | Pass |
| 4 | The alarm notices a doubling | Share of the 29 topics where a planted doubling sets it off | At least 80%, rounded up (24 of 29) | 86% to 97% in all 35 months | Pass |
| 5 | The readership ranking is stable | Spearman correlation of views, 2026-08 against 2027-03, 30 topics | At least 0.90 | 0.95 to 0.98 for August to the next March, 8 pairs | Pass |

**Test 1 decides the headline for question 1, and test 2 alone answers question 2.** Each result is reported by itself. They are not added up.

All figures from open months come from `python -m samples.validation.blind_plan_figures`.

### How likely each is to fail

- **Test 1:** if the link is as strong as in one of the open months, the chance of passing is between about 63% and 99%. The range covers all three months, sampling single topics or whole topic groups. The p-value rule adds nothing in practice, because 0.50 with 30 topics already gives p of about 0.003.
- **Test 2** fails if we miss a name that changed its target. Without the correction, two topics would have failed in 2018-08: Signify N.V. (7%) and CPAP.
- **Test 3** fails about 5% of the time by chance alone. It is weak at finding a worse alarm: if the true false-alarm rate were 10% instead of 5%, it would still pass 67% of the time. A real event, such as news about several topics, counts as a fail too.
- **Tests 4 and 5 are easy to pass.** They would catch a broken method, not prove a good one. Test 4 uses the same March ratios as test 3, so the two are not independent. They belong together: an alarm that never goes off passes test 3 but fails test 4.

### What a pass on test 1 does not show

- **It is not a link within the month.** Edits in 2026-08 match views in 2024-08 equally well (0.67). Popular articles stay popular.
- **It may only separate edited from unedited topics.** Among topics with at least one edit, the correlation was 0.04, 0.09 and 0.68 in the three open months.

## Reported but not scored

- Test 1 with 2026-08 views instead of March views.
- Test 1 among topics with at least one edit.
- Test 1 without Philips and Respironics, which the first test left out.
- Test 1 without the redirect correction.
- **Whether changes in edits follow changes in views**, 2026-08 to 2027-03. In the first test 9 of 22 agreed and 16 were needed. It is no longer scored, because with this many topics it would miss a true 70% agreement about half the time. A better version needs several months of edits, and must not be designed after seeing this month.
- The March figures for PSV Eindhoven.

## Topics

- **PSV Eindhoven is left out of every test.** Its share of views is typically 44% lower in March than in August, but varies widely by year. This does not favour us: with it, test 1 would have been 0.70 instead of 0.67 in 2026-08.
- **Signify N.V. is also left out of tests 3 and 4.** Its article began in 2021, too late to set an alarm level.
- **Philips and Respironics are included**, because nobody has seen their March 2027 values.

**If a topic drops out during the test** (see the redirect rules), these limits apply:

| Topics left | Test 1 | Test 2 | Test 3 passes with at most | Test 4 | Test 5 |
|---|---|---|---|---|---|
| 26 or more | Same rule | Every topic left | 3 alarms | 80%, rounded up | Same rule |
| 20 to 25 | Same rule | Every topic left | 2 alarms | 80%, rounded up | Same rule |
| Under 20 | Void | Void | Void | Void | Void |

Dropped topics are always named. "Void" is reported as "not tested", never as a pass.

## Redirects and names

Views are recorded under the name people open, so this step decides what is counted.

1. **The names are fixed at the freeze**, as a written list: the main titles and the other names the dashboard counts on that day. Names created later are not counted.
2. **Renamed articles:** if the move log shows that a topic's article moved on or before 2027-03-31, its new title is added to the list for views and to the terms used for edits. Nothing else may be added.
3. **Names that led elsewhere:** a name is left out if it led outside its topic for **more than 24 hours in total** during March 2027. It is then left out of the 12 comparison months too, so that the alarm compares like with like. A shorter diversion is ignored: a day is about 3% of the month, which test 2 allows.
4. **If the topic's current article title is itself left out or deleted, the whole topic is dropped.** Nearly all of ASML Holding's recent views come through "ASML", so half a topic would mislead.
5. **Sources:** the page history for names that are redirects, and the move and deletion log for all names. **Page histories of the articles themselves must not be opened**, because they show the edits.
6. A name with no data in the page view service counts as zero views.

A redirect made by editing an article, without a move, is not caught by step 5. Test 2 would show it.

## Fixed method

- **Views:** without known bots (`user`), as in the dashboard's trend charts. The first test included bots, so the two results for test 1 are not exactly comparable.
- **Edits:** the counting rules of the first test, `count_edits` in `blind_test.py`, with the terms file extended only by rule 2 above. No page is exempted beyond the current list.
- **Edit file:** the earliest MediaWiki history snapshot that contains all of 2027-03, even if later ones exist. If two downloads of it fail the checks, use the next snapshot. If none is usable by **2027-07-31**, test 1 is void and the others are still reported.
- **Page IDs (test 2):** Wikimedia's "pageview complete" monthly file for 2027-03, without bots. A page is the topic's own if it is the topic's article or one of the counted names. Views without a page ID are left out, and their share is reported.
- **Alarm:** the level for each topic comes from 2021-05 to 2023-12 and is saved at the freeze. March 2027 is compared with the median of 2026-03 to 2027-02. Views are per million views of English Wikipedia.
- **Zeros and ties:** zero edits count as zero, and ties get average ranks.

## What is frozen, and what may be added

| Frozen on or before 2027-02-28 | Added afterwards, in this order |
|---|---|
| This plan | Views for 2026-03 to 2027-02 |
| The test script and the code it uses | Logged moves up to 2027-03-31 |
| The list of names, by topic | Names left out in March, with dates |
| The alarm level of each topic | March views, page IDs and edits |
| The terms file | The result |

- **The test keeps its own data files.** It does not use the dashboard's saved views, which skip names already saved and stop checking redirects in December 2026. Updating the dashboard therefore cannot change the test, and the freeze does not block the dashboard.
- **The script checks this itself.** It refuses to run if a frozen file has changed, if a step is out of order, or if an output already exists.

## Steps

**Before the month begins**

1. Second independent review of this plan, then the owner approves the claims and pass rules.
2. Write the test script. It must give the figures in the table above from open months.
3. Test it on invented data: a renamed article, a name that led elsewhere for 3 hours and for 3 days, a dropped topic, a name without views, a failed download, and an interrupted run.
4. Rehearse every step on an open month, including the downloads.
5. Independent review of the script.
6. Commit, and record the freeze commit here. **Deadline: 2027-02-28.** If it is missed, March 2027 is not used, and a later month is chosen.

**Freeze commit:** none yet

**After the month ends**

7. From 2027-04-01: fetch the views for the 12 comparison months.
8. Read the move and deletion logs and the redirects' page histories. Commit the added titles and the names left out, **before any March views are fetched**.
9. Fetch March views, page IDs and the edit file. Check integrity only: sizes, checksums, number of rows, and share of malformed rows (stop if above 0.1%).
10. Run the tests once and save the full output.
11. Report all five results, pass or fail, with the unscored figures.
12. Then, and only then, move `NEXT_BLIND_MONTH` and update the dashboard past February 2027.

## If something goes wrong

- **A download fails, is cut short or is rate-limited:** wait as told and try again. This is not a second run, because no result has been computed.
- **The script stops before printing any result:** fix it, record the fix, and run again. The frozen rules may not change.
- **A bug is found after a result was printed:** a bug means only that the code does something other than this written plan. Keep and publish the first output, fix the code, and publish the second one marked "not blind".
- **A result looks odd but the code follows the plan:** it stands.
- **Who decides:** the owner, in writing in this file, with the reason and date.

## Until then

- Do not look up March 2027 views or edits for these topics, on any website.
- Do not use news about these topics in March 2027 to change the plan.

## Limits

- One month and 30 hand-picked topics, many of them related. A pass does not carry over to other articles.
- About a third to a half of the topics have no edits in a month.
- The pass rules are judgement calls, set with the open months in view. The open months were also used to build the method, so they may make it look better than it is.
- Test 2 checks that counted views reached the right article. It does not show whether we missed other names for it.

## Changes since draft 1

An independent reviewer, an AI agent that had not seen how the plan was made, reproduced every figure and asked for changes. All were made:

| Finding | Change |
|---|---|
| No test checked the redirect correction, although the plan said so | The purpose is reworded, and test 2 is new |
| The steps after the month clashed with the freeze | The test has its own data files, and the additions allowed are listed |
| The saved code would skip new data and miss new redirects | The test does not use it |
| The rule for names that led elsewhere differed between plan and code | One rule: more than 24 hours in March |
| Renames could lose edits; the edit file was not fixed | Rule 2 for names, and the snapshot rule |
| Test 1 was described as a link within the month | Reworded, with two unscored comparisons |
| The 88% chance of passing rested on one month | Now 63% to 99%, from a saved script |
| No rule for dropped topics, or for what counts as a bug | Both added |
