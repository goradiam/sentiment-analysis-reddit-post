# MediaWiki history dumps: lifecycle semantics for article-namespace revision-create counts

Scope: documentation only. No dump file was downloaded or analysed. No March 2026 data was used or reported. Sources were read with WebFetch, which returns a model-written extraction of each page, not the raw text. Quotes below are as extracted and were not checked byte-for-byte against the live pages. "Full" means the fetch note said the whole page was read.

Labels: **[P]** confirmed by a primary source (Wikimedia wikitech/dumps docs, mediawiki.org manual, or Wikimedia Phabricator task text). **[I]** inferred from the sources. **[U]** unknown or unresolved.

Naming correction: the field is `page_is_deleted` in the mediawiki_history schema, not `page_deleted`. Namespace and title each have a current and a historical form.

---

## Q1. Meaning of the row fields: snapshot or event time?

### Takeaway
Fields with `_historical` in the name are event-time values. Unsuffixed page-level fields (`page_title`, `page_namespace`, `page_is_redirect`, `page_is_deleted`, `page_creation_timestamp`) describe the page as it stood at the snapshot. The `page_creation_timestamp` field has a documented known error in older snapshots, and the documented fix is to use `page_first_edit_timestamp`.

### Cited Findings
- Dataset is "a historical record of revision, user and page events of Wikimedia wikis since 2001"; denormalised, so "fields about page are null in events about user"; monthly full dumps; TSV bzip2; monthly split for enwiki. Source: [dumps readme](https://dumps.wikimedia.org/other/mediawiki_history/readme.html) (read, full; the page has no field list). Mirror read: [umu mirror readme](https://ftp.acc.umu.se/mirror/wikimedia.org/other/mediawiki_history/readme.html) (read; landing text only). **[P]**
- Incremental downloads "may generate inconsistent data" because past log records can change; full monthly dump recommended. Source: [dumps readme](https://dumps.wikimedia.org/other/mediawiki_history/readme.html). **[P]**
- `page_id`: "In revision/page events: id of the page." Null for user events. Source: [Mediawiki history dumps (wikitech)](https://wikitech.wikimedia.org/wiki/Analytics/Data_Lake/Edits/Mediawiki_history_dumps) (read, full). **[P]**
- `page_title`: "current title of the page"; `page_title_historical` gives the title at event time. Same source. **[P]**
- Namespace: `page_namespace` is "current namespace of the page"; `page_namespace_historical` is the namespace at event time; `page_namespace_is_content` flags content namespaces. Same source. **[P]**
- `page_is_redirect`: "whether the page is currently a redirect." This is a current-state value. Same source. **[P]**
- `page_is_deleted` (the schema name for the flag asked about): "Whether the page is rebuilt from a delete event." The extracted wording is ambiguous; exact semantics are **[U]**. Same source.
- `page_creation_timestamp`: "creation timestamp of the page"; `page_first_edit_timestamp` "can precede it in some restore or merge cases." Same source. **[P]**
- `page_first_edit_timestamp` added in 2019-05; a 2018-12 check found `page_creation_timestamp` differed from the first revision's timestamp for about 1.22% of enwiki pages (572,631) and 0.19% of Commons pages. The ticket says the issue "is solved in snapshot 2019-05 onward" and the analyst recommends `page_first_edit_timestamp`. Source: [T214490](https://phabricator.wikimedia.org/T214490) (read, full; resolved 2019-07-18). Changelog: [wikitech dumps page](https://wikitech.wikimedia.org/wiki/Analytics/Data_Lake/Edits/Mediawiki_history_dumps). **[P]**
- Reconstruction is "not perfect"; under 1% of recoverable data is not recovered, "mostly from 2007-2009 and related to deleted pages." Source: [Analytics/Data_Lake/Edits](https://wikitech.wikimedia.org/wiki/Analytics/Data_Lake/Edits) (read, full; linked subpages not read). **[P]**
- Analysis caveat: "page IDs do not change in page moves and therefore are stable identifiers for articles," with exceptions for "page deletions and page merges." Source: [User:Isaac (WMF) Analysis gotchas](https://meta.wikimedia.org/wiki/User:Isaac_(WMF)/Analysis_gotchas) (read, full; a community/WMF analyst page, so treat as secondary). **[P-secondary]**
- Page table: `page_id` is the primary key, auto-incremented, and "preserved across edits and renames." Source: [Manual:Page table](https://www.mediawiki.org/wiki/Manual:Page_table) (read, full). **[P]**

### Inferences
- Event-time versus snapshot-time is inferred from the `_historical` naming and from the T167396 description, which says the table records some properties "at both event time and snapshot time" (e.g. `page_namespace` vs `page_namespace_latest`). So `page_is_redirect`, `page_is_deleted` and `page_creation_timestamp` are most likely snapshot-level. **[I]**
- T167396 refers to `page_is_redirect_latest` in the page-history table. Whether mediawiki_history uses `page_is_redirect` or `_latest` for the same concept is **[U]**; check the DataHub schema.

### Gaps
- The DataHub schema entry was not reached; exact column list and types are unverified. **[U]**
- The meaning of `page_is_deleted` ("rebuilt from a delete event") is unclear from the extraction. **[U]**

---

## Q2. Deletion, recreation under the same title, and archive rows

### Takeaway
MediaWiki moves a deleted page's revisions to the `archive` table, which keeps the old page_id in `ar_page_id` but does not guarantee it matches on undeletion. Restores since MW 1.27 try to reclaim the old ID. The dumps store wikitext only for non-deleted pages. Whether a recreated page gets a new page_id, and how deleted-page revisions appear in mediawiki_history, are not documented in the sources read. Known reconstruction errors include inferred `create` rows and recreated pages sharing an ID.

### Cited Findings
- Archive table holds deleted-page revisions; `ar_page_id` is the "Reference to the page_id of the deleted page this archive row was created from"; "there is no guarantee ar_page_id matches the page ID it's going to be undeleted to." When undeleted, revisions are "removed from the archive table, and recreated in the revision table." Source: [Manual:Archive table](https://www.mediawiki.org/wiki/Manual:Archive_table) (read, full). **[P]**
- Deleted revisions move to archive; "page IDs may change when pages are deleted and then restored"; since MW 1.27 "restored pages attempt to reclaim their old page ID." Source: [Manual:Page table](https://www.mediawiki.org/wiki/Manual:Page_table) (read, full). **[P]**
- "The only way to get deleted page content is via the API and with special user rights"; "the dumps store the wikitext history for all (non-deleted) pages." Source: [Isaac gotchas](https://meta.wikimedia.org/wiki/User:Isaac_(WMF)/Analysis_gotchas) (read, full). **[P-secondary]**
- mediawiki_history reconstruction imports "all the data available from all tables except the revision table"; the logging table holds part of the history but is "incomplete and formatted in many different ways depending on the software version." Source: [Analytics/Data_Lake/Edits](https://wikitech.wikimedia.org/wiki/Analytics/Data_Lake/Edits) (read, full). **[P]**
- Deleted-then-recreated pages are a known gap: "you might therefore find examples of pages that were recreated with the same page ID, namespace, and title," which can make creation and deletion timestamps look wrong. Source: [Analytics/Data_Lake/Edits](https://wikitech.wikimedia.org/wiki/Analytics/Data_Lake/Edits) (read, full). **[P]**
- `create` rows are "created artificially by the reconstruction algorithm and are at the page's first revision timestamp." `create-page` rows come from the logging table and have existed since 2018-06. Milimetric suggested "restored pages being created with restored old revisions" as a case to document. The ticket is open; as of its last comment (Jul 2026) it was moved under T432025 with no fix. Source: [T264791](https://phabricator.wikimedia.org/T264791) (read, full). **[P]**
- Dataset-level reconstruction "includes archived revisions, so the first revision may be an archived one." This is a ticket-summary reading and is **[U]** until checked against the task text. Source: [T214490](https://phabricator.wikimedia.org/T214490) (read, full; summary of comments).

### Inferences
- A recreated page under the same title most likely gets a new page_id, because page_id is an auto-increment primary key and the restore path is the only documented path that reclaims an old ID. **[I]** This is not stated in any source read. The reconstruction caveat above shows the dataset can still conflate the two. **[P]**
- For the keyword count: an article-namespace `create` event may be a reconstructed or restored creation, not a true first-ever creation. Counting `create` events alone may therefore overcount new articles, or double-count a title that was deleted and restored. **[I]**

### Gaps
- Whether archive revisions appear as their own mediawiki_history rows, and with what event_type. **[U]**
- Whether `page_is_deleted` flags the deleted-page rows or the current page. **[U]**

---

## Q3. Moves and redirects

### Takeaway
A move keeps the page_id and records the new title in the logging table. `mediawiki_history` lists `move` as an event_type in wikitech docs, but a later ticket and a search excerpt raise doubt about whether move events are present in the monthly table. Moves have also been recorded as `create` events. Whether a redirect left behind is a separate page is inferred from MediaWiki mechanics, not confirmed in any source read.

### Cited Findings
- Logging table, move: `log_page` is "the page_id of the moved page" (formerly the redirect's ID, or 0 when no redirect was created). `log_params` holds the destination title and a `noredir` boolean. Source: [Manual:Logging table](https://www.mediawiki.org/wiki/Manual:Logging_table) (read, full). The page does not state directly whether moves always log a redirect. **[P]**
- Page IDs do not change on moves. Source: [Manual:Page table](https://www.mediawiki.org/wiki/Manual:Page_table) and [Isaac gotchas](https://meta.wikimedia.org/wiki/User:Isaac_(WMF)/Analysis_gotchas) (both read, full). **[P]**
- Page history: "`page_title_historical` holds the title at the time of the move," and the analyst recommends filtering `page_is_redirect != true`. Source: [Isaac gotchas](https://meta.wikimedia.org/wiki/User:Isaac_(WMF)/Analysis_gotchas) (read, full). **[P-secondary]**
- Event types listed for `mediawiki_history`: "create, move, delete, restore, merge" for pages; "create, rename, altergroups, alterblocks" for users. Source: [mediawiki_history dumps (wikitech)](https://wikitech.wikimedia.org/wiki/Analytics/Data_Lake/Edits/Mediawiki_history_dumps) (read, full). **[P]**
- The incremental table `mediawiki_history_incremental_v1` (not the monthly table) lists `move` among page_change.v1 event types. Source: [T425573](https://phabricator.wikimedia.org/T425573) (read to the May 2026 comment only; the page was truncated and the remainder was not read). **[P, partial]**
- Move-as-create: a 2018 enwiki example showed a move recorded as a `create`; Milimetric (Jul 2019) said "we interpret that as a create because of how our algorithm works" and that it was unclear "how consequential this is or how often it happens." Its status after the 2019 refactor is not explicitly stated. Source: [T205594](https://phabricator.wikimedia.org/T205594) (read, full; closed 2019-07-31). **[P]**
- Search excerpt (not read in full): a 2026 query on the April 2026 `wmf.mediawiki_history` snapshot grouped by event type returned only create, create-page, delete and merge, with no move type. Source: a search result that quotes a ticket excerpt. This conflicts with the wikitech event-type list, and it is **[U]** until checked. The April 2026 snapshot is not a held-out month, but it was not analysed here.
- Search excerpt (not read in full): MediaWiki's `PageMovedEvent` docs say `created_redirect_page` is set only for move events. Source: [MediaWiki PageMovedEvent](https://doc.wikimedia.org/mediawiki-core/master/php/classMediaWiki_1_1Page_1_1Event_1_1PageMovedEvent.html) (snippet only). **[U]**

### Inferences
- A move that leaves a redirect creates a new page row (the redirect) at the old title, with its own page_id and `page_is_redirect = 1`. This follows from MediaWiki's page and redirect design. **[I]** Not confirmed by a read source for mediawiki_history.
- Counting article-namespace creates with a move-as-create glitch, or with a create-page event, could count moves or redirects as new articles. **[I]**

### Gaps
- Whether moves appear as `move` rows in the monthly mediawiki_history (conflicting sources). **[U]**
- Whether the redirect left by a move appears as a `create` row. **[U]**

---

## Q4. Redirect revisions: counting and flags

### Takeaway
No per-revision redirect flag exists in the Data Lake edit tables. The only redirect flag is current-state. Separating redirect revisions needs a parse of revision text for localised `#REDIRECT` magic words, which the Data Lake work never completed. Edit summaries were used as an unreliable proxy.

### Cited Findings
- "The Data Lake already has a current-state redirect flag, but no per-revision flag"; "redirects are sometimes turned into regular pages and vice versa." Source: [T161146](https://phabricator.wikimedia.org/T161146) (read, full). The task is still open, Low priority, in the Icebox. **[P]**
- Blocked on parsing: "the #REDIRECT command in mediawiki is internationalized, so redirect keywords vary by language." Localised keywords are in the `Messages*.php` files. Source: [T161146](https://phabricator.wikimedia.org/T161146) (read, full). **[P]**
- T167396 (closed as a duplicate, 2017-06-12): "there is no way to do this historically without parsing content." Earlier analysts approximated redirect status by parsing edit summaries, which the task calls "not entirely reliable." Source: [T167396](https://phabricator.wikimedia.org/T167396) (read, full). **[P]**
- Search excerpt: a per-revision redirect flag request is still open for the same reason (snippet, not read). Source: [T161146](https://phabricator.wikimedia.org/T161146). **[P]**

### Inferences
- To separate redirect creates in a keyword count, the revision text must be matched against the localised redirect magic word for the wiki, not just the English `#REDIRECT`. This needs the text, which is in the separate XML content dumps, not the TSV (the TSV content was not verified). **[I]**

### Gaps
- Whether any later Data Lake table provides a historical redirect flag. T425573 was not read past the May 2026 comment. **[U]**

---

## Q5. Known errors, gaps and version changes affecting counts

### Takeaway
The wikitech changelog lists several schema breaks and data-quality events. The most relevant to counts are the 2019 schema changes (bot-by-name removal, revision-deletion rename), the 2019-05 page-timestamp fix, the 2020 null/zero page-ID and duplicate-row issue, and the 2023 actor and rename-script shifts. Monthly files are full histories but can be inconsistent across downloads.

### Cited Findings (changelog, from [Mediawiki history dumps (wikitech)](https://wikitech.wikimedia.org/wiki/Analytics/Data_Lake/Edits/Mediawiki_history_dumps), read, full)
- 2017-11: revisions from before page creation (caused by restores) now linked correctly; "histories of pages with complex delete/restore patterns were not yet handled correctly. This may be outdated." **[P]**
- 2018-10/11: revision comments unavailable for these two snapshots. **[P]**
- 2019-04: `page_is_deleted` added; `revision_is_deleted` renamed to `revision_is_deleted_by_page_deletion`; `event_user_is_bot_by_name` and `user_is_bot_name` removed (breaking change). **[P]**
- 2019-05: `page_first_edit_timestamp` and `revision_is_from_before_page_creation` added. **[P]**
- 2020-08: some page IDs null or zero; some records appeared as duplicates under seemingly unique column combinations. **[P]**
- 2023-08: redacted actor-ID handling on Cloud replicas caused downstream differences, judged acceptable. **[P]**
- 2023-09: a system user "Global_rename_script" was given an ID and caused a large data shift; checker errors treated as false alarms. **[P]**
- 2025-11: `user_central_id` added. 2026-05: `event_log_id` and `event_user_is_cross_wiki` added. **[P]**

### Other caveats
- Deleted revisions: `event_user_id`, `event_user_text` and `event_user_text_historical` are null when a user is revision-deleted; `event_user_is_anonymous` and `event_user_is_temporary` are set true even for registered users; `revision_deleted_parts` lists hidden parts. Source: [wikitech dumps page](https://wikitech.wikimedia.org/wiki/Analytics/Data_Lake/Edits/Mediawiki_history_dumps) (read, full). **[P]**
- Bots: `event_user_is_bot_by` "can contain values name or group." Bot-by-name is an open item in the incremental-table review. Sources: wikitech dumps page (read, full) and [T425573](https://phabricator.wikimedia.org/T425573) (partial). **[P]**
- Imports: `event_user_is_cross_wiki` is true for interwiki-imported editors. Source: wikitech dumps page (read, full). The imports case for article creates is otherwise not documented. **[P]**
- `revision_is_identity_reverted` means "reverted by another future revision." The 48-hour revert window in the incremental table captured 0.9% of cross-month reverts versus 33.3% for 90 days. Sources: wikitech dumps page (read, full) and [T425573](https://phabricator.wikimedia.org/T425573) (partial). **[P]**
- Monthly files: full history since 2001 each month; "for storage reasons only the last two versions are available"; no changelog on the dumps readme. Source: [dumps readme](https://dumps.wikimedia.org/other/mediawiki_history/readme.html) (read, full). **[P]**
- Wikidata item-page link table: a fragile join "causes issues for snapshots that are later in the month" (Isaac gotchas, read, full). Not relevant to enwiki article counts. **[P-secondary]**
- Missing rows for deleted revisions: the sources say reconstruction misses "mostly... deleted pages" for 2007-2009 and does not give a count of missing rows per month. **[U]**

### Gaps
- No month-by-month row counts or diff reports were found. This would need a Phabricator release task or a snapshot comparison. **[U]**

---

## Implications for a keyword count of article-namespace revision creates

These are checks suggested by the sources, not tested. Each is **[I]**.
1. Use the event-time namespace (`page_namespace_historical`) and `page_namespace_is_content` for namespace 0, not the current namespace.
2. Separate `create` (which may be reconstructed) from `create-page` (logging-based, from 2018-06). Check whether `create` rows exist for pages with no real creation event.
3. Count distinct page_id per title and check for title reuse after deletion. A recreated page may appear as a second create under the same title.
4. Check whether move-as-create rows exist for the keyword's articles, since a moved article may be counted as a new create.
5. Use `page_creation_timestamp` only from 2019-05 on, or use `page_first_edit_timestamp`.
6. Redirect creates cannot be flagged historically. Parse revision text for localised redirect magic words, or treat the count as an upper bound.
7. Revision-deleted rows have null user fields. Decide whether they count toward keyword matches.
8. Use one fixed monthly file for a given count. Do not mix incremental and full downloads.

## Sources read
- [mediawiki_history dumps (wikitech)](https://wikitech.wikimedia.org/wiki/Analytics/Data_Lake/Edits/Mediawiki_history_dumps): full
- [mediawiki_history dataset (wikitech)](https://wikitech.wikimedia.org/wiki/Analytics/Data_Lake/Edits/MediaWiki_history): full; points to DataHub, no field list
- [Analytics/Data_Lake/Edits](https://wikitech.wikimedia.org/wiki/Analytics/Data_Lake/Edits): full
- [dumps.wikimedia.org readme](https://dumps.wikimedia.org/other/mediawiki_history/readme.html): full
- [umu mirror readme](https://ftp.acc.umu.se/mirror/wikimedia.org/other/mediawiki_history/readme.html): full, landing page only
- [Manual:Page table](https://www.mediawiki.org/wiki/Manual:Page_table), [Manual:Archive table](https://www.mediawiki.org/wiki/Manual:Archive_table), [Manual:Logging table](https://www.mediawiki.org/wiki/Manual:Logging_table), [Manual:Redirect table](https://www.mediawiki.org/wiki/Manual:Redirect_table): full
- [User:Isaac (WMF) Analysis gotchas](https://meta.wikimedia.org/wiki/User:Isaac_(WMF)/Analysis_gotchas): full (secondary)
- Phabricator: [T167396](https://phabricator.wikimedia.org/T167396), [T161146](https://phabricator.wikimedia.org/T161146), [T214490](https://phabricator.wikimedia.org/T214490), [T205594](https://phabricator.wikimedia.org/T205594), [T264791](https://phabricator.wikimedia.org/T264791): full. [T425573](https://phabricator.wikimedia.org/T425573): partial (to May 2026 comment)

Not reached: the Mediawiki_history_reconstruction wikitech page (404 at the URL tried), the DataHub schema entry, the mediawiki.org Manual:Revision/Manual:Text pages, and the MediaWiki PageMovedEvent source (snippet only). Not reached: any Wiki-side changelog for individual monthly releases.
