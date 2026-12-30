# Licence risk register

Last checked: 2026-12-28; row 14 added 2026-12-30. This records what was read and the rule the project follows. It is not legal advice.

**Default rule:** if a licence is missing, unclear or disputed, follow the strictest plausible reading, and do not commit or publish the material.

| # | Item | Finding | Risk | Rule now | What would close it | Owner |
|---|---|---|---|---|---|---|
| 1 | This repository's own code | Public fork of `tanisha25/sentiment-analysis-reddit-post`. Neither repository has a licence. GitHub's terms allow viewing and forking on GitHub, but no wider reuse right is granted | **High** | Do not add a LICENSE file over upstream code, and do not reuse the code outside GitHub or in a product | The upstream author adds a licence or gives written permission | Repository owner |
| 2 | MIND dataset | Microsoft Research licence: non-commercial research only, no redistribution. The project is about Philips products, so the non-commercial condition is not self-evident | **High** | No download, training or results. Use only the invented sample on the `click-labels` branch | Written confirmation that the use is non-commercial research, and access granted to the owner's account | Repository owner |
| 3 | NRC lexicons | Free for non-commercial research only; no redistribution | **High** if used | Do not use | A paid NRC licence | Repository owner |
| 4 | AFINN | The author's README says ODbL 1.0. The later GitHub repository is Apache 2.0 | Medium if used | Treat as ODbL. Do not commit the list or a derived list | The author confirms the licence for AFINN-165 | Optional |
| 5 | SentiWordNet | CC BY-SA 4.0, stated in the file header | Medium if used | Attribute it, and keep derived lists under CC BY-SA 4.0 | Nothing further | - |
| 6 | Wikipedia article text | CC BY-SA 4.0 | Medium if used | No article text is committed. Attribute and share alike if that changes | Nothing further | - |
| 7 | Wikimedia analytics data (clickstream, pageviews, MediaWiki history) | CC0, stated on the Wikimedia download pages | Low | Free to use and publish. Cite the source and month | Nothing further | - |
| 8 | VADER, WordNet | MIT; Princeton licence | Low | Keep the notices. VADER is used as the baseline to beat | Nothing further | - |
| 9 | Python dependencies | Runtime packages listed in the requirements files are permissive (BSD, MIT, Apache 2.0, PSF). `pylint` is GPL and `pytest-html` is MPL; both are development tools that are not shipped | Low | Keep GPL packages out of the runtime requirements | Recheck when a dependency is added. Indirect dependencies were not checked | - |
| 10 | Reddit posts | Reddit bans collecting posts, and training models on them, without its consent, including for non-commercial use. New public API requests closed on 31 October 2026 | **High** if used | Do not collect, scrape or train on Reddit content | Approval through Reddit for Researchers (university link and ethics review needed), or written consent | Repository owner |
| 11 | GoEmotions | Apache 2.0 on the repository, but the text is Reddit users' comments | **High** if used | Do not use. An old notebook on the `learning` branch loaded it; no comment text is saved there | Reddit's consent | Repository owner |
| 12 | DynaSent | CC BY 4.0, but built from Yelp review sentences. The authors cannot say whether Yelp's terms carry over | Medium if used | Non-commercial learning only. Attribute it, and do not commit the files | Yelp's agreement read, or Yelp confirms | Optional |
| 13 | Amazon Reviews 2023 | No licence; the maintainers say they cannot assign one | **High** if used | Do not use | A licence from the rights holders | - |
| 14 | Philips website, including press releases | [Terms of Use](https://www.philips.com/about/terms-of-use), updated July 2026, section 10: "All rights in the Content not expressly granted herein are reserved." Owner: Koninklijke Philips N.V. **Read in part only** on 2026-12-30: the text was extracted from the page's embedded data, so the status is unresolved. No clause on automated collection, AI training or storing copies was seen in what was extracted, which does not permit them | **High** if text is copied; Low for links | Link to pages and write notes in our own words. Do not copy, commit or collect release text | The whole terms read, and written consent from Philips for any copying | Repository owner |

The code uses VADER (item 8) through its Python package. No MIND, Reddit or other restricted data is used or committed today, so items 2 to 5 and 10 to 14 are controls on future use, not current breaches.

## Personal data

The committed MediaWiki fixture (`tests/fixtures/mediawiki_history_2018_08_sample.tsv`) has no editor names, editor IDs, IP addresses or edit comments. Keep those columns empty in any new fixture: CC0 covers copyright, not privacy.

## Before adding a source

1. Read the licence from the owner's own page or from inside the download, not from a third-party summary.
2. Add a row here with the finding and the rule.
3. Keep restricted files in `data/mind/` or `data/lexicons/`, which git ignores.
