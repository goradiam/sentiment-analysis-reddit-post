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

## Review of the script (step 4)

2026-12-30, by an AI agent that had not seen how the script was written. **No person has reviewed it.**

| Finding | What was done |
|---|---|
| Any edit file with the right month in its name was accepted | The name, the wiki, the dates and, for March, the size on the server are checked |
| No way to fix a bug after the freeze | A logged fix commit |
| Without edits, all four tests were lost | Test 1 alone becomes "not tested" |
| The freeze commit could be moved unnoticed | The log must be committed; the commit must be in the history and dated in time; a tag |
| A half-finished download was trusted | It is refused unless the same code made it from the same file |
| The result did not record its inputs | It records their checksums, the commit and the numpy version |
| No integrity check on views | Source file, size, date and incomplete lines are recorded; above 0.1% incomplete stops the run |
| Only rate limits were retried | Server and connection failures are retried too; partial range answers are checked |
| The edit step did not require the views first | It does, for March |
| Month names were not checked | They are |
| "Changes follow" counted Philips and Respironics | Left out, as in the first test (reported, not scored) |

**Checked on real data after the changes (November 2026):** same edit counts and same four results; 60 names read again match; none of 7,174,962 lines read was incomplete.

**Still possible:** someone with write access to the repository can rewrite its history, or forge a half-finished download. The tag and GitHub's copy are the outside record.

**April 2026 difference, explained:** in the rehearsal, 43 names had 1 to 10 fewer views than the pageviews API. For the two checked, Philips and Compact disc, the daily figures in the file add up to its monthly figure, and match the API on 29 days; the whole gap is on 7 April 2026. The file and the API differ on Wikimedia's side. The test uses the files.

**Renames:** the move-log lookup was also tried live on ASML Holding and returned its move of 2026-03-28 with the right article ID.

## Decisions by the owner

2026-12-30:
- Approved the six procedures added to the plan after the review: a logged fix commit; only test 1 "not tested" if the edits are unusable; downloading the edit file in April; tagging the freeze; recording the view files' source; a logged reason for a later edit snapshot.
- "Test 1 by the dashboard's counting method", reported and not scored, is replaced by every view under the topic's names.

## Left before the freeze

- A review by a person, if one can be had. Not required by the plan.
- The freeze itself, by 2027-02-28.
