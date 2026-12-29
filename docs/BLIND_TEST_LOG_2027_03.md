# Log for the March 2027 blind test

The freeze commit, the owner's decisions and any problems are written here. Plan: `BLIND_TEST_PLAN_2027_03.md`.

**Freeze commit:** none yet

| Date | What happened |
|---|---|
| 2026-12-29 | Test script written and tested on invented data (step 2). Article IDs, names and alarm levels saved with `setup`. Not rehearsed, not reviewed, not frozen |
| 2026-12-29 | Rehearsal run from start to finish on 2026-11 (step 3); results below. It found one bug: a title written in quotes moved the file search to the wrong place, which stopped the run and had reported no views for 5 names. Fixed, and every month fetched with the old code was fetched again. The empty entries in the dashboard's saved redirect lookups were checked with the fixed code: none changes |

## Rehearsal on 2026-11

Not a test result: November 2026 was already on the dashboard.

| Test | Result | Pass rule | Outcome |
|---|---|---|---|
| 1 | 0.54 | At least 0.50 | Pass |
| 2 | 4 alarms: Gerard Philips, Compact disc, Health technology, Sleep apnea | At most 3 | Fail |
| 3 | 28 of 29 | At least 24 | Pass |
| 4 | 0.99 | At least 0.90 | Pass |

- All 30 topics were kept. The edit file had 6,983,136 rows, none malformed.
- Test 1 by article ID gives 0.548, 0.781 and 0.669 for August 2018, 2024 and 2026, the same as the plan's table.
- By the dashboard's method, November 2026 has 3 alarms: Gerard Philips is just under its level (0.225 against 0.229) by that method and just over it (0.238) by article ID. The typical gap between the two scores is 0.008.
- **No rule or pass mark was changed because of these results.**

## To settle before the freeze

- The plan lists "test 1 by the dashboard's counting method" as a figure that is not scored. The script instead counts **every view under the listed names, whatever page it reached**. The dashboard also leaves out months in which a name led elsewhere, using page histories, which the script does not read. The owner decides whether this is enough, before the freeze.
