# Independent critique of the weak-points list for MediaWiki keyword revision-create counts

Scope: method and literature only. No dump file was downloaded or analysed, and no March 2026 data was used. Sources were read through search-result summaries and snippets; none was read in full (the one WebFetch attempt failed on a parameter error, so the MediaWiki XML schema, including whether the dump marks deleted or redirect pages per revision, is unverified). Each source below is marked with how it was read.

## Bottom line

- The list is the right list. It misses at least four items that matter as much as A to E: the current-snapshot treatment of redirect status and namespace, the drift of title identity (moved-away and draft-moved pages), the conflation of editing activity with attention and with sentiment, and the common-mode denominator shock from mass creation and bots.
- The largest concerns for a cross-month relative measure are D (survivorship from the current deleted flag), E (title identity), the unmentioned use of current namespace and redirect status, and the denominator's trend and shock behaviour. A is real but smaller than D.
- The selection rule is a partial fix for A. It creates new false-positive risk under E and an under-count for pages that moved away from a keyword title and then kept being edited.
- The counts measure editing activity on keyword titles. They do not measure reader attention or sentiment. The literature supports this distinction, and it is the most important point for the stated use.

## Assessment of listed weak points

**A. Delete and recreate. Minor-to-moderate concern.**
Counting by current page ID misses months before a recreation, and the title rule recovers the same-month cases. It does not recover months of pages that were deleted and not recreated, because those are dropped by the deleted flag (see D). The fix is correct in direction but only partial. Recreations after a deletion are usually of low-attention topics, so the missed months are not random.

**B. Redirects. Strong concern as stated, but the fix is simple.**
A redirect save is a page-level event, not article content. Counting it under the title inflates months with moves and merges, and it inflates them in a way that tracks editorial reorganisation, not interest. Two points the list does not make: (i) numerator and denominator must treat redirects the same way (if the denominator includes redirect revision creates and the numerator excludes them, the ratio is biased by the redirect share of ns0 edits, which moves over time); (ii) the non-redirect test is a current snapshot, so an article that was merged into another page and turned into a redirect is excluded from every earlier month, including months when it was a real article. Recommendation: drop redirect revisions from both sides and report the redirect series separately only as a robustness check.

**C. Moves. Minor concern for most keywords, strong for renamed or drifting titles.**
Matching on source title only means a page that moved into a keyword title is absent for its earlier life under that title, and the move-out case is handled by the title's history only. The keyword's counts then jump when a page moves in or out, which is a change of definition, not of attention. The example of Ventilator and Mechanical_ventilation in the terms file is exactly the case where this matters. Note also that a move leaves a redirect at the source title; that redirect edit is item B.

**D. Deleted flag as a current snapshot. Strong concern.**
This is the biggest single problem for a time series. Any page deleted at any time before the dump is dropped for every month, including the months when it was live, edited and a real attention object. The exclusion set is fixed across months, so it is a level bias for early months. The bias is also selective: pages that get deleted are low-attention or short-lived, so the omitted revision creates are concentrated in the same topics and periods where the attention signal is weakest. Two further checks: (i) confirm that one dump snapshot is used for all months; if each month is counted from a different dump, the set of flagged pages differs between months and the series is not comparable across months; (ii) an alternative is to keep deleted pages and use their creation and deletion dates from the logging table, which public SQL dumps provide (to verify against the dump list). The list's own note that the flag is a snapshot shows the author knows this; the impact on early months should be quantified, not assumed small.

**E. Other pages with the same title. Strong concern.**
Titles are not stable identities. A title held by an unrelated article in a given month (the Philips case) leaks that article's creates and edits into the keyword. The selection rule admits any non-redirect page with the same title created in the counted month, so it admits exactly this case. Title reuse after a move is common: a page moved away leaves its title free, and a different article may take it later. The predictable failure is over-count in months when a title is reused, and the sign of the over-count is arbitrary, so it will look like attention. A stronger identity is the Wikidata item (sitelink) or a title-to-page-ID map built from the move log, applied per month.

**Normalisation (per million ns0 revision creates). Moderate concern, with a specific bias.**
The denominator is defensible as a scale, but it is not neutral. Its level moves with overall editing activity, including bot share, which was reported to rise through the late 2000s and early 2010s (Geiger 2009; a citing source reports over 20% of enwiki edits by 2012; both snippets, see sources). Because bots and mass creation enter the denominator, a month with a large automated creation wave lowers every keyword's normalised value at once. That is a common-mode shock: it does not change rankings within a month, but it does change levels across months and years, and any trend in the denominator becomes a spurious trend in the normalised series. See the new points below.

**Validation (two months, one page, April 2020 test month). Strong concern.**
One page over two months cannot detect a systematic error of 10 to 30 percent, which is about the size of the selection effects described above. The April 2020 test month is also a spike month (pandemic attention for respiratory keywords), so a rule tuned on it is tuned to the most extreme case. It should not be treated as a clean out-of-sample check for the rule.

## Weak points the list does not mention

1. **Editing activity is not attention. Strong concern for the stated use.** Revision creates measure editing, not readership. Edits are a much sparser signal than views: one study reports about a thousand views per edit (ZEW DP 14-132, snippet). Attention proxies in the literature are usually page views (Generous et al. 2014 for disease monitoring; Mestyan et al. 2013 use views, edits and users for box-office prediction, with edit-based features contributing but not sufficient alone). Edit-based correlations with views are weak to moderate in the snippets (ten Thij et al., arXiv 1212.5943, snippet). Recommendation: call the series "editing activity" in any write-up and validate against views.

2. **Edits are a conflict measure, not a sentiment measure. Strong concern.** Yasseri et al. (2012) show that edit wars cluster in bursty editing, dominated by a small group of editors, with a minority of never-ending wars. High revision counts on a keyword can therefore mean controversy among editors, which is not reader sentiment and is not attention either. A sentiment proxy needs content (talk pages, edit summaries, reverted text), not counts.

3. **Reverts and vandalism inflate counts and are not separated. Strong concern for a count proxy, minor for a trend.** Reverts create revisions that count as creates, so one contested change yields two or more counts. Priedhorsky et al. (2007) report that mass deletions were repaired with a median time of 2.8 minutes, so vandalism is fast to undo but still inflates counts. Halfaker and Geiger's ORES work uses reverts as the label for damage, and warns in its own documentation that many reverts are content disputes, not damage (snippet). Recommendation: report counts with reverted revisions excluded (revert-detection by SHA-1 or by the community flag, where available) and with distinct editors alongside.

4. **Bot and automated edits. Strong concern for non-English editions and for the denominator, minor for enwiki keyword pages.** Bot-flagged edits are hidden from Recent Changes by default (Help:Recent changes; Help:Creating a bot; snippets), but the dump does not hide them. Bot edits to keyword pages (maintenance, template changes, date reformatting across many articles) count as attention. Bulk creators make the denominator behave erratically: Lsjbot created most Cebuano and Swedish articles (the Cebuano Wikipedia reports about 6.1 million articles of which nearly all came from automatic programs; figures vary by source, snippet only). If the counts include any non-English edition, bot creation waves dominate the denominator. Recommendation: exclude bot-group users (the dump's contributor and user-group information) from both numerator and denominator, and show results with and without.

5. **Bulk imports and mass page creation. Moderate concern, mostly through the denominator.** Covered above. Also relevant: for the numerator, a keyword list that names a topic with a mass-created family of pages (species, places, lists) will see large jumps unrelated to interest.

6. **Single-month spikes. Strong concern for a relative measure.** Breaking-news pages receive concentrated, early editing bursts (Keegan, Gergle and Contractor 2013, Hot Off the Wiki, ABS; read as an abstract-level snippet only). Because the measure is a monthly sum of creates, one event month can dominate a keyword's series and make the normalised value a function of whether a news event fell in the month. Recommendation: use a robust summary (median over a window of months, or log counts with a rolling baseline), and show the top-month share of the total for each keyword.

7. **Title case, underscores and spelling variants. Minor concern for matching; strong concern for coverage.** MediaWiki stores underscores as spaces and capitalises only the first letter, so "Covid-19" and "COVID-19" are different titles, and "Mechanical ventilation" and "Mechanical Ventilation" are different titles. Redirects cover some variants, but the list needs to say which variants were checked. Title renames over the series (such as a term changing from a common name to a formal one) produce a move-driven jump (item C). Also, US and UK spellings and synonyms are separate titles and are only caught if listed.

8. **Namespace drift: current namespace used for historical revisions. Moderate concern, specific to draft-first articles.** The dump gives each page's current namespace, but not the namespace each revision was saved in. An article that began in a draft (or user) namespace and was moved to ns0 has its draft-phase revisions counted as article revisions if the rule filters on current namespace. That over-counts attention before the article existed. Conversely, an article moved to draft or user space later is excluded from the numerator while its earlier ns0 revisions stay in the denominator if the denominator is filtered differently. Recommendation: apply the same current-namespace filter to numerator and denominator, and quantify how many keyword pages have a draft or user history.

9. **Article talk and Wikipedia-namespace activity. Non-issue for an article-edit count; relevant for a sentiment proxy.** Talk-page discussion is where disagreement appears, and it is excluded from ns0. That is correct for editing activity but means the sentiment reading must use ns1 separately, not the article-count series.

10. **Denominator contents and trend. Moderate concern.** Total ns0 revision creates depend on the number of active editors, on tool changes (which can change how many revisions one editing session produces), and on bot policy. Any drift in those is a drift in the normalised series. The denominator is also small in the months with few pages and large in months with mass creation. A control basket (a fixed set of non-keyword titles of similar size and age, counted with the same rules) lets a reader see whether a keyword's series moves relative to a neutral series, and separates keyword-specific from common-mode effects. This is the strongest fix for the denominator concern.

11. **Revision creates versus page creations versus distinct editors. Moderate concern for the choice of unit.** A revision count is driven by a few heavy editors, bots and edit wars. Page creations are rare and measure topic emergence, not interest. Distinct editors (excluding bots) is closer to "how many people cared" and is less sensitive to one edit war. Recommendation: report at least two units: revision creates (as now) and distinct non-bot editors per month; a keyword that moves in one and not the other is a sign of conflict or bot activity, not attention.

12. **Partial or failed monthly dumps. Minor concern, verify.** A truncated monthly file lowers both numerator and denominator, but not by the same amount if the truncation is by page range. Check the file sizes and page-count totals against the dump's own index before use. The dump index pages from 2026 mark pages-meta-history as deprecated with a sunset in January 2027 (snippet from the dump-progress index, not read in full). The pipeline should be checked against the replacement format before that date, and any change of format should be a documented break in the series.

13. **Small counts and noise. Strong concern for low-count keywords.** Per-million values for rare keywords are based on a few events. A keyword with 3 creates in a month and 2 in the next shows a 50 percent swing from Poisson noise alone. Report the raw counts beside the normalised values and treat months with counts under a threshold as missing, not zero.

14. **Denominator timing and time zone. Non-issue if consistent.** Monthly boundaries must be applied the same way to numerator and denominator (UTC is the dump default); a mismatch is minor.

## Is the selection rule sound?

As a fix for A, it is partly sound. It recovers same-month recreations, which the title key can see, and it correctly skips deleted pages. Its predictable failures:

- Over-count when a title is reused by an unrelated article (E). The same-month rule admits a page created in the month regardless of whether it is the topic of the keyword.
- Under-count for pages that moved away from the keyword title and were then edited in later months. The rule admits only same-month creations for non-active pages, so the post-creation edits of a page that has left the title are dropped. The moved-away article is a plausible real case for keywords with renames.
- Under-count for any page later deleted (D), which the rule cannot see.
- Under-count for any article later turned into a redirect (B), since the non-redirect test is a current snapshot.
- Ties on "most creates" favour the more heavily edited page, which can be a bot-driven or conflict-driven page rather than the one readers reached.

The rule is a reasonable engineering step but not an identity model. A sounder version tracks page identity through moves (logging table or Wikidata sitelinks), keeps deleted pages with their deletion dates, and admits a page to a keyword only while its title matches per month.

## What a reader should trust, and what not

Trust, with the caveats above:
- Within-keyword, same-title, same-rule comparisons between adjacent months, for keywords with stable titles and few moves, and for months without known event or bot spikes.
- The sign of large, multi-month changes that also show up in a second unit (distinct editors) and in a control basket.

Do not trust:
- Any level or trend across years without the control basket and a check of the denominator's own trend.
- Any cross-keyword ranking of "attention" based only on edit counts.
- Any statement that the series measures sentiment, public attention or interest. The evidence in the literature points to editing activity, with views as the attention proxy and talk pages as the disagreement proxy.
- Any month driven by one event, one bot run, one moved page or one edit war, until its top-edit share and its distinct-editor count have been checked.
- Any claim of validation from the two-month, one-page check.

## Validation that would best test attention, without the held-out month

1. Correlate the counts with the Wikimedia pageviews series for the same titles over earlier months, on both raw and detrended series, and show lags. This is the most direct check and uses public data only. Generous et al. (2014) show views can track public health interest, which supports views as the reference series.
2. Run the same rules on a control basket of non-keyword titles, with matched size and age. If keyword series do not separate from the control, the signal is common-mode.
3. Sensitivity grid: ID-only, title-with-selection-rule, title-with-moves, redirects dropped, reverts excluded, bots excluded, distinct editors. Report the rank correlation across keywords and the share of months whose value changes by more than a set threshold under each variant. Large changes flag fragile months.
4. Event checks on dated, externally documented events before the held-out period, checking that counts and views rise together, and that the edit-only series does not rise without a view rise (which would point to conflict or bots).
5. A hand audit of the selection rule on a stratified sample of titles across many months (not only one page), recording the page IDs admitted, moved, deleted and reused titles. This directly measures E and D, which the two-month check cannot.
6. Pre-registered prediction of views from earlier edits on earlier months, scored on months not used to set the rule. The April 2020 spike should be excluded from any rule-setting step.

## Sources

Read only as search-result summaries or snippets; none read in full. Access date is the session date.

- Yasseri, Sumi, Rung, Kornai, Kertesz (2012), "Dynamics of Conflicts in Wikipedia", PLoS ONE 7(6):e38869. https://journals.plos.org/plosone/article?id=10.1371%2Fjournal.pone.0038869 (doi:10.1371/journal.pone.0038869). Snippet and press summaries.
- Mestyan, Yasseri, Kertesz (2013), "Early Prediction of Movie Box Office Success Based on Wikipedia Activity Big Data", PLoS ONE 8(8):e71226. https://journals.plos.org/plosone/article?id=10.1371%2Fjournal.pone.0071226 (doi:10.1371/journal.pone.0071226). Snippet.
- Generous, Fairchild, Deshpande, Del Valle, Priedhorsky (2014), "Global Disease Monitoring and Forecasting with Wikipedia", PLoS Comput Biol 10(11):e1003892. https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1003892 (doi:10.1371/journal.pcbi.1003892). Snippet.
- Priedhorsky, Chen, Lam, Panciera, Terveen, Riedl (2007), "Creating, Destroying, and Restoring Value in Wikipedia", GROUP 2007, pp. 259-268. https://www.semanticscholar.org/paper/Creating,-destroying,-and-restoring-value-in-Priedhorsky-Chen/48bb45bfa908e0ea1fbbbc5f66c52b7108e15190 (doi:10.1145/1316624.1316663). Snippet.
- Halfaker and Geiger (2020), "ORES: Lowering Barriers with Participatory Machine Learning in Wikipedia", Proc. ACM HCI (CSCW2) 4, doi:10.1145/3415219; preprint arXiv:1909.05189 https://arxiv.org/abs/1909.05189. Snippet.
- Halfaker et al., "Effects of Algorithmic Flagging on Fairness: Quasi-experimental Evidence from Wikipedia", arXiv:2006.03121 https://arxiv.org/abs/2006.03121. Snippet.
- Wikimedia Meta, "Research:ORES: Facilitating re-mediation of Wikipedia's socio-technical problems" https://meta.wikimedia.org/wiki/Research:ORES:_Facilitating_re-mediation_of_Wikipedia's_socio-technical_problems. Snippet; the page is dated.
- Keegan, Gergle, Contractor (2013), "Hot Off the Wiki: Structures and Dynamics of Wikipedia's Coverage of Breaking News Events", American Behavioral Scientist 57(5). https://collablab.northwestern.edu/pubs/ABS2013_Keegan(2).pdf. Snippet; no DOI in the result.
- Geiger (2009), "The Social Roles of Bots and Assisted Editing Programs", OpenSym 2009. https://opensym.org/ws2009/Proceedings/p129-geiger.pdf. Snippet of a citing summary; the 16.33 percent figure is from a citing source, not checked in the original.
- Lsjbot, English Wikipedia article https://en.wikipedia.org/wiki/Lsjbot and Cebuano Wikipedia https://en.wikipedia.org/wiki/Cebuano_Wikipedia. Snippet; article counts differ across sources.
- ten Thij et al., "Modeling and predicting page-view dynamics on Wikipedia", arXiv:1212.5943 https://arxiv.org/pdf/1212.5943v1. Snippet.
- ZEW Discussion Paper 14-132, "Spillovers in Networks of ..." https://www.zew.de/fileadmin/FTP/dp/dp14132.pdf. Snippet; the thousand-views-per-edit figure should be checked in the paper.
- Wikimedia Meta, "Data dumps/What's available for download" https://meta.wikimedia.org/wiki/Data_dumps/What%27s_available_for_download and "Data dumps/Dump format" https://meta.wikimedia.org/wiki/Data_dumps/Dump_format. Snippet; the per-revision deleted and redirect fields were not confirmed.
- Wikipedia, "Help:Recent changes" https://en.m.wikipedia.org/wiki/Help:Recent_changes and "Help:Creating a bot" https://en.wikipedia.org/wiki/Wikipedia:Creating_a_bot. Snippet (bot flag hides bot edits in Recent Changes; API bot=True).

## Gaps

- The MediaWiki export schema (whether deleted, redirect and namespace are per page or per revision in the dump) was not read. Items B, D and 8 depend on it and should be checked against the schema before the notes are finalised.
- No full-text read of any cited paper. The bot share, the Keegan result and the views-per-edit figure are unverified.
- No validation study was found that directly tests edit counts against an external attention series for ns0 keyword titles. The evidence here is indirect.
- The logging-table option for move and deletion history is stated from general knowledge of public dumps and should be confirmed in the dump list.
