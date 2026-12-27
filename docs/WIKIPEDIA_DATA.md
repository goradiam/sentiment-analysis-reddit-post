# Wikipedia data guide

Practical notes from this project on the Wikimedia sources: clickstream dumps, the pageviews API and dumps, and the SQL dumps used to resolve titles. Each section says what the source measures, how to get it, and where it fails.

## 1. What each source measures

| Source | Measures | Granularity | Use it for |
|---|---|---|---|
| Clickstream dumps | Referral links between articles (`prev`, `curr`, `type`, `n`) | Monthly, one file per language | Where readers come from and go to |
| Pageviews API | Page views per article | Hourly to monthly, via REST | Attention over time |
| Pageviews dumps | Hourly view counts for every page | Hourly, very large | Bulk views, not used here |
| Page and redirect SQL dumps | Current titles and redirect targets | Snapshot | Resolving old titles |
| Logging SQL/XML dump | Moves, deletions and other log events | Snapshot | Full rename history |

Clickstream and pageviews answer different questions. Clickstream counts clicks between pages, so it can't give total views. Pageviews count visits, but don't say how readers arrived.

## 2. Clickstream dumps

- **URL pattern:** `https://dumps.wikimedia.org/other/clickstream/YYYY-MM/clickstream-enwiki-YYYY-MM.tsv.gz`
- **Coverage:** the project's dumps start at 2017-11. Requesting 2015-07 returned 404.
- **Row format:** four tab-separated fields: `prev`, `curr`, `type`, `n`. `type` is a link kind such as `link` or `external`. `n` is a count.
- **Inbound and outbound:** inbound counts rows where `curr` is the page. Outbound counts rows where `prev` is the page.
- **Size:** about 350 to 520 MB compressed per month. Keep them outside the repository (see `.gitignore`).
- **Limit:** only links with enough traffic appear. A zero can mean "below threshold", "title changed" or "not linked", so check the title mapping first.
- **Parsing:** `src/monitoring/clickstream_drift.py` counts malformed and negative-count lines, and fails if more than 1% of lines are skipped.

## 3. Pageviews API

Base endpoint:

```text
https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/{access}/{agent}/{article}/{granularity}/{start}/{end}
```

- **Granularity:** `daily` takes `YYYYMMDD` dates. `monthly` takes `YYYYMMDDHH` timestamps, and the start and end must be formatted this way too. Passing `YYYYMM` returns 400.
- **Monthly end date (pitfall):** the `end` value is inclusive and must be the last day of the month, not its first. For March 2026, use `monthly/2026030100/2026033100`. Using `2026030100` as the end returns only 1 March, so the monthly figure is one day's views. In this project this made March 2026 look like a drop of about 98% for Signify_N.V. and about 97% for ASML_Holding. Both were artifacts. To catch this, compare the monthly total with the sum of `daily` views for the same month.
- **Access:** `all-access` for all platforms. Use the same value for every title you compare.
- **Agent:** `all-agents` includes bots and automated traffic. `user` excludes them. The two differ a lot: for Philips in August 2018, `all-agents` gave 118,269 and a `user` call gave 109,737. Pick one per analysis and say which.
- **Article names:** use underscores. Titles with parentheses, such as `Philips_(family)`, must be percent-encoded.
- **Rate limits:** the API returns HTTP 429 with "You are making too many requests". Daily requests for many titles trigger this quickly. Use the monthly endpoint, one title per request, with pauses of at least a minute. A 429 can last hours, so wait before retrying.
- **Missing articles:** a 404 means the article did not exist under that title in that period, not that it had zero views.

## 4. Pageviews dumps

Hourly view counts for every page are published under `https://dumps.wikimedia.org/other/pageviews/`. Each file is several hundred MB compressed, so scanning a month means downloading tens of gigabytes. The project did not use them. The API covers the titles needed here.

## 5. SQL dumps for titles

Files in `https://dumps.wikimedia.org/enwiki/latest/`:

| File | Size (approx.) | Contents |
|---|---|---|
| `enwiki-latest-redirect.sql.gz` | 189 MB | `rd_from` (a page ID), `rd_namespace`, `rd_title` |
| `enwiki-latest-page.sql.gz` | 2.45 GB | `page_id`, `page_namespace`, `page_title`, ... |
| `enwiki-latest-pages-logging.xml.gz` | 7.05 GB | Log events, including moves |

- `enwiki-latest-logging.sql.gz` returned 404 in this project. Use the XML dump for logging.
- **Format quirk:** in the SQL dumps the rows sit on the lines after each `INSERT INTO ... VALUES` header. A parser that only reads `INSERT` lines finds nothing. Scan every line.
- **Escaping:** MediaWiki escapes apostrophes as `\'` and backslashes as `\\`. Unescape titles before comparing them.
- **Joining:** the redirect table keys on page IDs. To get the old title, join it to the page table through `page_id`.
- **Limit:** the redirect table is a current snapshot. It tells you where an old title points now, not what it was called in 2018. The logging dump is needed for full history.
- **Downloads:** the page dump dropped a connection once at about 1 GB. Use `curl -C -` with retries so an interrupted download resumes. Verify with `gzip -t` before parsing.
- **Code:** `src/data/wiki_titles.py` implements the join (`resolve_redirects`).

## 6. Renames and title mapping

Titles change. Before you read a zero as a real drop, check whether the title moved:

- **Example:** `ASML_Holding` had about 52,800 views in August 2024 and about 1,600 in March 2026. The clickstream report already counts the article as `ASML` in 2026. The drop is most likely a rename, not a decline. Not yet confirmed.
- **Method:** use the redirect dump for the current target, and the logging dump for history. Record each mapping with its period.
- **Rule:** do not change `samples/clickstream_drift/terms.tsv` until the mapping for each period is checked.

## 7. Working practice

- Keep attention data (views, clicks) separate from sentiment. Attention supports claims about interest, not about favourability.
- Record the agent setting, access setting, date range and download date with every number.
- Run one API request at a time, with pauses, and stop on the first 429.
- Keep downloads in the scratchpad or `data/`, never in git.

## 9. Code in this repository

| Module | Purpose | Guide section |
|---|---|---|
| `src/data/wiki_titles.py` | Resolve old titles to current redirect targets from the page and redirect dumps | 5, 6 |
| `src/data/wiki_logging.py` | Stream the pages-logging dump and return log events (moves, deletions) for given titles | 5, 6 |
| `src/data/wiki_pageviews.py` | Monthly pageview client with the correct inclusive end date and `Retry-After` handling | 3 |
| `src/monitoring/clickstream_drift.py` | Read clickstream dumps, count keyword traffic, and report TVD and JSD | 2 |

The `samples/clickstream_drift/` folder is the sample CLI around the clickstream module. Its `terms.tsv` is the title mapping, and it should be checked against `wiki_titles` before changes.

### Worked example: Philips_Respironics

The pageview series for `Philips_Respironics` jumped from about 40 a month to about 1,000 in May 2025. The logging dump explains it. On 8 May 2025 the article was moved from `Respironics` to `Philips Respironics`, and the old redirect at the new title was deleted. Before the move, the article's views were recorded under `Respironics`. Combining the two titles gives a series that stays between about 1,300 and 1,500 a month from 2024 to 2026. Check titles for moves like this before reading a change as readership.

## 8. Licence

Wikipedia text and dumps are published under CC BY-SA 4.0. Check the licence before publishing anything derived from them, including labelled datasets.
