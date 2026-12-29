# Events behind the Philips highs and lows

An exploration, on its own branch. **Not part of `main`, and not a blind test:** the highs and lows had been seen before this started.

## Question

Which events does the Wikipedia article on Philips report, was each good or bad news for the company, and did readership change around it?

This labels the **event**, not how readers felt about it.

## Rules

Changed on 2026-12-29, before any event was labelled. The first version started from the highs and lows; the owner asked to start from the events on the page instead.

**Events:** every dated event from January 2018 to November 2026 in the Philips article, at one saved revision. Events are written in our own words; the article's text is not copied.

**Order:** one timeline, oldest first.

**Label, from the company's point of view:**

| Label | Use it when | Examples |
|---|---|---|
| `good` | It helps the company's money, reputation or products | Profit above forecast, an award, a major contract |
| `bad` | It harms them | Recall, lawsuit, job cuts, profit warning, boycott |
| `neutral` | Neither, or a routine matter | A new appointment |
| `unclear` | Good and bad mixed, or cannot tell | A sale of a business |

**Added while reading the page, before any views were looked at:** buying a company is `neutral` (its value cannot be judged at the time), and selling a business is `unclear`. Events with only a year are listed but left off the timeline.

**Views:** views per million for the month before, the month of and the month after each event. Two events within a month of each other are marked, because their effects cannot be separated.

**Honesty:** this is exploring, not a blind test, since the views had been seen. A change in views next to an event is a hint, not proof of cause. The article may leave events out, and editors choose what goes in.

## Result (2026-12-29)

Source: [the Philips article, revision of 2026-12-01](https://en.wikipedia.org/w/index.php?oldid=1389012883) (CC BY-SA), read from the Wikimedia download files. Events are in `samples/events/philips_events.csv`, the table in `philips_timeline.csv`; rebuild it with `python samples/events/timeline.py`. The month of the 4,000 job cuts comes from [DutchNews](https://www.dutchnews.nl/2022/10/philips-to-cut-4000-jobs-hundreds-will-go-in-the-netherlands/).

"Against the year" is the event month's views per million divided by the median of the 12 months before. 1.00 means no change.

| Label | Events | Typical (median) | Range |
|---|---|---|---|
| bad | 6 | 1.08 | 0.89 to 1.23 |
| good | 2 | 1.00 | 0.97 to 1.02 |
| neutral | 10 | 1.04 | 0.86 to 1.23 |
| unclear | 3 | 0.97 | 0.96 to 1.10 |

The first two events have no 12 months before them and are not counted.

- **No visible difference.** Months with bad news look like months with routine purchases.
- **The clearest rise, October 2022 (1.23),** has three events at once: job cuts, a new chief executive and combined lawsuits. Their effects cannot be separated.
- **The largest peaks are not explained by the page.** March 2023 (11.5 per million) and June 2020 have no event on it.
- **The page leaves things out,** for example the April 2021 disclosure of the foam problem.

**Limits:** very few events, most sharing a month or sitting next to another; monthly views can hide a short spike; labels given by an AI tool alone, not checked by a second reader; editors choose what the page includes.

**Not on the timeline (year only):** mobile intensive care units in India (2020), ProPublica reporting on unreported device complaints (2023), Real Madrid sponsorship (2026).
