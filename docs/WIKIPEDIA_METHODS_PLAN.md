# Plan for the unused Wikipedia methods

Started 2026-12-28. The ideas and their sources are in `UNUSED_WIKIPEDIA_METHODS.md`. Each step's rule was set before its results were seen. The blind test and its frozen files do not change.

| Step | What | Rule | Status |
|---|---|---|---|
| 1 | Add the views of every redirect to each article | A topic is affected if it gains 5% or more, or its 2018 to 2026 change moves by 5 points or more | Running |
| 2 | Plant fake jumps in real view data | Detectable: found at least 80% of the time. Reliable: at most 5% false alarms | **Done** |
| 3 | Compare each topic with its neighbouring articles | Read the paper in full first, then set the rule | Waiting for approval |
| 4 | Cleaner edit counts, views by country, dispute score | Only if steps 1 to 3 show a need | Not planned yet |

## Step 2: how big must a rise be before we would notice it?

**About double, for a single month.** Smaller rises are often missed.

| Planted rise | Found, one month | Found, six months in a row |
|---|---|---|
| +10% | 13% | 20% |
| +25% | 36% | 50% |
| +50% | 67% | 74% |
| Double | 88% | 90% |
| Triple | 94% | 95% |

- **Philips itself is steadier than most:** a rise of 50% is found at least 80% of the time, with no false alarms in the test months.
- **The alarm is reliable for only 16 of 31 topics** for single months, and 22 of 31 for six months.
- **It does not work** for Peter Navarro, whose news coverage swamps everything, or for Signify N.V., where even a fivefold rise is missed because of the gap described below.

**What this means:** do not read a single-month rise below about double as a real event, unless the topic's own row says it can be detected. This fits the 2021 Respironics recall barely showing: that topic needs a doubling, and its alarm is not reliable.

### Found along the way: Signify's rise is not real

The trend chart shows Signify N.V. rising from about 60 views a month to about 5,000 in early 2021. **That is the article being created, not interest growing.** The log shows it was created on 26 January 2021. Before that, "Philips Lighting" was only a redirect, so there was no article to read.

- Do not compare Signify before and after January 2021.
- The dashboard does not say this yet.
- Feike Sijbesma's first three months (January to March 2018) are also unusually low. The reason is not confirmed.

**How it works:** each month is compared with the median of the 12 months before it. The alarm level comes from 2021-05 to 2023-12, and is tested on 2024-01 to 2026-11.

**Limits:**
- The alarm level rests on only 32 months per topic, so results for a single topic are rough.
- Real events in the test months count as false alarms, so the true false-alarm rate is lower.
- Only rises were tested, not falls or slow trends.

Run it with `python -m samples.validation.planted_jumps`. Results for each topic are in `samples/validation/planted_jumps_result.json`.
