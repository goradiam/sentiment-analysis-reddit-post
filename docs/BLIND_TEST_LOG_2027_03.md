# Log for the March 2027 blind test

The freeze commit, the owner's decisions and any problems are written here. Plan: `BLIND_TEST_PLAN_2027_03.md`.

**Freeze commit:** none yet

| Date | What happened |
|---|---|
| 2026-12-29 | Test script written and tested on invented data (step 2). Article IDs, names and alarm levels saved with `setup`. Not rehearsed, not reviewed, not frozen |

## To settle before the freeze

- The plan lists "test 1 by the dashboard's counting method" as a figure that is not scored. The script instead counts **every view under the listed names, whatever page it reached**. The dashboard also leaves out months in which a name led elsewhere, using page histories, which the script does not read. The owner decides whether this is enough, before the freeze.
