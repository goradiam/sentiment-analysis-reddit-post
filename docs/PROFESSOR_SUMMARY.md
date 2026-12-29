# Summary for review: what Wikipedia can tell us about attention

A learning project, as of 2026-12-29. **Checked by AI tools, not yet peer reviewed.**

## How the objective changed

**First aim** (the project's first README, September 2026): a pipeline that judges the sentiment of Philips-related Reddit posts, shows it in a dashboard and deploys it.

**Why it changed:** the only labelled posts were 24 invented ones, and the model trained on them was no better than a free word list. Reddit does not allow training on its posts without consent. No other real labelled comments were available.

**Aim now:** to learn whether public Wikipedia data can show which Philips-related topics get attention, and where it misleads. Sentiment is on hold, on the `sentiment` branch.

## Wider objectives

The wider aim was to learn how to take a small sample to something dependable, and to know when the data cannot support a claim.

| Objective | Where it stands |
|---|---|
| Take ideas from blog posts from sample to production | Partly met: a quality gate is built and tested, but there is no real model for it to judge |
| A reusable way to handle Wikipedia data, including renames and rate limits | Largely met, as scripts and a guide; not packaged as a skill |
| Click labels from behaviour, using the layout of the MIND news dataset | In the background on the `click-labels` branch, on invented data only: MIND's licence limits its use, and Wikipedia click counts cannot give these labels |
| Explain the quiet and busy periods | Partly met: the charts show the changes, but most causes are unknown |

## Question

For Philips-related topics on English Wikipedia: are articles that are read more also edited more? It measures attention, not opinion.

## Data and method

- **Views and edits** from Wikimedia's public datasets (CC0). The topics were chosen by hand.
- **Views:** those made under an article's main name and listed other names. **Edits:** revisions of the article. The first test's views included bots.
- **Blind test:** the claims and pass marks were written and frozen before the test month, August 2026, was opened.

## Result of the first blind test (August 2026)

| Claim | Result | Needed | Outcome |
|---|---|---|---|
| Articles read more are edited more, within a month (main claim) | Correlation 0.66, 29 topics | At least 0.50, p below 0.05 | Pass |
| Changes in edits follow changes in views | 9 of 22 agree | At least 16 of 22 | Not shown |
| The readership ranking is stable | Correlation 0.98 | At least 0.80 | Pass |

## Why to be cautious

- **The main link may only separate edited from unedited topics.** Counting only topics with at least one edit, the correlation was 0.04, 0.09 and 0.68 in August 2018, 2024 and 2026.
- **It is not a link within the month.** Edits in August 2026 match views in August 2024 just as well, so popular articles may simply stay popular.
- One language, 30 hand-picked and often related topics, few months.
- These two comparisons were worked out after the first test and were not part of it. They leave out bot views, which the first test included.

## The next test

A second blind test on March 2027 is planned, and can still be changed until it is frozen on 2027-02-28: `BLIND_TEST_PLAN_2027_03.md`. It counts views by article ID, a method that differs from the first test.

## What I would like your view on

1. Is the question worth asking, or is the answer already well known?
2. Are a correlation of 0.50 and the other pass marks fair?
3. Does choosing the topics by hand make the result too weak?
4. What must I declare about AI help and reused code?
5. Is the method reusable on another topic or dataset? We have not tested this; everything was built around Philips.

## Declarations

- **AI help:** an AI coding assistant wrote much of the code, tests and documents, including this page. Two other AI agents reviewed the March 2027 plan.
- **Reused code:** the project is a fork of `tanisha25/sentiment-analysis-reddit-post`, which has no licence.

## Where to check

`README.md` (sources), `BLIND_MONTH_TEST_PLAN.md` (first test), `WIKIPEDIA_DATA.md` (known traps).
