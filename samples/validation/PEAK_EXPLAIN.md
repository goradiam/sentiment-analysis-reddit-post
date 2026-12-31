# What Wikimedia's own data says about three Philips peaks

**Do not merge.** This stays on its own branch and is not to be merged into `main`. To lift this, delete this paragraph.

Run on 2026-12-30 with `peak_explain.py`. The rules are in that file and were committed before the run; none was changed afterwards. Some August 2018 and June 2020 figures had been seen earlier, so those two are not a blind test.

| Peak | How the extra readers arrived | Linked pages that rose | Competitors | Answer |
|---|---|---|---|---|
| August 2018 | No recorded source (+47,930 clicks) | 0 of 20 | Flat (1.02 to 1.07) | Philips rose alone |
| June 2020 | Search engines (+23,790) | 1 of 20: the list of mobile phone brands | Sony 1.43, Panasonic 1.74, Siemens 0.99 | Philips rose alone, by the rules |
| March 2023 | Search engines (+29,780) | 9 of 20, mostly Philips people and companies | Flat (1.01 to 1.09) | Shared with linked pages |

## What it means
- **August 2018:** nothing around the article moved. That fits automated traffic, an app or a shared link; it does not show which.
- **March 2023:** interest in Philips as a whole, not in electronics. It points to something outside about Philips, and does not say what.
- **June 2020, the test case:** the tool found the search route and the list of phone brands, which match the outside explanation. It **missed** that competitors rose too: only one control passed 1.5 where the rule needs two.

**Caution on March 2023 (added after the run):** readers click from Philips to these pages. That month, clicks from Philips made up 59% of Gerard Philips views, 46% of Frans van Houten and 44% of Anton Philips. So "linked pages rose too" may largely be spill-over from the Philips peak, not a separate sign of an outside cause.

## Limits
It names no event. Click files are monthly and leave out pairs with fewer than 10 clicks. One test case cannot show how often the tool is right.
