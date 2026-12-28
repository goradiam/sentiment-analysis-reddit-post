# Wikipedia ideas we found but have not used

> Work on this list has started. See `WIKIPEDIA_METHODS_PLAN.md`.

Listed 2026-12-28 from this project's own notes and searches. No new sources were read for this list.

**How each was read:** *Extract* = long excerpts of the paper. *Snippet* = only a short search excerpt or abstract. **Nothing here was read in full, so read the source before building on it.**

## Worth trying, best first

| # | Idea | Source | What our pipeline does now | What it would add | Effort |
|---|---|---|---|---|---|
| 1 | Add up views over **all redirects** to an article | [Between News and History](https://arxiv.org/pdf/2211.07616), 2023 (extract); [Generous et al.](https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1003892), 2014 (snippet) | Adds only the old and new titles listed by hand | Catches missed views. In one example in Generous et al., the fit improved from 0.55 to 0.65 | Small |
| 2 | Compare each topic with its **neighbouring articles** | [Emerging trends with context networks](https://journals.plos.org/plosone/article?id=10.1371%2Fjournal.pone.0141892), 2015 (snippet) | Compares with all of English Wikipedia | Shows whether Philips is falling, or its whole field is | Medium. The clickstream reader already exists |
| 3 | Count **distinct human editors**, and leave out **bots and reverted edits** | [Even Good Bots Fight](https://arxiv.org/pdf/1609.04285), 2016 (extract); [2024 US election reverts](https://www.nature.com/articles/s41599-026-06810-2), 2026 (extract) | Counts every edit | A cleaner edit count. The history dump has the fields | Medium. Needs the monthly dumps again |
| 4 | Views **by country** | [Climate change interest in 213 countries](https://dl.acm.org/doi/10.1145/3614419.3644007), 2024 (snippet) | Used once by hand to explain peaks | Shows where interest comes from | Medium. Noise is added on purpose, so small topics are unreliable |
| 5 | A **dispute score** from editors undoing each other | [Dynamics of conflicts](https://arxiv.org/pdf/1202.3643v2), 2012 (extract) | Nothing | Flags disputed articles. It shows arguments between editors, **not** public opinion | Large |

Ideas 1 and 3 change how things are counted. The blind test is finished and its rules are frozen, so any new version must be reported separately, never as a replacement for that result.

## Found, but not a good fit

| Source | Why not |
|---|---|
| [Sentiment of Wikipedia articles about companies](https://link.springer.com/chapter/10.1007/978-3-031-94193-1_8), 2025 (snippet) | Articles are meant to be neutral, so their tone is not what the public feels |
| [Wikipedia use before stock market moves](https://www.nature.com/articles/srep01801), 2013 (snippet) | About predicting markets, which is not our goal |
| [Wikipedia Talk Corpus (Detox)](https://meta.wikimedia.org/wiki/Research:Detox/Data_Release) | Labels attacks and toxicity between editors, not feelings about products |
| [Edit wars in Wikipedia](https://arxiv.org/pdf/1107.3689), 2011 (extract) | An earlier version of idea 5 |

## Blogs

| Blog | Status |
|---|---|
| [Netflix's actor-critic workflow](https://www.infoq.com/news/2026/08/netflix-oci-agent/) | **Used** for the model quality checks (`docs/BLOG_SOURCES.md`) |
| [BigQuery public datasets](https://www.infoq.com/news/2017/01/Google-BigQuery-Public-Datasets), InfoQ 2017 | **Lead:** it mentions GDELT, a world news event dataset that could help explain peaks. Its licence and access are not checked |
| [Exploring Wikipedia with Apache Spark](https://www.infoq.com/presentations/wikipedia-apache-spark), InfoQ 2016 | Not needed. Our files are read one line at a time on one computer |
| [Expedia's streaming clickstream queries](https://www.infoq.com/news/2023/12/expedia-websockets-kafka-query), InfoQ 2023 | Not needed. Our data is monthly |
| [Meta's citation checker (SIDE)](https://www.infoq.com/news/2022/07/meta-wikipedia-new-AI-model), InfoQ 2022 | Checks whether citations support the text, which is a different problem |
| [Sentiment: word lists or machine learning](https://www.infoq.com/articles/sentiment-analysis-whats-with-the-tone), InfoQ 2018 | Already covered by the word-list baseline |

## Claude skills and plugins

These help with **how we work**. None would run inside the pipeline. Descriptions are from their own listings, and none has been tried here.

| Tool | Possible use |
|---|---|
| `planted-truth-notebook-testing` skill | Plant a known jump in made-up view data and check that our method finds it |
| `source-reading-ladder` and `evidence-recorder` skills | Read the papers above properly, and record how each was read |
| `verify-data-source-before-coding` skill | Test new data addresses before writing code for them |
| `data-sharing-licence-check` skill | Check GDELT or any other new source |
| `dataviz` skill | Improve the trend charts |
| Quartr plugin | Dates of Philips announcements and results, to explain peaks |
| PubMed plugin | Medical papers on the Respironics recall and sleep apnea |
| Lacuna plugin | Find newer machine-learning papers on Wikipedia data |

Skills for Indian markets, currency and petroleum data do not apply here.

## Suggested order

1. **Redirects** (idea 1): cheap, and it checks whether our current numbers miss views.
2. **Planted-jump test**: shows how large a change the method can detect.
3. **Neighbouring articles** (idea 2): the most useful new view for the dashboard.
