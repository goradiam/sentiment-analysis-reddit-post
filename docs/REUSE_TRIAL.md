# Can the pipeline be reused on another subject?

Run on 2026-12-30 with five renewable-energy topics, chosen before any figures were seen: Solar panel, Wind turbine, Heat pump, Electric vehicle and Vestas. The first run changed no existing code. Clickstream and the move-log check were run afterwards; see [Clickstream and move-log check](#clickstream-and-move-log-check).

**Answer at first: the data steps worked on new topics; choosing the topics did not, because most scripts had the Philips list built in. The four changes below fix that for the main chain.** The table that follows is the first run, before the changes.

| Stage | Result |
|---|---|
| Article ID lookup | Worked unchanged: 5 of 5 |
| Edit counts from the history file (November 2026) | Worked unchanged, about 10 minutes |
| Monthly views, 2018-01 to 2026-11 | Worked after overriding the built-in topic list and file paths |
| Redirect lookup, views and history | Worked after the same kind of override; 67 redirect histories read |
| Names that once led elsewhere | Worked; it found such names in three of the five topics |
| Trend table | Worked: 535 rows, 107 months each |
| Dashboard | **Failed**: it asks for "Philips" as a default topic, and its title names Philips |

**Not tried in the first run:** clickstream steps, the monthly (two Augusts and blind month) table, peak notes, the move-log rename check, and the blind test. The monthly table and blind test are written around the Philips study months.

## Views, January to November, 2018 against 2026

Views per million of all English Wikipedia views, without known bots.

| Topic | Change | Highest month | Added by other names |
|---|---|---|---|
| Solar panel | -62% | 2024-02 | 3.4% |
| Wind turbine | -61% | 2018-04 | 2.5% |
| Heat pump | -35% | 2021-10 | 1.2% |
| Electric vehicle | -38% | 2022-11 | 6.4% |
| Vestas | -42% | 2021-09 | 3.8% |

These show that the pipeline produces figures. Why they changed was not looked into.

## Edits

1 to 12 article edits per topic in November 2026. **Too few** to compare edits with views for single topics in one month.

## The four changes, made on this branch

Set `SUBJECT` to a folder holding `terms.tsv` and `subject.json`. Without it, the Philips study runs as before and its tables come out identical.

| Change | How |
|---|---|
| Topics and output folder are inputs | `samples/validation/subject.py`; trend, redirect and table scripts |
| Dashboard title and default topics come from the data | `subject.json` |
| Move records are a data file | `samples/validation/logged_moves.json` |
| Study months are inputs | `table_months` in `subject.json`; frozen test files unchanged |

```bash
export SUBJECT=samples/reuse_trial
python -m src.data.mediawiki_history resolve --terms $SUBJECT/terms.tsv --out $SUBJECT/page_ids.json
python -m samples.validation.pageview_trends --fetch
python -m samples.validation.redirect_views --list && python -m samples.validation.redirect_views --fetch
python -m samples.validation.dashboard_redirects --history
python -m samples.validation.redirect_targets --fetch
python -m samples.validation.dashboard_redirects --fetch   # only for the monthly table
python -m samples.validation.pageview_trends
python -m samples.validation.build_attention               # needs edits_YYYY_MM.json from the history command
```

After this change the dashboard loads for the trial topics, and the monthly table builds for November 2026.

**Found while doing it:** a rate-limited redirect download left 77 names missing, and the table counted them as zero without a warning. It now stops instead.

**Bots:** the monthly table includes them. Electric vehicle had 287,125 views in November 2026, of which 9,963 were people. Read that table with care; the trend charts leave known bots out.

Still not covered: the neighbour, season and planted-jump checks use the built-in study.

## Clickstream and move-log check

| Part | Result | Code change needed |
|---|---|---|
| Clickstream, 2018-08 and 2024-08 | Worked: all five topics found in both months, no lines skipped | Yes: `build.py` read the Philips list and wrote a Philips file name |
| Move-log rename check | Worked: 72 names; all 144 name-month view totals in the dump match the API | Yes: `redirect_page_ids.py` wrote to fixed paths |
| Monthly table | Confirmed to work, as above. It needs `dashboard_redirects --fetch` first | None beyond the changes above |

Without `SUBJECT`, the Philips clickstream outputs and monthly table came out unchanged. The dashboard was re-tested later: it loads for both subjects without errors. Peak notes were added later; see below.

### Clickstream

Download: 355 MB (2018-08) and 518 MB (2024-08), one at a time.

Inbound clicks per million of all clicks:

| Topic | 2018-08 | 2024-08 |
|---|---:|---:|
| Solar panel | 6.7 | 4.6 |
| Wind turbine | 5.1 | 3.1 |
| Heat pump | 4.7 | 3.4 |
| Electric vehicle | 3.1 | 3.0 |
| Vestas | 0.9 | 0.9 |

The move log shows one rename of a main title: Solar panel was at "Solar cell panel" from 2021-09-29 to 2021-10-24. Neither clickstream month is affected.

### Move-log rename check

- No main title led to another article in 2018-08 or 2026-08.
- Other names led outside the topic in 16 name-months. Page histories and page IDs never disagreed where both could be compared.
- One case only the move log and page IDs show: "Electric van" led to Battery electric vehicle in 2018-08 (48 views), but its page was later moved to a draft, so its history starts on 2022-11-02. Its views are still counted under Electric vehicle. No `logged_moves.json` entry was added, because where it led in the other months was not established. It has 4,543 views in all since 2018, too few to change a topic's figure by 5%.
- Removing the names the page-history check found changes no topic by 5% or by 5 points (largest: Electric vehicle, 0.5% of views).

### To run it

```text
export SUBJECT=samples/reuse_trial
python samples/clickstream_drift/build.py --dumps-dir data/clickstream
python -m samples.validation.redirect_page_ids --ids 2018-08   # then --ids 2026-08, --logs, --pages, and no option
python -m samples.validation.dashboard_redirects --fetch
python -m samples.validation.build_attention
```

The redirect lists, views and histories must already be in the folder, as they are for the trial.

## Peak notes

Checked 2027-01-02 for each topic's highest month (views per million). Daily views of the main title only, without known bots, from the Wikimedia pageviews API, over the peak month and the months around it. "Typical day" is the median of those three months. The notes are in `samples/reuse_trial/wikipedia_peak_notes.csv`.

| Topic | Month | Typical day | Highest day | Cause |
|---|---|---:|---:|---|
| Heat pump | 2021-10 | 1,274 | 15,522 (19 October) | Likely: UK heat pump grants |
| Solar panel | 2024-02 | 2,164 | 3,006 | No single event found |
| Wind turbine | 2018-04 | 1,532 | 2,300 | No single event found |
| Electric vehicle | 2022-11 | 1,265 | 1,728 | No single event found |
| Vestas | 2021-09 | 330 | 552 | No single event found |

- **Heat pump.** Views were 4,755 on 18 October, 15,522 on the 19th and 3,764 on the 20th. The UK government announced [£5,000 heat pump grants](https://www.gov.uk/government/news/plan-to-drive-down-the-cost-of-clean-heat) and published its [Heat and buildings strategy](https://www.gov.uk/government/publications/heat-and-buildings-strategy) on those dates. "Likely" rests on timing alone: views by country were not checked.
- **The other four.** Their highest day was under twice a typical day. No search for causes was made.

## Licence

The page view and edit figures are CC0. The original author of this project gave no licence for its code.
