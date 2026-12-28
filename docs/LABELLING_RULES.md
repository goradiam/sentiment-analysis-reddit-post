# Labelling rules for the product comment test set

Status: **DRAFT.** Try the rules on the first 30 comments, fix what is unclear, then freeze them before labelling the rest.

**Goal:** 300 short product comments with reliable labels, about 100 each of positive, neutral and negative, to test the sentiment model once. Expect to collect about 350, because mixed and unclear comments do not count towards the 300.

## The question to answer

> **How does the writer feel about the product or service in this comment?**

Judge only what is written. Do not guess what happened, and do not use your own opinion of the product.

| Label | Use it when | Example |
|---|---|---|
| `positive` | The writer is clearly pleased | "Best shaver I've owned." |
| `negative` | The writer is clearly displeased, or reports a problem | "It stopped charging after a week." |
| `neutral` | No feeling either way: questions, facts, plans | "Does this fit the older model?" |
| `mixed` | Clear praise **and** clear criticism, with neither winning | "Great coffee, but a pain to clean." |
| `unclear` | You cannot tell, even after reading it twice | "Well, that was something." |

## Hard cases

| Case | Rule | Example | Label |
|---|---|---|---|
| Plain question | Neutral | "Where can I buy filters?" | `neutral` |
| Question that contains a complaint | Label the complaint | "Why does it leak every morning?" | `negative` |
| Problem stated as a fact, with no emotion | Negative. A fault is a complaint | "The handle came off." | `negative` |
| Good result stated as a fact | Positive | "Still works after six years." | `positive` |
| Not + good word | Read the whole phrase | "Not easy to clean." | `negative` |
| Not + bad word | Read the whole phrase | "No complaints so far." | `positive` |
| Sarcasm that is obvious | Label what is meant | "Great, another one that died." | `negative` |
| Sarcasm that is only possible | Take the words as written | "Lovely colour." | `positive` |
| One side clearly wins | Label the winner | "Slow delivery, but I absolutely love it." | `positive` |
| Lukewarm | Neutral | "It's okay. Does the job." | `neutral` |
| Compares two products | Feeling about the one the comment is mainly about | "Much quieter than my old one." | `positive` |
| Request for a feature | Neutral, unless annoyance is clear | "A longer cable would be handy." | `neutral` |
| Problem that was solved | How the writer feels at the end | "Support fixed it the same day, very happy." | `positive` |
| Feeling about something else | Neutral | "Awful weather, so I'm ordering a heater." | `neutral` |

**Ties:** choosing between a feeling and neutral? Ask: "Would the maker see this as good news, bad news, or neither?"

## Steps

| Step | Who | What |
|---|---|---|
| 1. Write | At least 10 writers, at most 35 comments each | Fill in `comments_template.csv` |
| 2. Pilot | Two labellers | Label the same 30 comments **without seeing each other's labels** |
| 3. Check | Project owner | Run the checker. If agreement (kappa) is below 0.70, discuss the differences, fix these rules, and pilot 30 different comments |
| 4. Freeze | Project owner | Mark this file as frozen, with the date |
| 5. Label | Two labellers | Label every comment, still separately |
| 6. Settle | A third person | Decides only where the two differ. If all three differ, use `unclear` |
| 7. Lock | Project owner | Nobody trains on, tunes on or looks through the set before the one test run |

- **Nobody labels a comment they wrote.**
- Labellers should not know what kind of comment a writer was asked for.
- Do not use AI to write or label the comments. The set would then measure how well the model reads AI text.
- Kappa measures agreement beyond luck: 0 is luck, and 1 is perfect. The 0.70 limit is a judgement call. DynaSent reports 0.67 to 0.68 on its harder round 2, with a similar measure.

**Scoring:** the main score uses only comments whose final label is positive, neutral or negative. Results on `mixed` are reported separately, and `unclear` is dropped, with the count stated.

## Instructions for writers

> Please write short comments, as you would post them online, about household or personal care products you have really used, of any brand. Usually one to three sentences.
>
> - Write about one third happy, one third unhappy, and one third with no strong feeling, such as questions.
> - Write naturally. Slang and typos are welcome.
> - Do not copy from anywhere, and do not use AI.
> - Leave out names, usernames, email addresses, phone numbers, order numbers and health details about yourself or anyone else.

## Permission from writers

Get this in writing before using any comment. **Draft wording. Have it checked by your university or a suitable adviser before you use it.**

> I am 18 or over. I wrote these comments myself. I allow the project to use them to test and train sentiment models, and to publish them **[without my name / not at all]**. Taking part is voluntary. I can ask for my comments to be removed until **[date]**. After publication, copies made by others cannot be recalled.

- Keep signed permissions and the list linking names to writer codes **outside this repository**, which is public.
- Files with real comments go in `data/labelling/private/`, which git ignores. Publish them only if every writer agreed.
- If you are at a university, ask whether this needs ethics approval **before** you start.

## Files

| File | Purpose |
|---|---|
| `data/labelling/comments_template.csv` | One row per comment |
| `data/labelling/labels_template.csv` | One file per labeller |

Columns in the comments file: `comment_id` (c001, c002, ...), `writer` (a code such as w01, never a name), `product_type`, `text`, `permission` (`yes` once signed). In the labels file: `comment_id`, `labeller` (a code such as w01, using the same code if the person also wrote comments), `label`, `note` (optional).

Check the files with:

```text
python -m src.data.labelling --comments data/labelling/private/comments.csv --labels data/labelling/private/labels_a.csv data/labelling/private/labels_b.csv
```

It reports missing permission, duplicates, possible personal details, writers with too many comments, people labelling their own comments, the agreement between the two labellers, and which comments need a third person. It catches obvious email addresses, phone numbers and usernames only, so read the comments too.

## The 24 invented example posts

These rules differ from the labels in `tests/fixtures/made_up_posts.csv`. Five posts marked neutral there (005, 008, 016, 018 and 022) would be `mixed` here. They have not been changed, because the tests, the `learning` branch and the published review rely on them.
