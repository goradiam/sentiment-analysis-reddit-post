# What caused the Philips peaks?

Checked 2026-12-28 for the three largest Philips jumps in `data/static/wikipedia_trends.csv`. One has a likely cause. For the other two, no cause was found, and none is guessed.

| Peak | Days | Cause | Confidence |
|---|---|---|---|
| August 2018 | 20 to 30 August | Not found | None |
| June 2020 | 17 to 24 June | India's boycott of Chinese goods | Likely |
| March 2023 | 2 to 10 March | Not found | None |

## June 2020: likely the boycott of Chinese goods in India

- **Timing.** The clash in the Galwan Valley was on 15 June. On 17 June a traders' body published a list of more than 500 Chinese products to boycott ([Oneindia](https://www.oneindia.com/india/traders-body-releases-list-of-500-items-to-be-boycotted-from-china-3106540.html)). The jump began the same day. That report also says searches for lists of Chinese products were at the top of Google.
- **Place.** The rise was in India:

| Views from India | 10 June | 18 June |
|---|---|---|
| Philips | 1,155 | 4,156 |
| Panasonic | 736 | 2,938 |
| Lenovo | 2,065 | 14,359 |
| List of mobile phone brands by country | 30,351 | 225,781 |

  Philips views from the United States went from 638 to 890.
- **Route.** Clicks to Philips from search engines rose from 48,599 in May to 72,389 in June. Clicks from "List of mobile phone brands by country" rose from 414 to 1,152, and from "List of headphone manufacturers" from 264 to 668.

Taken together, people in India were probably checking whether Philips is a Chinese brand. That reason is an inference: no source says so about Philips directly. It also means this peak was **not** interest in Philips products.

## August 2018: not found

- Clicks with no recorded source rose from 10,235 in July to 58,165. Search rose only from 29,447 to 32,586.
- On 20 and 21 August, 86% to 89% of views were on phones.
- On 21 August only about 2,000 of 10,133 views were in countries with enough readers to be published (United States 1,031, India 925). The rest were spread thinly or came from places Wikimedia does not publish.
- An app, a messaging link or hidden bots would all fit. Wikimedia could not separate hidden bots before 2020.
- No Philips announcement was found for 20 August.

## March 2023: not found

- Clicks from search engines rose from 21,935 in February to 51,715.
- Views rose in several countries at once, including India, the United Kingdom and the United States, and on several language editions.
- Gerard Philips, Philips (family) and Signify rose slightly on some of the same days. Panasonic, Sony and Siemens did not, so it was about Philips and not electronics in general.
- Philips announcements found for that month came later, or were too small to explain it.

## Article edits around the three peaks (checked 2026-12-30)

![Daily views around the three peaks](peak_periods.png)

`peak_periods.py` draws the chart and saves daily views and edits (`peak_periods.json`).

| Peak | Edits in the window | What they show |
|---|---|---|
| August 2018 | 5 | No news added. Two maintenance edits on 21 August, the peak day, after the rise had begun; one sponsorship update on 30 August |
| June 2020 | 15 | Routine clean-up. No edit about China, India or a boycott was seen |
| March 2023 | 30 | Acquisitions, history and names added on 22 February, a week before the rise; small changes afterwards. No news of March 2023 was seen |

**Events:** for August 2018 and March 2023, neither the article's content nor any independent source found so far points to an event. For June 2020, a news source reports the boycott, but it does not name Philips, so the link stays "likely".

**No cause changes.** The edits were judged from their section names and size, and the edit comments as first read; the text of each change was not compared. The August 2018 window also ends with another jump, 7,192 views on 10 September, which has not been looked into.

## Signify, January 2021: the article is new

Wikipedia's log shows "Signify (company)" was created on 26 January 2021 and moved to "Signify N.V." on 13 September 2022. "Philips Lighting" was only a redirect before that. The jump is not growing interest.

## Feike Sijbesma, March 2018: the article is new

The page history shows a redirect to "DSM (company)" from 22 May 2016. It became an article on 16 March 2018. The rise in the first months of 2018 is not growing interest.

## Sources and limits

- Daily views: Wikimedia pageviews API, `agent=user`.
- Routes: monthly English Wikipedia clickstream files, which cover all of a month and leave out small counts.
- Countries: Wikimedia's differentially private daily pageviews by country. Noise is added on purpose, so each figure is accurate to about 90 views, and small counts are not published. The 2017 to 2023 files publish only counts above 450.
- These figures were read once by hand and are not rebuilt by a script.
