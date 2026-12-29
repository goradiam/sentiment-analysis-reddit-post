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
- **Monthly end date (pitfall):** the `end` value is inclusive and must be the last day of the month, not its first. For August 2024, use `monthly/2024080100/2024083100`. Using `2024080100` as the end returns only 1 August, so the monthly figure is one day's views. This is a method check only. To catch this, compare the monthly total with the sum of `daily` views for the same month.
- **Access:** `all-access` for all platforms. Use the same value for every title you compare.
- **Agent:** `all-agents` includes bots and automated traffic. `user` excludes them. The two differ a lot: for Philips in August 2018, `all-agents` gave 118,269 and a `user` call gave 109,737. Pick one per analysis and say which.
- **Article names:** use underscores. Titles with parentheses, such as `Philips_(family)`, must be percent-encoded.
- **Rate limits:** the API returns HTTP 429 with "You are making too many requests". Daily requests for many titles trigger this quickly. Use the monthly endpoint, one title per request, with pauses of at least a minute. A 429 can last hours, so wait before retrying.
- **Missing articles:** a 404 means the article did not exist under that title in that period, not that it had zero views.

## 4. Pageviews dumps

Hourly view counts for every page are published under `https://dumps.wikimedia.org/other/pageviews/`. Each file is several hundred MB compressed, so scanning a month means downloading tens of gigabytes. The project did not use them. The API covers the titles needed here.

**Which page did readers reach?** The monthly files under `https://dumps.wikimedia.org/other/pageview_complete/monthly/` (CC0) also hold a page ID, taken after any redirect. They are about 3 GB each but sorted by title, so `samples/validation/redirect_page_ids.py` reads only the parts it needs. Use this rather than a page history, which follows a page when it is moved and can describe the wrong title. A few titles contain line breaks and split a record; skip lines without six fields.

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

- **Rename check:** a drop in views for a renamed article is most likely a rename, not a decline. Check the title history in the logging dump before reading it as a change. Confirmed cases: Respironics (worked example below), and Cassette tape and CD-i, whose title changes explained large jumps between 2018 and 2024 (`samples/validation/README.md`).
- **Method:** use the redirect dump for the current target, and the logging dump for history. Record each mapping with its period.
- **Rule:** do not change `samples/clickstream_drift/terms.tsv` until the mapping for each period is checked.

## 7. Working practice

- Keep attention data (views, clicks) separate from sentiment. Attention supports claims about interest, not about favourability.
- Record the agent setting, access setting, date range and download date with every number.
- Run one API request at a time, with pauses, and stop on the first 429.
- Keep downloads in the scratchpad or `data/`, never in git.

## 8. Licence

Wikipedia text, including the text dumps, is published under CC BY-SA 4.0. The analytics datasets (clickstream, pageviews, MediaWiki history) are CC0. See `docs/LICENCE_RISK_REGISTER.md`. Check the licence before publishing anything derived from them, including labelled datasets.

## 9. Code in this repository

| Module | Purpose | Guide section |
|---|---|---|
| `src/data/wiki_titles.py` | Resolve old titles to current redirect targets from the page and redirect dumps | 5, 6 |
| `src/data/wiki_logging.py` | Stream the pages-logging dump and return log events (moves, deletions) for given titles | 5, 6 |
| `src/data/wiki_pageviews.py` | Monthly pageview client with the correct inclusive end date and `Retry-After` handling | 3 |
| `src/monitoring/clickstream_drift.py` | Read clickstream dumps, count keyword traffic, and report TVD and JSD | 2 |

The `samples/clickstream_drift/` folder is the sample CLI around the clickstream module. Its `terms.tsv` is the title mapping, and it should be checked against `wiki_titles` before changes.

### Worked example: Philips_Respironics

Moves can split one article's views across two titles. The logging dump records such moves. For example, an article moved from `Respironics` to `Philips_Respironics` (8 May 2025) has its earlier views under the old title. Combine the titles before reading a change as readership.

## Pitfall: a new article can look like a rise in interest

A topic has almost no views until someone writes its article. Signify N.V. went from about 60 views a month to about 5,000 because its article was created on 26 January 2021. Check the creation date before reading a rise as interest.

## Pitfall: bots can look like public interest

`agent=all-agents` counts bots. In July 2022, Magnavox had 66,417 views, about ten times its usual level, but only 7% came from people. For trends, use `agent=user`.

Two things to know about `user`:

- **It changes meaning around late April 2020.** Wikimedia began separating undeclared bots (`agent=automated`) then. Earlier `user` figures still include them, so be careful when comparing across that date.
- **Divide by total traffic for the same agent.** English Wikipedia's `user` views went from 8.4 billion in January 2018 to 5.6 billion in November 2026, so raw views fall even when interest does not.

The August comparison and the blind test used `all-agents`, as fixed in the plan. A check made afterwards with `user` views gives almost the same result: 0.66 for test 1 and 0.97 for test 3. That check was not blind.
