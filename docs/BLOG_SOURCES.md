# Blog sources

Blog posts used for ideas in this repo. A blog is never the basis for a number. Each claim
below is taken from the source named, and is marked by how it was read.

Reading status:
- **Excerpt**: read from a search result excerpt, not the full page.
- **Full**: read in full.
- **Unverified**: no URL or no reading yet. Not to be cited until checked.

## 1. Netflix agentic workflow for observational causal inference (August 2026)

- **Used in**: `src/models/actor_critic.py`. The runnable sample is on the [`learning`](https://github.com/goradiam/sentiment-analysis-reddit-post/tree/learning) branch.
- **InfoQ news article**, 18 Aug 2026: https://www.infoq.com/news/2026/08/netflix-oci-agent/ (Excerpt).
  - Claim: Netflix open-sourced an agentic workflow for observational causal inference. An actor agent writes a spec and runs a templated notebook. A critic agent rates the output as `not_satisfactory`, `satisfactory_with_caveats` or `fully_satisfactory`.
  - Claim: the workflow was tested on a retention case study. The critic flagged early adopter bias and a failed placebo test.
- **Primary source, Netflix Tech Blog**, "A Human-Augmenting Agentic Workflow for Causal Inference", 8 Jun 2026: https://netflixtechblog.com/a-human-augmenting-agentic-workflow-for-causal-inference-4623f0a9c5af (Excerpt). Claim: the workflow is built for unconfounded observational causal inference and is designed for human inspection.
- **Code**: https://github.com/Netflix-Skunkworks/oci-agent (Excerpt). The repo's sample reuses the actor-critic idea only. It does not reuse the Netflix code.

## What this source does not cover

The Netflix workflow covers causal inference, not labelling. It does not give a label source for text or for Wikipedia data. Labelling decisions must cite a data source and its licence, not this blog.

## Excluded (no URL recorded)

Earlier blog searches also returned InfoQ articles on sentiment lexicons versus machine learning, a Greenplum sentiment post, a Spark Wikipedia edit-stream post, a BigQuery public-datasets post and a Meta SIDE post. Their URLs were not saved, so they are **Unverified** and are not cited here. They can be added after their URLs are found and checked.
