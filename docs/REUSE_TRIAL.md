# Can the pipeline be reused on another subject?

Run on 2026-12-30 with five renewable-energy topics, chosen before any figures were seen: Solar panel, Wind turbine, Heat pump, Electric vehicle and Vestas. No existing code was changed.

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

**Not tried:** clickstream steps, the monthly (two Augusts and blind month) table, peak notes, the move-log rename check, and the blind test. The monthly table and blind test are written around the Philips study months.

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

Still not covered: the neighbour, season, planted-jump and page-ID checks use the built-in study.

## Licence

The page view and edit figures are CC0. The original author of this project gave no licence for its code.
