# Project checkpoint

As of **2026-12-29**. This is the one page to read first when picking the project up again.

## Where it stands

| Part | State |
|---|---|
| **Attention dashboard** | Works, on real Wikimedia data (CC0) for 31 topics, from January 2018 to November 2026 |
| **Do edits and views line up?** | Yes within a month: 0.66 in the first blind test. Changes in one did not follow changes in the other (9 of 22 topics) |
| **Next blind test, March 2027** | Plan approved on 2026-12-29. Test script not written, plan not frozen |
| **Sentiment** | Not part of `main`. On hold on the `sentiment` branch, which also lists its own conditions for coming back |
| **Reuse in a product** | Not cleared: the original author has given no licence |

## What we may and may not say

| We may say | We may not say |
|---|---|
| People read about this topic more, or less | People like it, or dislike it |
| Topics that are read more also tend to be edited more | Edits rise when readership rises |
| This peak was likely caused by X, with the source linked | Any cause without a source |

## Open actions

### Only the owner can do this

| # | Action | Why it matters | By when |
|---|---|---|---|
| 1 | Ask `tanisha25` for a licence, as a GitHub issue | Without it, the code cannot be used in a product | As soon as possible |

### Work in this repository

| # | Action | Waits for | By when |
|---|---|---|---|
| 2 | Write and rehearse the March 2027 test script, and have it reviewed | A go-ahead | Early February 2027 |
| 3 | Freeze the plan and script | Action 2 | **2027-02-28**, or the month is lost |
| 4 | Run the blind test once | Wikimedia publishing the March data | April to July 2027 |
| 5 | Try the release workflow `cd.yml`, and check its action versions | A decision to publish a release | Before the first release |

**Until the test has run:** do not look up March 2027 views or edits for these topics. Charts may be extended to February 2027 at most.

## Decided, so not open

- Sentiment, and the comments it needs, stay off `main` until real labelled comments exist. Decided by the owner on 2026-12-29.
- Two old branches, `claude/click-label-sample` and `claude/cross-period-check`, stay as they are.
- Reddit posts, GoEmotions and Amazon Reviews are not used. MIND is not downloaded or used.
- Clickstream data gets no sentiment or interest labels.

## Where to look

| Question | File |
|---|---|
| Where does each number come from? | `README.md`, "Sources" |
| How were the numbers checked? | `samples/validation/README.md` |
| What are the known traps in Wikipedia data? | `WIKIPEDIA_DATA.md` |
| What happens in March 2027? | `BLIND_TEST_PLAN_2027_03.md` |
| What may we legally use? | `LICENCE_RISK_REGISTER.md` |
