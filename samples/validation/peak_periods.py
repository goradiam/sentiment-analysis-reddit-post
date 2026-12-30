"""Daily views and article edits around the three largest Philips peaks, with one chart.

    python -m samples.validation.peak_periods --fetch   # six requests to Wikimedia
    python -m samples.validation.peak_periods           # redraw the chart from the saved data

Edit comments are not saved, only the section they name, so no editor names are stored.
"""
from __future__ import annotations

import argparse
import datetime
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request

import matplotlib.dates as mdates
import matplotlib.pyplot as plt

from samples.validation.pageview_comparison import HERE, USER_AGENT

# The window around each peak, and the peak days recorded in PEAKS.md.
PERIODS = {
    "August 2018": ("2018-08-01", "2018-09-10", "2018-08-20", "2018-08-30", "no cause found"),
    "June 2020": ("2020-06-01", "2020-07-05", "2020-06-17", "2020-06-24", "likely: boycott of Chinese goods in India"),
    "March 2023": ("2023-02-15", "2023-03-25", "2023-03-02", "2023-03-10", "no cause found"),
}
DATA, CHART = HERE / "peak_periods.json", HERE / "peak_periods.png"
VIEWS = "https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/Philips/daily/{0}/{1}"
API = "https://en.wikipedia.org/w/api.php?"


def get(url: str) -> dict:
    """One request. Waits as told when rate-limited, and gives up after six tries."""
    for attempt in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": USER_AGENT}), timeout=60) as reply:
                return json.load(reply)
        except urllib.error.HTTPError as error:
            if error.code != 429 or attempt == 5:
                raise
            time.sleep(int(error.headers.get("Retry-After") or 60) + 1)
    raise AssertionError("unreachable")


def section(comment: str) -> str:
    """The article section an edit comment names. The rest is dropped, as it can name editors."""
    found = re.match(r"/\* *(.*?) *\*/", comment)
    return found.group(1) if found else ""


def fetch() -> None:
    found = {}
    for name, (start, end, *_) in PERIODS.items():
        items = get(VIEWS.format(start.replace("-", ""), end.replace("-", "")))["items"]
        time.sleep(2)
        query = {"action": "query", "format": "json", "formatversion": 2, "prop": "revisions", "titles": "Philips",
                 "rvprop": "ids|timestamp|size|comment", "rvlimit": 500, "rvdir": "newer",
                 "rvstart": f"{start}T00:00:00Z", "rvend": f"{end}T23:59:59Z"}
        revisions = get(API + urllib.parse.urlencode(query))["query"]["pages"][0].get("revisions", [])
        time.sleep(2)
        found[name] = {"views": {f"{i['timestamp'][:4]}-{i['timestamp'][4:6]}-{i['timestamp'][6:8]}": i["views"] for i in items},
                       "edits": [{"revid": r["revid"], "timestamp": r["timestamp"], "size": r.get("size"),
                                  "section": section(r.get("comment", ""))} for r in revisions]}
    DATA.write_text(json.dumps(found, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def draw() -> None:
    data = json.loads(DATA.read_text(encoding="utf-8"))
    day = datetime.date.fromisoformat
    figure, axes = plt.subplots(len(PERIODS), 1, figsize=(10, 9))
    for axis, (name, (_, _, first, last, cause)) in zip(axes, PERIODS.items()):
        dates = [day(d) for d in data[name]["views"]]
        values = list(data[name]["views"].values())
        axis.axvspan(day(first), day(last), color="#e7ece9", zorder=0)
        axis.plot(dates, values, color="#0e7c66", linewidth=2)
        top = max(range(len(values)), key=values.__getitem__)
        axis.annotate(f"{values[top]:,} on {dates[top]:%d %b}", (dates[top], values[top]), xytext=(6, 2),
                      textcoords="offset points", fontsize=9)
        edited = sorted({day(e["timestamp"][:10]) for e in data[name]["edits"]})
        axis.plot(edited, [0] * len(edited), "|", color="#4a5550", markersize=12, markeredgewidth=1.5, clip_on=False)
        axis.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.MO))
        axis.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
        axis.set_title(f"{name}: {cause}", loc="left", fontsize=11)
        axis.set_ylim(0, max(values) * 1.2)
        axis.set_ylabel("Views a day", fontsize=9)
        axis.grid(axis="y", alpha=0.25)
        axis.spines[["top", "right"]].set_visible(False)
    figure.suptitle("Philips article: daily views by people around three peaks", x=0.01, ha="left")
    figure.text(0.01, 0.005, "Shaded: the peak days. Ticks on the baseline: days the article was edited. "
                "Before May 2020, hidden bots could not be separated. Source: Wikimedia (CC0).", fontsize=8)
    figure.tight_layout(rect=(0, 0.02, 1, 0.97))
    figure.savefig(CHART, dpi=150)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    if parser.add_argument("--fetch", action="store_true") and parser.parse_args().fetch:
        fetch()
    draw()
