# Can the pipeline be reused on another subject?

Run on 2026-12-30 with five renewable-energy topics, chosen before any figures were seen: Solar panel, Wind turbine, Heat pump, Electric vehicle and Vestas. No existing code was changed.

**Answer: the data steps work on new topics; choosing the topics does not. Most scripts have the Philips list built in.**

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

## What to change before reuse

1. Let every script take the topic file and an output folder as inputs.
2. Take the dashboard's title and default topics from the data.
3. Move the two Philips move records in `redirect_targets.py` into a data file.
4. Make the study months inputs, not constants (the frozen test files stay as they are).

`samples/reuse_trial/run.py` lists every setting that had to be overwritten. Run it with `python -m samples.reuse_trial.run`.

## Licence

The page view and edit figures are CC0. The original author of this project gave no licence for its code.
