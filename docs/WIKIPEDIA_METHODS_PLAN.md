# Plan for the unused Wikipedia methods

Started 2026-12-28. The ideas and their sources are in `UNUSED_WIKIPEDIA_METHODS.md`. Each step's rule was set before its results were seen. The blind test and its frozen files do not change.

| Step | What | Rule | Status |
|---|---|---|---|
| 1 | Add the views of every redirect to each article | A topic is affected if it gains 5% or more, or its 2018 to 2026 change moves by 5 points or more | **Done** |
| 2 | Plant fake jumps in real view data | Detectable: found at least 80% of the time. Reliable: at most 5% false alarms | **Done** |
| 3 | Compare each topic with its neighbouring articles | A topic differs from its field if its change is outside the middle 80% of its neighbours' changes | **Done** |
| 4 | Cleaner edit counts, views by country, dispute score | Only if steps 1 to 3 show a need | Not needed so far |

## Step 1: do missed redirects change our numbers?

**Yes for 10 of 31 topics, but no topic changes direction.** A view through an old or alternative name, such as "FDA", is counted under that name, not under the article. We had left out 385 of these names.

| Topic | Views added | Change 2018 to 2026 | With redirects |
|---|---|---|---|
| Home appliance | 69% (21% without one title, see below) | -35% | -68% (-38%) |
| Health technology | 37% | -44% | -53% |
| Compact disc | 19% | -18% | -28% |
| FDA | 16% | -47% | -52% |
| Lumileds | 13% | -57% | -57% |
| Cassette tape | 12% | -11% | -14% |
| NXP Semiconductors | 8% | -29% | -27% |
| CPAP | 6% | -70% | -71% |
| CD-i | 6% | +14% | +7% |
| Signify N.V. | 1.5% | +1216% | +974% |

- **Philips is not affected:** its 74 redirects add 1.5%, and its change stays at -22%.
- **The other company and people pages barely change:** ASML, Respironics, Peter Navarro and the Philips family pages all gain under 5%.
- **"List of home appliances" was a separate article** until 6 May 2024, so its earlier views belong to a different page. The figures in brackets leave it out. It was found by checking the four largest suspicious titles, so smaller cases may remain.
- **Signify passes only because its 2018 figure is close to zero.** Its article did not exist then.
- **Redirects to one section of an article** would add 1.3% at most, and are not counted.
- **Step 3's verdicts stay the same.** The neighbours' own redirects were not counted, though, so that comparison is slightly uneven.

The blind test has not changed. Run it with `python -m samples.validation.redirect_views`. Results for all 31 topics are in `samples/validation/redirect_views_result.json`.

### Now on the dashboard

The trend charts and the monthly table include these views since 2026-12-28. The rule for each name is in `samples/validation/dashboard_redirects.py`:

- **Section redirects are left out**, as above.
- **Names that were an article of their own for a week or more since 2018 are left out**, because some of their views were for a different page. The page history of all 183 names with 500 views or more was read. Five are left out: List of home appliances, Philips Design, Green Book (CD standard), Peter Wennink and The Real Cost.
- **Smaller names are added without that check.** Together they are under 0.4% of any topic's views.

This differs slightly from the table above, which leaves out nothing but section redirects. Home appliance gains 21% instead of 69%, and CD-i 4% instead of 6%.

In the monthly table, Compact disc now ranks just above Philips in August 2026 (54,051 against 53,938 views). Without the other names it was 45,010 against 52,015. The table includes bots, so a gap this small says nothing about readers.

- **Some names led to a different article for part of the time.** Those months are left out; see the next section.
- **Steps 2 and 3 still use the main titles only**, so their results stay as first recorded.
- **In `wikipedia_attention.csv` the recorded views are unchanged.** The added views are in their own column, and so are the views that a main title sent elsewhere (`misdirected_views`).
- **Steps 2 and 3 also still count the misdirected views** of "ASML" and "Philips Lighting". They were rerun without those views on 2026-12-29, as a separate result; see "Steps 2 and 3 again" at the end.

### Did the names always lead to the same topic?

**Mostly yes. Two topics pass the limit for "affected": ASML Holding and Signify N.V.** The limits are the ones used above: 5% of the views, or 5 points on the 2018 to 2026 change. No topic changes direction.

Every main title was checked, and every added name with 500 views or more. Without the months in which a name led elsewhere:

| Topic | Views removed | Change now | Change without them | Affected |
|---|---|---|---|---|
| ASML Holding | 3.0% | +409% | +417% | **Yes** |
| Signify N.V. | 2.6% | +974% | no figure | **Yes** |
| CPAP | 2.9% | -71% | -67% | No |
| Home appliance | 1.2% | -38% | -36% | No |
| Lumileds | 1.3% | -57% | -57% | No |
| Cassette tape | 0.1% | -14% | -14% | No |
| Compact disc | 0.1% | -28% | -28% | No |
| CD-i | 0.3% | +12% | +14% | No |

| Name | Led to | When (since 2018) |
|---|---|---|
| ASML | a list of meanings | 24 May 2018 to 28 March 2026 |
| CPAP | a list of meanings | until 29 March 2020 |
| Philips Lighting | Philips | until 19 February 2021 |
| Color Kinetics | Philips | until 25 March 2021 |
| Domestic appliance | Major appliance | until 20 January 2026 |
| Electrical appliance, Electric appliances | Small appliance | until 6 May 2020 |
| Luxeon | Philips | 18 January 2019 to 18 April 2024 |
| DTS-CD | 5.1 Music Disc | until 4 September 2023 |
| Green Book (CD-interactive standard) | Green Book (CD standard), then a separate article | until 10 October 2019 |
| Eight cassette names | Audiotape, or the separate article Cassette (format) | parts of 2025 and 2026 |

- **Signify has no 2018 figure without them.** What was counted for 2018 were visits to the Philips page. This confirms the advice not to compare it before and after January 2021.
- **A list of meanings is not a different topic for every reader.** Many who looked up "ASML" probably wanted the company. The views are removed because we cannot tell.

**The dashboard now leaves these months out**, since 2026-12-28. A month counts as misdirected even if the name led elsewhere for one day of it. Signify is blank for August 2018, and its chart starts in January 2021. "Change now" in the table above means before this correction.

**How it was checked.** Three sources, because each one misses something:

1. **Page IDs** in Wikimedia's monthly "pageview complete" files (CC0) say which page readers reached. All 227 names were looked up in August 2018 and August 2026. The views matched the API in all 454 cases.
2. **Page histories** give the dates in between. They follow a page when it is moved, so they can describe the wrong title. This happened for ASML and CPAP.
3. **The move log** dates those two.

Wherever they could be compared, the page IDs and the page histories agree on whether a name led to its topic.

**Corrected on 2026-12-29:** the Green Book name was missed at first, because the article it led to now belongs to the CD-i topic. The check judged an old view by where the name leads today. It now treats every former article as a different page. No other name was affected.

**Limits**

- Page IDs were read for two months only. In between, the dates rest on histories and the log.
- Where "Cassette tape" led from February to May 2025 is not known, because that page was deleted. This is outside the months compared.
- The main titles and the two dates from the log were added after the first run. The limits did not change.

The scripts are `samples/validation/redirect_page_ids.py` and `redirect_targets.py`.

## Is step 4 needed?

**Not on this evidence.** Steps 1 to 3 found missed names, a new article and shared falls. Cleaner edit counts, views by country and dispute scores would not fix any of these.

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
- The dashboard now says so under the Signify chart and the monthly table.
- **Feike Sijbesma has the same problem.** The page was a redirect until 16 March 2018, so the +369% change from 2018 to 2026 is overstated. The dashboard now says so under the chart.
- No other topic was found with it. All 32 articles were checked for their creation date, and all 31 topics for a lasting jump to four times the earlier views or more. Only Signify, Feike Sijbesma and Peter Navarro had one, and Navarro's follows news coverage. A smaller jump could have been missed.

**How it works:** each month is compared with the median of the 12 months before it. The alarm level comes from 2021-05 to 2023-12, and is tested on 2024-01 to 2026-11.

**Limits:**
- The alarm level rests on only 32 months per topic, so results for a single topic are rough.
- Real events in the test months count as false alarms, so the true false-alarm rate is lower.
- Only rises were tested, not falls or slow trends.

Run it with `python -m samples.validation.planted_jumps`. Results for each topic are in `samples/validation/planted_jumps_result.json`.

## Step 3: is a topic falling, or its whole field?

Rule written 2026-12-28, before any neighbour views were fetched.

**What the paper does.** Kämpf and others (2015, [doi:10.1371/journal.pone.0141892](https://doi.org/10.1371/journal.pone.0141892), CC BY) was read in full. It divides a topic's views by the average views of the articles linked to it. It covers 42 articles on one software market, for 2009 to 2011, and says its results could not be checked against other sources in numbers. So it offers an idea, not proof that the method works.

**What we do differently**

| Paper | Here | Why |
|---|---|---|
| Every linked article | The 20 linked articles readers click between most | Many links are rarely used |
| Average views of the neighbours | The spread of the neighbours' own changes | One very popular article would decide an average |
| Several languages | English only | Our other data is English only |

**Topics:** Philips, Respironics, Sleep apnea, CPAP and ASML Holding.

**Choosing neighbours**
1. Take articles with clicks to or from the topic in both August 2018 and August 2024, our two sampling months. Each month counts equally.
2. Leave out our own tracked titles, people, disambiguation pages, and titles that are no longer articles.
3. Keep the 20 most clicked.
4. Drop any without views in every month from January to November 2018, because a new article looks like a rise.

People were left out after a first list, seen without any view numbers, included celebrities whose deaths were linked to sleep apnea. Their views follow news about them, not the field.

**The rule.** Compare the change in share of Wikipedia traffic, January to November 2018 against January to November 2026:
- below the 10th percentile of the neighbours: **fell more than its field**
- above the 90th percentile: **rose more than its field**
- in between: **moved with its field**
- fewer than 10 neighbours: **no verdict**

**Limits known in advance**
- Our topics' own changes were already known when this rule was written. The neighbours' were not.
- Neighbours are chosen by clicks, so popular articles are favoured.
- An article that lost readers and stopped being clicked by 2024 cannot be chosen, which may make the field look healthier than it was.
- Sleep apnea and CPAP share some neighbours, so their verdicts are not independent.
- One topic in five would fall outside the middle 80% by chance alone.

### Result

**Philips, Sleep apnea and CPAP moved with their fields. ASML rose far more than its field.**

| Topic | Change | Typical neighbour | Middle 80% of neighbours | Verdict |
|---|---|---|---|---|
| Philips | -22% | -32% | -71% to +14% | Moved with its field |
| Sleep apnea | -63% | -62% | -72% to -55% | Moved with its field |
| CPAP | -70% | -59% | -83% to -16% | Moved with its field |
| ASML Holding | +407% | -28% | -57% to +76% | **Rose more than its field** |
| Respironics | -49% | - | - | No verdict: one neighbour |

Changes are in share of all Wikipedia traffic. Total traffic itself fell 17% between the two periods.

- **Sleep apnea is the clearest case.** Every neighbour fell by 50% or more, so its fall says nothing particular about sleep apnea.
- **Philips and CPAP are weaker results.** Their neighbours vary so much that only a very large difference would have shown. "Moved with its field" means no difference was found, not that there is none.
- **ASML's rise is not a new article.** Its views grow every year from 2018 to 2025, with no gap. ASM International, its former parent, rose 259%.
- **Some neighbours are poor matches**, such as ASAP Mob for sleep apnea and Concorde for CPAP. They were kept because the rule was already set.
- This does not say why a field fell. Fewer people reaching Wikipedia, or fewer people interested, would look the same.

Run it with `python -m samples.validation.neighbours`. Each neighbour's change is in `samples/validation/neighbours_result.json`.

## Steps 2 and 3 again, without the misdirected views

**The conclusions hold.** Both checks were rerun on 2026-12-29 without the months in which "ASML" and "Philips Lighting" led to other articles. The rules and limits are the same, and the first results above stay as recorded.

| Check | Topics that changed | What changed |
|---|---|---|
| Planted jumps | 2 of 31 | ASML Holding: the smallest rise we would notice is the same (double for one month, +50% for six). Signify N.V.: now left out |
| Neighbours | 1 of 5 | ASML Holding: +407% becomes +414%, and it still rose more than its field |

- **Signify drops out of the planted-jump check**, because it has no views of its own before January 2021. Its first result came from the jump when the article was created, so it said nothing about interest.
- **The averages look slightly better only because Signify left.** A doubling in one month is now found 90% of the time instead of 88%. The method did not improve.
- **The alarm is reliable for 15 of 30 topics** for single months, and 21 of 30 for six months.

Run it with `python -m samples.validation.recheck_misdirected`. The result is in `samples/validation/recheck_misdirected_result.json`.
