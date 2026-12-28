# Where could real sentiment data come from?

Checked 2026-12-28 by reading each owner's own pages, except where marked. Nothing was downloaded or collected. This is not legal advice.

## Short answer

1. **Do not collect Reddit posts for this project.** Reddit bans training models on its content without permission, and new requests for public API access closed on 31 October 2026.
2. **No ready-made dataset fits fully.** None found is about household products, labelled positive, neutral and negative by people, and free of doubts about where the text came from.
3. **Recommended:** write and label our own small test set, and use DynaSent for training, but only for non-commercial learning.

## Reddit's rules

| Question | What Reddit says | Source |
|---|---|---|
| Can I train a model on Reddit posts? | "No. You may not use content on Reddit as an input for any model training without explicit consent from Reddit" | [Reddit Help](https://support.reddithelp.com/hc/en-us/articles/14945211791892-Developer-Platform-Accessing-Reddit-Data) |
| Does that include small or non-commercial projects? | Yes. The ban on scraping and on training models covers "commercial and non-commercial" use | [Responsible Builder Policy](https://support.reddithelp.com/hc/en-us/articles/42728983564564-Responsible-Builder-Policy), updated 16 December 2026 |
| Can Reddit's API terms give me that right? | Not by themselves. Users own their posts, and training needs "the express permission of rightsholders" | [Data API Terms](https://redditinc.com/policies/data-api-terms), section 2.4 |
| Can I scrape the site instead? | No. Collecting data by any means needs permission in the terms or a signed agreement | [User Agreement](https://redditinc.com/policies/user-agreement), section 7 |
| Can I still apply for the API? | No. New requests closed on 31 October 2026, and remaining public access ends in March 2027 | [Reddit changelog](https://support.reddithelp.com/hc/en-us/articles/54353370049684-Changelog-October-8-2026) |
| Can I do research? | Only through Reddit for Researchers | [Program page](https://support.reddithelp.com/hc/en-us/articles/49381918834964) |

**Reddit for Researchers** is the one official route. It is free, but it needs all of these:

- a link to an accredited university, and an application from the university email address
- a proposal that names the subreddits
- ethics approval or an exemption letter
- a sponsor, such as a faculty adviser

Access lasts up to a year, is non-commercial, and the data and anything derived from it must be deleted at the end. The general rules on model training still need checking with Reddit in the application.

## Ready-made datasets

| Dataset | Text and size | Labels | Stated licence | Problem | Verdict |
|---|---|---|---|---|---|
| **DynaSent, round 2** | About 13,000 training sentences with one of the three labels, written by paid workers | Positive, neutral, negative; five people each | CC BY 4.0 | Most were written from Yelp review sentences. The authors say they cannot judge whether Yelp's terms carry over. Yelp describes its dataset as for educational use | **Best for training**, non-commercial learning only |
| DynaSent, round 1 | About 80,000 real Yelp sentences | Same | CC BY 4.0 | The text is Yelp's reviewers' own | Second choice |
| SemEval tweets (in TweetEval) | Tweets on people, products and events | Positive, neutral, negative | CC BY 3.0, stated by an organiser in a [2015 forum post](https://groups.google.com/g/semevaltweet/c/k5DDcvVb_Vo/m/zEOdECFyBQAJ) | The tweets belong to their authors, and X's terms were not checked | Possible later |
| UCI Sentiment Labelled Sentences | 3,000 sentences from Amazon, IMDb and Yelp | Positive and negative only | CC BY 4.0 | No neutral class. Chosen to be clear-cut, so it is too easy. Same doubt about source sites | Extra check only |
| GoEmotions | 58,000 Reddit comments | 27 emotions and neutral, not sentiment | Apache 2.0 on the repository | It is Reddit users' text, and Reddit now bans training without consent | Avoid |
| Amazon Reviews 2023 | Hundreds of millions of reviews, including household products | Star ratings, not sentiment labels | None. The maintainers say they are "not in a position to assign a license" | No clear right to use it | Avoid |
| Twitter US Airline Sentiment | About 14,600 tweets | Positive, neutral, negative | CC BY-NC-SA 4.0 | Non-commercial, and about airlines | Avoid |
| Financial PhraseBank | 4,840 news sentences | Positive, neutral, negative | CC BY-NC-SA 3.0 | Non-commercial, and about finance | Avoid |

A CC BY label covers what the dataset's makers own. It may not cover text that other people wrote, which is why most rows carry a doubt.

## Recommended plan

| Step | What | Why |
|---|---|---|
| 1 | Write labelling rules for mixed posts, questions and sarcasm ([draft](LABELLING_RULES.md)) | Labels are only useful if two people would agree on them |
| 2 | Build a test set of **300 short product comments**, about 100 per class, written by several people who agree in writing to their use | Clear rights, and it is about our products. It measures accuracy to about 5 points either way |
| 3 | Have a second person label at least 100 of them without seeing the first labels | Shows how reliable the labels are |
| 4 | Train on DynaSent round 2, kept outside the repository | Far more examples than 24 |
| 5 | Score it once on the 300 comments, against VADER | An honest answer on whether training helps |

**Limits of this plan:** comments written on request are tidier than real posts, so the score would still not be proof for real Reddit posts. The writers should not also be the only labellers. AI-written comments should not be used in the test set, because they would measure how well the model reads AI text.

If you are at a university, apply to Reddit for Researchers in parallel. It is the only way found to test on real Reddit posts.

## Effect on this project

- The 24 example posts are invented and now used only in tests, and the code does not call Reddit, so nothing here breaks the rules above.
- `scratchpad2.ipynb`, now only on the `learning` branch, loaded GoEmotions from Hugging Face. Its saved outputs hold only counts, charts and invented examples, not real comments. Do not rerun that cell.
- The project should be described as sentiment on **product comments**, not as a Reddit monitoring tool, until Reddit data is allowed.

## Not checked

- X's current terms, and the full Yelp dataset agreement.
- Copyright exceptions for research or text mining, which differ by country.
- Whether Reddit for Researchers allows training a small classifier.
- Dataset sizes and licences come from the owners' pages and papers. No files were opened.
