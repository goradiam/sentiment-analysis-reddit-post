# Published methods for counting Wikipedia edits and page creations by topic

Scope: how published studies and tools handle renames, deletions and recreations, redirects, bots, reverts and normalisation. Constraints followed: public sources only; no monthly dump downloaded or analysed; no March 2026 data used.

Reading status legend: **[full-ext]** = read as machine extract of the full text (Parallel Search extract, mostly excerpts); **[snippet]** = search snippet only; **[summary]** = WebFetch summary by a model, not verified verbatim.
Finding labels: **S** = directly stated in source; **I** = inferred by me from the source; **U** = unknown / not found.

Limitation: the Parallel Search quota was hit once, and one PDF fetch returned binary. The Wiley Scholar Gateway was not tried (the sign-in was not started). Roughly 13 tool calls were used. Coverage is therefore thin for the page-view literature and for deleted-page handling.

---

## 1. Renamed articles and moves

### Takeaway
The sources reviewed do not follow a single rule. The MediaWiki history dumps keep page_id stable across moves and store historical and current titles separately, so a count can be tied to the page rather than to a title. Page-view studies instead collect all titles that redirect to a target and sum them. Neither approach is validated against the other in the sources read.

### Cited findings
- The MediaWiki history dump schema has page_id ("id of the page"), page_title_historical and page_title (current), and a `move` event type ("Changing a page's title"). S. [summary: https://wikitech.wikimedia.org/wiki/Data_Platform/Data_Lake/Edits/MediaWiki_history_dumps]
- A mailing-list thread cited in a search result says a moved page keeps its page_id, and that there is no proper log of redirect changes, only whether a page is a redirect now. S for the mailing-list claim, but I did not read the thread itself. [snippet: https://wikitech.wikimedia.org/wiki/Data_Platform/Data_Lake/Edits/MediaWiki_history_dumps and the thread linked from search results]
- Between News and History (Journal of Computational Social Science, 2023): "Collect all article names in the networks, with all redirects", and page views are summed over each article's redirect group using a mapping from the API. S. [full-ext: https://arxiv.org/pdf/2211.07616]. The same paper notes that "Redirects are already resolved in the clickstream dataset (though pages may change in name over time e.g. 'Meghan Markle' to 'Meghan, Duchess of Sussex')" and that page-view data are unresolved. S. [full-ext: https://arxiv.org/pdf/2211.07616]
- Generous et al. 2014 (PLOS Comp Bio, "Global Disease Monitoring and Forecasting with Wikipedia") left redirects unsummed. The stated reason is that mapping redirects to targets is non-trivial because the mapping changes over time. One reversed-redirect case (Dengue fever, Thai) is cited as support. Summing the two URLs' series manually improved nowcast r² from 0.55 to 0.65 in a discussion note. S [snippet: search result on https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1003892]; I did not read the full text, so the r² figures are unverified.
- Nature Sci Rep 2015 ("The production of information in the attention economy") states that "Neighbors were found by looking at the 'pagelinks' table, after resolving redirects." It also says that page creation was checked from the earliest revision timestamp, which is "not always accurate since Wikipedia pages can be merged, migrated, have their edit history fully or partially deleted, or even lost". S. [full-ext: https://www.nature.com/articles/srep09452]

### Inferences
- Following page_id is the only option that survives a rename without a title list, but it fails for merges and restores (the dump notes page_first_edit_timestamp can precede page creation after restore or merge). I (from [summary] of wikitech).
- For a keyword count, using the title at a fixed time (for example, the title at the start of the window) without redirect resolution will miss renamed articles. I.

### Gaps
- No source found that counts a keyword topic with page_id tracking and reports the match rate. U.
- The mailing-list thread on redirect history was not read. U.

---

## 2. Deleted and recreated articles

### Takeaway
The sources found are about the mechanics of deletion, not about counting. Deleted revisions move to an archive table and are not in the public history. Published studies that use the creation date infer creation rather than read it from a deletion log, and they test for prior traffic or content to exclude recreated pages.

### Cited findings
- Nature Sci Rep 2015 used a 50-week exclusion window: a page was counted as newly created only if it had at most 5% (420) non-null hourly observations in the window before its earliest revision timestamp. They say the stricter rule "produced too many false negatives" because links to missing entries are common. S [full-ext: https://www.nature.com/articles/srep09452]
- The MediaWiki history dump schema has page_is_deleted ("Whether the page is rebuilt from a delete event") and revision_is_deleted_by_page_deletion, with delete and restore event types. S [summary: https://wikitech.wikimedia.org/wiki/Data_Platform/Data_Lake/Edits/MediaWiki_history_dumps]
- WikiHist.html (arXiv 2001.10256) states that the wikitext dump includes only pages that still existed when the dump was made, not pages deleted earlier. It also says that a template deleted and recreated loses its earlier history. S [snippet: search result arXiv 2001.10256; not read in full]
- Gelley (arXiv 1305.5267) built a dataset of deleted articles and a matched set of kept articles. Deleted articles were less likely to have section headers or references. S [snippet only]. It does not address recreation.

### Inferences
- A keyword count of "articles created" should use the first-revision timestamp of the current page_id, and should count deleted-and-recreated pages only if the deletion events are kept. I.
- The 2015 exclusion rule is an ad hoc threshold, validated only by eyeballing false negatives. I.

### Gaps
- Whether any study counts revisions from deleted pages, using the delete/restore events, was not found. U.
- Validation of the 5% threshold was not found. U.

---

## 3. Redirects

### Takeaway
Redirects are handled in two ways: (a) resolve them to a target and sum (Between News and History, Nature Sci Rep 2015 neighbour lists) or (b) leave them unsummed because the mapping is time-varying (Generous et al. 2014). Current dump schemas flag only whether a page is a redirect now.

### Cited findings
- Between News and History: "In fact, it has been estimated up to 55% of the articles in the main namespace of Wikipedia are 'redirects'." Redirects must be resolved to avoid duplicating identical articles. S [full-ext: https://arxiv.org/pdf/2211.07616]. The 55% figure is cited by them to an earlier source and I did not verify it. Treat as a secondary figure.
- MediaWiki history dump: page_is_redirect reflects "whether the page is currently a redirect", not the historical state. S [summary: wikitech history dumps page]. The reduced dataset uses other_tags; the full schema uses revision_tags. S [summary].
- Redirect resolution is done with the Wikimedia API ("Wikimedia API calls for redirects were used to create a mapping") in Between News and History. S [full-ext].
- Nature Sci Rep 2015 resolves redirects before computing link neighbours. S [full-ext].

### Inferences
- For a title-based keyword count, redirects matter because a keyword may match a redirect title (for example, an abbreviation) while the content is on the target. Resolving to page_id avoids double counting. I.
- Because the current redirect flag is not historical, a page that was once a redirect and is now an article will be treated as an article. I.

### Gaps
- No study found that quantifies the share of matches lost or doubled when redirects are excluded. U.

---

## 4. Bot edits

### Takeaway
Published work identifies bots from account names and from bot-group membership or status lists. The MediaWiki history dumps carry bot-group fields, but the dump schema does not say how bot status is set. The typical share removed is not established in the sources read.

### Cited findings
- Tsvetkova et al. 2016 ("Even Good Bots Fight", arXiv 1609.04285) identified bots from account names containing variants of "bot", plus accounts with active bot status on the Bots/Status page. They got 6,627 suspected bots, checked each User page for a link to an owner, and kept 1,549 confirmed bots. S [full-ext: https://arxiv.org/pdf/1609.04285]
- The same paper describes the data as all edits in 13 language editions, 2001–2010, and says bots reverted each other to a larger extent than humans did. S [full-ext].
- Tsvetkova et al. also label a human editor as a vandal "if they had all their edits reverted by others." S [full-ext]. This is a rule for labelling vandals, not bots.
- The Nature Sci Rep 2015 study used "a recent list of all known bots to discard automatically-generated pages." S [full-ext: https://www.nature.com/articles/srep09452]
- Search-snippet claim: a study of the main namespace found about 15% of non-minor edits were made by bots, over a 32-day window. Not verified against the source. [snippet]
- Search-snippet claim: in some language editions up to 8% of bot edits are reverted by humans and about 2% by other bots. Not verified. [snippet]
- The Pageviews API separates user, spider and automated traffic, and the public dataset filters out spiders and bots "as Wikimedia can detect". Filtering is imperfect: a Brazil surge in May–June 2025 was first counted as human and later reclassified. S [snippet: https://meta.wikimedia.org/wiki/Research:Page_view and related search results]

### Inferences
- Name-based bot detection with a bot-status list is the common research practice, and it misses unregistered bots and assisted tools (AutoWikiBrowser, Twinkle). I.
- A bot-share number depends on period, namespace and definition, so no single share can be cited as typical. I (search result also says so).

### Gaps
- A reliable, dated share of edits by bots in the main namespace for a recent period was not found. U.
- How the dump's bot fields are populated was not found in the summary. U.

---

## 5. Reverts

### Takeaway
Reverts are detected either by content hash (identity reverts) or from edit-text comments. Hash-based detection misses partial reverts. Controversy studies use mutual reverts between pairs of editors as the central signal, and use the lower of the two editors' edit counts as a weight.

### Cited findings
- Yasseri, Sumi, Rung, Kornai and Kertész (2012, PLoS ONE "Dynamics of conflicts in Wikipedia", arXiv 1202.3643): "To detect reverts we calculated the MD5 hash for each revision, and reverts were identified by comparing the hash." S [full-ext: https://arxiv.org/pdf/1202.3643v2]
- The same paper defines the controversy measure M from mutual reverts: for each pair of editors, add min(N_d, N_r), where N_r and N_d are the edit counts of the reverting and reverted editors. Self-reverts are excluded. The final M multiplies by E and drops pairs that only conflict with each other (the "censuring" step). S [full-ext]
- In the same paper, M > 1000 marks "disputed" articles; about 12k articles pass this cut, and under 100 pass M > 10^6. The threshold was "selected according to" a diagram of agreement with human judgement (Figure 2). S [full-ext]
- The 2012 paper says mutual reverts gave "a better characterization of controversiality than that of all edits or all reverts". S [full-ext]. It also notes that the raw count of edits, reverts and tags were compared, and that tags and deleted-word counts (Brandes et al.; Vuong et al.) were used by others. S [full-ext: Sumi et al. 2011, arXiv 1107.3689]
- Sumi et al. 2011 (arXiv 1107.3689): the method was seeded from 40 manually selected articles (20 controversial, 20 not). The count was reverts detected in the text and in comments. S [full-ext]
- 2026 study of revert dynamics during the 2024 US election (Humanities and Social Sciences Communications, s41599-026-06810-2): uses the revision_is_identity_reverted flag from the history dumps. Notes that the flag only identifies reverts that restore an exact earlier state, so partial reverts are missed. S [full-ext excerpt]. Published 2026-05-13. Its data are from 2024, not March 2026; I did not check its date range beyond that.
- Tsvetkova et al. 2016: the dump lets one know "whether the edit was a revert and, if so, which previous edit was reverted". S [full-ext]

### Inferences
- A keyword count should decide whether reverted edits count. The literature mostly keeps all edits for attention measures and uses reverts only for conflict measures. I (from the Yasseri and Sumi papers, which use reverts as the signal, and the attention papers, which count raw page views and creations).
- The MD5 approach and the dump flag both miss partial reverts. I.

### Gaps
- No attention-count study was found that removes reverted edits before counting. U.
- Whether the Yasseri M threshold transfers to other language editions was not checked. U.

---

## 6. Normalisation

### Takeaway
The sources use per-topic relative measures rather than raw totals. Lewoniewski et al. normalise each article's popularity against the maximum in its other language editions. Yasseri et al. use the rank of each editor (edit count) inside the conflict measure. The literature found does not show normalisation by total edits per month, but the Tsvetkova paper notes that raw bot counts need normalising by activity.

### Cited findings
- Lewoniewski, Węcel and Abramowicz (Informatics 2017): popularity is normalised against the maximum value that the same topic's articles reach in other language versions. The score averages normalised total page views and normalised median daily visits. S [snippet: search result on Lewoniewski 2017 Informatics and mirrors; not read in full]
- Lewoniewski et al. say "popularity of the articles was correlated with its number of edits" for some language editions, and that more popular articles may be updated more often. S [snippet]. How edits enter their score was not confirmed. U.
- Tsvetkova et al. 2016: bots are more active editors, so "the higher number of bot-bot reverts does not mean that bots fight more than humans. Raw counts therefore need normalizing by activity." Inference from the snippet: the authors state the principle; the exact normalisation was not read. S/I [snippet: arXiv 1609.04285, earlier search summary]
- Yasseri et al. 2012: the conflict measure is "based on the rank (total edit number within an article) of editors". S [full-ext]

### Inferences
- Per-article normalisation (for example, per total edits to the article, or per page-view-weighted count) is the usual approach. Per total edits in all of Wikipedia is not used in the sources read. I.
- Per active editor normalisation is implied by the Yasseri editor-rank weighting. I.

### Gaps
- A published justification for normalising keyword counts by total monthly edits was not found. U.
- The namespace-level normalisation practice was not found. U.

---

## 7. Validation

### Takeaway
Validation found is against human judgement (Yasseri et al. 2012; Sumi et al. 2011) and, for attention, against page-view or Current Events data (Between News and History; Nature Sci Rep 2015 uses traffic to neighbours). No source found compares an edit-based count with the Wikipedia API or with page-view data for the same articles.

### Cited findings
- Yasseri et al. 2012 validate the controversy measure against a manually labelled sample: "The percentage of true positives in detection of controversial articles compared to human judgment at different values of M." S [full-ext]
- Sumi et al. 2011: "Table III compares the various methods for precision in the top 30 for each language". The authors say recall "is much harder to measure". S [full-ext: https://arxiv.org/pdf/1107.3689]
- Nature Sci Rep 2015 uses a random baseline sample of pages created before 2012 and a time-shifted comparison to check that the creation effect is not an artefact. S [full-ext]
- Generous et al. 2014 compare the redirect-summed and unsummed series (the r² note above). S [snippet]
- Tsvetkova et al. 2016 do not validate the bot list against an external source; the list was checked against User pages. S [full-ext]

### Inferences
- Validation against the API (current title, redirect target, page exists) or against page views is possible but was not used in any source found. I.

### Gaps
- No paper found validates a keyword-based edit count against page views or the API. U.

---

## Recommended checks for the Wikipedia keyword count (inferred from the above)

1. Track articles by page_id, not by title; record both historical and current titles. (Dump schema S; I.)
2. Resolve redirects to target page_id before counting, and report the share of matches that were redirects. (Between News and History S; Generous et al. shows the unresolved alternative is defensible but untested for this use. I.)
3. Use the first-revision timestamp for creation, and test against a random baseline. (Nature Sci Rep 2015 S.)
4. Exclude bots by a list of bot-group accounts plus name-based checks, and report the share removed. (Tsvetkova 2016 S; share unknown U.)
5. For a conflict or controversy signal only, use identity reverts; for an attention count, keep reverted edits and report the revert share. (Yasseri 2012 S; I.)
6. Normalise per article or per topic, not per total edits, unless justified; report the denominator. (Lewoniewski S; I.)
7. Validate against a hand-labelled sample (Yasseri 2012; Sumi 2011 method) and, if possible, against page views. (S; I.)

## Sources read (summary)

- https://arxiv.org/pdf/1202.3643v2 — Yasseri et al. 2012, Dynamics of conflicts in Wikipedia [full-ext, excerpts]
- https://arxiv.org/pdf/1107.3689 — Sumi et al. 2011, Edit wars in Wikipedia [full-ext, excerpts]
- https://arxiv.org/pdf/2211.07616 — Between News and History, 2023 [full-ext, excerpts]
- https://www.nature.com/articles/srep09452 — The production of information in the attention economy, 2015 [full-ext, excerpts]
- https://arxiv.org/pdf/1609.04285 — Even Good Bots Fight, 2016 [full-ext, excerpts]
- https://www.nature.com/articles/s41599-026-06810-2 — Revert dynamics during the 2024 US election, 2026 [full-ext, excerpts]
- https://wikitech.wikimedia.org/wiki/Data_Platform/Data_Lake/Edits/MediaWiki_history_dumps — schema [summary, WebFetch]
- https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1003892 — Generous et al. 2014 [snippet only]
- Lewoniewski et al. 2017 Informatics, https://www.mdpi.com/2073-431X/8/3/60 (listed; cited via search snippet, not read in full)
- https://arxiv.org/pdf/2001.10256 — WikiHist.html [snippet only]
- https://arxiv.org/pdf/1305.5267 — Gelley, Investigating Deletion in Wikipedia [snippet only]
- https://meta.wikimedia.org/wiki/Research:Page_view — pageview classes [snippet only]

Not read: the Generous et al. full text (WebFetch returned a binary PDF); the mailing-list thread on redirect history; any Wikimedia Research Showcase material; any Edit Stream paper; any dataset-based controversy study after 2016 beyond the 2026 paper.
