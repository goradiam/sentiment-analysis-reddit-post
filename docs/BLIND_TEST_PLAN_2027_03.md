# Blind test plan for March 2027

Status: **claims and pass rules approved by the owner on 2026-12-29 (draft 3). Not frozen yet.** Procedures added after a review of the script, and one reported figure that is not scored, were approved by the owner on 2026-12-30. No claim or pass rule changed. Blind month: **2027-03**, approved by the owner on 2026-12-29, before it had happened. How it was chosen: `BLIND_MONTH_HISTORY.md`. Two independent reviews led to this version; see the end.

The month cannot be reused, so nothing in this file may change after the freeze.

## Question

Do our earlier findings about attention hold in a month nobody has seen? This says nothing about sentiment.

## How we count

**Every Wikipedia article has an ID number that stays the same when it is renamed. We count only what happened on the topic's article ID.**

- **Views:** Wikimedia's "pageview complete" monthly files, without known bots (`user`). Each line gives a name, the ID of the page the reader arrived at, and the views. For each topic we look up its list of names and add up the views whose ID is the topic's article.
- **Edits:** revisions on the same article ID in the MediaWiki history file, article namespace only.

| What can happen to a name | Result |
|---|---|
| It leads to our article | Counted |
| It leads to another article or a list of meanings, even for part of the month | Those views carry another ID, so they are not counted |
| The article is renamed | Same ID; the new name is added to the list (step 7) |
| Its old name gets a new use | Views from then on carry another ID, so they are not counted |

**Checked on the two open months with saved IDs:** test 1 gives the same result as the dashboard's method, 0.548 in 2018-08 and 0.669 in 2026-08. Compared with that method, about 1% of views are lost, and at most 2.7% for any topic. For 2026-08, the articles are exactly the pages whose edits the first blind test counted.

**Views that cannot be placed** are left out: those without an ID (at most 2.6% of a topic's views so far), and the few recorded under the ID of the redirect itself.

## The tests

| # | Claim | Measure in 2027-03 | Pass rule | Seen in open months |
|---|---|---|---|---|
| **1 (primary)** | More-read articles tend to be the more-edited ones | Spearman correlation of edits and views, 30 topics | At least 0.50 | 0.55 (2018-08, 29 topics), 0.78 (2024-08), 0.67 (2026-08) |
| 2 | The alarm for unusual months stays quiet in an ordinary month | Topics whose alarm goes off, of 29 | At most 3 | At most 3 in 33 of 35 months; never more than 5. In the Marches of 2024, 2025 and 2026: 5, 0 and 1 |
| 3 | The alarm notices a doubling | Topics where a planted doubling sets it off, of 29 | At least 80%, rounded up (24 of 29) | 86% to 97% in all 35 months |
| 4 | The readership ranking is stable | Spearman correlation of views, 2026-08 against 2027-03, 30 topics | At least 0.90 | 0.95 to 0.98 for August to the next March, 8 pairs |

**Test 1 decides the headline.** Each result is reported by itself, and we expect all four to pass.

The figures for open months come from `python -m samples.validation.blind_plan_figures`. They use the dashboard's counting method, because IDs have been saved for only two months so far.

### The alarm, exactly

- A month's **score** is the natural log of its views per million, divided by the median of the 12 months before it.
- "Views per million" means per million views of English Wikipedia: all platforms, `user`.
- A topic's **alarm level** is the 95th percentile (linear interpolation) of its scores from 2021-05 to 2023-12, taken from the dashboard's data and saved at the freeze.
- The alarm **goes off** if the score is above the level.
- A **planted doubling** is the March value multiplied by 2.
- For March 2027, the 12 months before are 2026-03 to 2027-02, counted by article ID like March itself.

### What the results can and cannot show

- **Test 1 can fail.** If the link is as strong as in one of the open months, the chance of passing is between about 63% and 99%.
- **A pass on test 1 is not a link within the month.** Edits in 2026-08 match views in 2024-08 equally well (0.67). It shows that popular articles keep being edited more.
- **It may only separate edited from unedited topics.** Among topics with at least one edit, the correlation was 0.04, 0.09 and 0.68 in the three open months.
- **Test 2 fails about 5% of the time by chance**, and real news counts as an alarm. It is weak at finding a worse alarm: at a true false-alarm rate of 10% it still passes 67% of the time.
- **Tests 3 and 4 are easy to pass.** They would catch a broken method. Test 3 uses the same March values as test 2: an alarm that never goes off passes test 2 but fails test 3.

## Topics

- **PSV Eindhoven is left out of every test.** Its share of views is typically 44% lower in March than in August, but varies widely. This does not favour us: with it, test 1 would have been 0.70 instead of 0.67 in 2026-08.
- **Signify N.V. is also left out of tests 2 and 3.** Its article began in 2021, too late for an alarm level.
- **Ventilator has two articles**, which are added together.

**A topic is dropped from every test** if, in March or in any of the 12 months before:

- one of its article IDs has no views, for example because the article was deleted or merged, or
- more than 10% of the views under its names have no ID.

The script applies this rule, and dropped topics are named. The pass rules stay as written, with test 3 at 80% of the topics left, rounded up. **If fewer than 23 of the 30 topics are left, all four tests are "not tested".**

## Freeze

| Frozen on or before 2027-02-28 | Added afterwards, in new files |
|---|---|
| This plan | New names of renamed articles |
| The test script and the code it uses | Views by ID, 2026-08 and 2026-03 to 2027-02 |
| Article IDs and names, by topic | March views by ID, and edits |
| Alarm levels | The result |

- Frozen files are never edited, except to fix a bug as set out below. The freeze commit, decisions and problems are written in `BLIND_TEST_LOG_2027_03.md`.
- The freeze commit is also tagged `march-2027-freeze` and pushed, as a second record of it. The script refuses a freeze commit dated after 2027-02-28 or outside the branch's history, and an uncommitted log.
- The test keeps its own data files, so dashboard updates cannot change it.
- The script refuses to run if a frozen file has changed, if a step is out of order, or if its output already exists.

## Steps

**Before the month**

1. The owner approves the claims and pass rules. Done on 2026-12-29.
2. Write the script, and test it on invented data: a rename, a name with a new use, a dropped topic, a failed download and an interrupted run.
3. Rehearse everything on 2026-11, which needs the ID files for 2025-11 to 2026-11, and repeat test 1 by article ID on 2018-08, 2024-08 and 2026-08. If test 1 differs from the table by more than 0.05 in any of them, go back to the owner before the freeze.
4. Independent review of the script.
5. Freeze by **2027-02-28**. If that is missed, March 2027 is not used and a later month is chosen.

**After the month**

6. From 2027-04-01, ask Wikipedia's move log which new names our articles got up to 2027-03-31.
7. Add those names to a new file and commit it. Nothing else may be added.
8. Fetch views by ID for 2026-08 and for 2026-03 to 2027-02, and commit them.
9. Fetch March views by ID and the edit file. Check integrity only: sizes, checksums, number of rows, and malformed rows (stop if above 0.1%).
   - The views files are read in parts, so their checksum cannot be checked. Their address, size, date and the number of incomplete lines are recorded instead.
   - The edit file must be named as downloaded, hold only English Wikipedia rows dated in March 2027, and have the size the server reports.
   - Download the edit file as soon as it appears, in April, and keep it. Only the two latest snapshots were listed on the server on 2026-12-29.
10. Run the tests once. The script saves all results together, or none.
11. Report everything, pass or fail. Only then move `NEXT_BLIND_MONTH` and update the dashboard past February 2027.

**Edit file:** the earliest MediaWiki history snapshot that contains all of 2027-03, even if later ones exist. If two downloads of it fail the checks, use the next one.

## If something goes wrong

- **A download fails or is rate-limited:** wait as told and try again. Only a "not found" answer counts as zero views, never a failed request.
- **Data is not usable by 2027-07-31:** the tests that need it are "not tested", which is never a pass.
- **The script stops before saving a result:** fix it, log it and run again.
- **A bug is found after the freeze but before a result exists:** fix it in a new commit, and add to the log `**Fix commit:**`, the commit's hash in backquotes and the reason. The script accepts the files as they are in that commit, and records it in the result. A fix may only make the code do what this plan says; claims, pass rules and topics do not change.
- **The edit file is still not usable after 2027-07-31:** add to the log `**Edits not usable:**` and the reason, and run `evaluate --month 2027-03 --edits-not-usable`. Test 1 is "not tested" and tests 2 to 4 run.
- **A later edit snapshot is used:** the log needs a line `**Later edit snapshot:**` with the reason.
- **A bug is found after the result:** a bug means that the code does something other than this plan. The first output is kept and marked "affected by a bug", the corrected one is marked "not blind", and neither counts as a pass.
- **A result looks odd, but the code follows the plan:** it stands.
- **The owner decides** which of these cases applies, in the log with a reason. The owner may not add a rule, change a pass rule or drop a topic.

## Until then

Do not look up March 2027 views or edits for these topics on any website, and do not use news about them to change the plan.

## Reported but not scored

- Test 1 with 2026-08 views; among edited topics only; and without Philips and Respironics.
- Test 1 counting every view under the topic's names, whatever page it reached. (This replaced "by the dashboard's counting method", which would need page histories.)
- The share of each topic's views that reached another page, or had no ID.
- Whether changes in edits follow changes in views. In the first test 9 of 22 agreed, and 16 were needed.

## Limits

- One month and 30 hand-picked topics, many of them related. A pass does not carry over to other articles.
- The pass rules are judgement calls, set with the open months in view.
- Views under a name that is not on our list are missed.
- The alarm levels come from the dashboard's method and the March scores from article IDs. Both compare a month with its own past, so a steady 1% to 3% loss cancels out. The rehearsal checks this.

## Later, not part of this test

- A better test of whether edits follow views, using several months of edits.
- Alarm levels from article IDs, which needs about 44 more monthly files.
- Moving the dashboard to article IDs.
- An alarm check on real events instead of planted doublings.

## Reviews

Both reviewers were AI agents that had not seen how the plan was made. A person with statistics experience would add a check that they cannot.

| Review | Main findings | What changed |
|---|---|---|
| Draft 1 | Nothing tested the redirect correction; steps clashed with the freeze; saved code would skip new data; loose rules | Draft 2: a new redirect test, separate data files, written rules |
| Draft 2 | The redirect test accepted wrong pages and rarely tested anything; the name rules failed when an old name got a new use; the alarm was not defined | This draft: counting by article ID replaces the redirect test and the name rules; the alarm is defined |

Draft 2 also said that test 1 scores 0.670 "without the redirect correction". That figure was for main titles only, without any other names.
