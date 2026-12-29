# Why we need a new blind month

Written 2026-12-29 from the git history and the session records.

**Short answer:** the first blind month had been looked at before it was chosen. The second was used properly, once. The trend charts have since opened every other month up to November 2026. So only a month whose data nobody has downloaded can be blind now.

## What a blind month is

A month of data that nobody looks at while the method is being built. At the end the finished method is run on it once. If the result holds there, the method was not just fitted to the data we already knew.

It works only once. After anyone has seen the numbers, they can influence later choices, even without meaning to.

## What happened

All times are UTC.

| When | What happened | Record |
|---|---|---|
| 2026-12-26 14:15 | Click counts for every keyword were computed and committed for 2018-08, 2024-08 **and 2026-03** | `2ea4f23` |
| 2026-12-27 10:29 | The owner set the rule: two months for sampling, the third stays blind. 2026-03 was taken as the blind month, although its click counts had already been seen | Session record |
| 2026-12-27 15:50 | An audit removed 2026-03 from the outputs. The numbers stay in the public git history | `7dd3a08` |
| 2026-12-28 04:20 | Drafting the test plan showed that 2026-03 was no longer blind. 2026-08 was proposed instead | `fea9584` |
| 2026-12-28 04:21 | The owner approved 2026-08, and 2026-03 was retired | `c574572` |
| 2026-12-28 04:33 | The test script was finished and frozen, before any test data was downloaded | `77f1abd` |
| 2026-12-28 04:52 | The test was run once on 2026-08 and the result saved. **The month is used up** | `e297dc9` |
| 2026-12-28 06:57 | The trend charts downloaded page views for every topic, **January 2018 to November 2026** | `75c27ce` |

## What went wrong, and what did not

- **The mistake was 2026-03.** It was accepted as the blind month without first checking whether its data had been used. Deleting the numbers later could not make it blind again.
- **2026-08 was used as intended.** One run on frozen rules is what a blind month is for. Philips and Respironics were left out of the scoring because some of their page views for that month may have been seen.
- **The trend charts were not a mistake, but they have a cost.** They need every month, so no past month up to November 2026 has unseen page views.

The result of the 2026-08 test still stands. See `BLIND_MONTH_TEST_PLAN.md`.

## Why it matters now

The counting method has changed since the test: other names for an article are added, and months in which a name led elsewhere are left out. These changes have rules set in advance and their own checks, but **no blind test**. Any new claim based on them needs a new blind month.

## Choosing the next one

**Status: March 2027 (2027-03), approved by the owner on 2026-12-29.** Nobody can have seen it, because it had not happened yet. The test plan, `BLIND_TEST_PLAN_2027_03.md`, was approved the same day; it is not frozen yet.

| | March 2027 | August 2027 |
|---|---|---|
| Can anyone have seen it? | No | No |
| Month ends in | About 3 months | About 8 months |
| Same season as the sampling months (August) | No, but this hardly matters; see below | Yes |
| Charts must stay frozen, at least | Until April 2027 | Until September 2027 |
| Risk that someone opens it by accident | Lower, shorter wait | Higher, longer wait |
| Articles renamed or redirected meanwhile | Fewer | More |
| Time to write and freeze a plan first | Enough | Plenty |

The edit data comes out some weeks after the month ends, so the test runs later than the dates above.

**Does the season matter?** Checked on the saved page views for 2018 to 2026:

- **The ranking of topics is as stable in March as in August.** The match with the August two years earlier averages 0.953 for March and 0.956 for August.
- **A typical topic gets the same share of views** in March as in the Augusts on either side (ratio 1.00).
- **One topic is truly seasonal:** PSV Eindhoven, a football club, gets 44% less in March. A March test should leave it out of the scoring, and say so in the plan before any data is opened.

Limits: this covers page views, not edits, which were not checked. March is also five months closer to the August it is compared with, which helps it slightly. Run it with `python -m samples.validation.season_check`.

## Rules, so this does not happen again

1. **Check before choosing.** Search the repository, its git history and any downloads for the month before calling it blind.
2. **Write the choice down the same day**, with who approved it.
3. **Keep downloads away from it.** The trend charts, the neighbour views and the redirect views all use the `LAST` month in `samples/validation/pageview_trends.py`. `LAST` must stay before the blind month until the test has run. The code refuses anything else.
4. **Freeze the plan first:** topics, method and pass marks, before any data for that month is downloaded.
5. **Run it once** and report the result, pass or fail.

The charts may be extended to February 2027 at most. The code cannot stop someone from downloading March 2027 in another way, such as the edit files or a page view query of their own, so rule 3 still depends on people.

## For the next test plan

- **Leave PSV Eindhoven out of the scoring**, because it is seasonal.
- **Test 2 needs a better design.** In 2026-08, 9 of 22 topics agreed and 16 were needed. Views fell for 20 of the 22, and edits changed by only 1 or 2 for 12 of them, so the test could hardly show anything either way. Consider more than one month of edits, and changes relative to total Wikipedia traffic. These ideas came after seeing the result, so they are not evidence.
