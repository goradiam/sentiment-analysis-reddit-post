# Events behind the Philips highs and lows

An exploration, on its own branch. **Not part of `main`, and not a blind test:** the highs and lows had been seen before this started.

## Question

In the months when the Philips article was read much more or much less than usual, what happened, and was it good or bad news for the company?

This labels the **event**, not how readers felt about it.

## Rules, written before looking for events

**Months:** the five highest and five lowest by views per million, divided by the median of the 12 months before (`samples/events/philips_months.csv`).

**Event:** something dated, about Philips, reported by a named source. For a high, it must fall on or up to three days before the days when views rose. For a low, the main Philips news of the month is noted, but a low is not assumed to be caused by it.

**Label, from the company's point of view:**

| Label | Use it when | Examples |
|---|---|---|
| `good` | It helps the company's money, reputation or products | Profit above forecast, an award, a major contract |
| `bad` | It harms them | Recall, lawsuit, job cuts, profit warning, boycott |
| `neutral` | Neither, or a routine matter | A scheduled report in line with forecasts, a new appointment |
| `unclear` | Good and bad mixed, or cannot tell | A sale of a business |

**Honesty:** "not found" is an accepted answer. A matching date is a hint, not proof of cause.
