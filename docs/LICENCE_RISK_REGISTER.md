# Licence risk register

Last checked: 2026-12-28. This records what was read and the rule the project follows. It is not legal advice.

**Default rule:** if a licence is missing, unclear or disputed, follow the strictest plausible reading, and do not commit or publish the material.

| # | Item | Finding | Risk | Rule now | What would close it | Owner |
|---|---|---|---|---|---|---|
| 1 | This repository's own code | Public fork of `tanisha25/sentiment-analysis-reddit-post`. Neither repository has a licence. GitHub's terms allow viewing and forking on GitHub, but no wider reuse right is granted | **High** | Do not add a LICENSE file over upstream code, and do not reuse the code outside GitHub or in a product | The upstream author adds a licence or gives written permission | Repository owner |
| 2 | MIND dataset | Microsoft Research licence: non-commercial research only, no redistribution. The project is about Philips products, so the non-commercial condition is not self-evident | **High** | No download, training or results. Use the synthetic sample in `samples/click_labels/` | Written confirmation that the use is non-commercial research, and access granted to the owner's account | Repository owner |
| 3 | NRC lexicons | Free for non-commercial research only; no redistribution | **High** if used | Do not use | A paid NRC licence | Repository owner |
| 4 | AFINN | The author's README says ODbL 1.0. The later GitHub repository is Apache 2.0 | Medium if used | Treat as ODbL. Do not commit the list or a derived list | The author confirms the licence for AFINN-165 | Optional |
| 5 | SentiWordNet | CC BY-SA 4.0, stated in the file header | Medium if used | Attribute it, and keep derived lists under CC BY-SA 4.0 | Nothing further | - |
| 6 | Wikipedia article text | CC BY-SA 4.0 | Medium if used | No article text is committed. Attribute and share alike if that changes | Nothing further | - |
| 7 | Wikimedia analytics data (clickstream, pageviews, MediaWiki history) | CC0, stated on the Wikimedia download pages | Low | Free to use and publish. Cite the source and month | Nothing further | - |
| 8 | VADER, WordNet | MIT; Princeton licence | Low | Keep the notices. VADER is the first choice if a lexicon is needed | Nothing further | - |
| 9 | Python dependencies | Runtime packages listed in the requirements files are permissive (BSD, MIT, Apache 2.0, PSF). `pylint` is GPL and `pytest-html` is MPL; both are development tools that are not shipped | Low | Keep GPL packages out of the runtime requirements | Recheck when a dependency is added. Indirect dependencies were not checked | - |

No sentiment lexicon and no MIND data is used by the code or committed today, so items 2 to 5 are controls on future use, not current breaches.

## Personal data

The committed MediaWiki fixture (`tests/fixtures/mediawiki_history_2018_08_sample.tsv`) has no editor names, editor IDs, IP addresses or edit comments. Keep those columns empty in any new fixture: CC0 covers copyright, not privacy.

## Before adding a source

1. Read the licence from the owner's own page or from inside the download, not from a third-party summary.
2. Add a row here with the finding and the rule.
3. Keep restricted files in `data/mind/` or `data/lexicons/`, which git ignores.
