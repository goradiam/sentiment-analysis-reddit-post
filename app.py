"""Dashboard: which Philips-related topics people read about on Wikipedia."""
import json
import os
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

# SUBJECT names another subject's folder; without it, the Philips tables are shown.
folder = Path(os.environ.get("SUBJECT") or "data/static")
settings_path = folder / "subject.json"
settings = json.loads(settings_path.read_text(encoding="utf-8")) if settings_path.exists() else {}
name = settings.get("name", "")

st.set_page_config(page_title=f"SocialPulse: {name} topics" if name else "SocialPulse: topics", page_icon="📊", layout="wide")
st.markdown("""
<style>
.stApp { background: #f4f6f1; }
h1, h2, h3 { color: #173b35; }
</style>
""", unsafe_allow_html=True)

TREND_START, TREND_END = pd.Timestamp("2017-12-01"), pd.Timestamp("2027-01-01")
BOT_FILTER_START = pd.Timestamp("2020-05-01")  # Wikimedia began separating automated traffic

attention_path = folder / "wikipedia_attention.csv"
trends_path = folder / "wikipedia_trends.csv"
peak_notes_path = folder / "wikipedia_peak_notes.csv"  # optional


def chart_trend(series: pd.DataFrame, topic: str, notes: pd.DataFrame) -> None:
    """One topic on its own scale, with a fixed time axis so the charts line up.

    Months with a note are numbered on the chart and explained below it."""
    fig, axis = plt.subplots(figsize=(10, 2.7))
    axis.plot(series["month"], series["per_million"], color="#0e7c66", linewidth=1.8)
    peak = series.loc[series["per_million"].idxmax()]
    axis.plot(peak["month"], peak["per_million"], "o", color="#c94c4c", markersize=6)
    axis.set_title(f"Peak: {peak['month']:%b %Y}, {peak['views']:,} views", loc="right", fontsize=9, color="#c94c4c")
    axis.axvline(BOT_FILTER_START, color="#8a948f", linestyle="--", linewidth=1)
    axis.set_xlim(TREND_START, TREND_END)
    axis.set_ylim(0, series["per_million"].max() * 1.25)
    for number, note in enumerate(notes.itertuples(), start=1):
        value = series.loc[series["month"] == note.month, "per_million"].iloc[0]
        axis.annotate(str(number), (note.month, value), xytext=(0, 7), textcoords="offset points",
                      ha="center", fontsize=10, fontweight="bold")
    axis.set_title(topic, loc="left", fontsize=11)
    axis.set_ylabel("Views per million", fontsize=9)
    axis.set_xlabel(f"Period covered: {series['month'].min():%B %Y} to {series['month'].max():%B %Y}", fontsize=9)
    axis.grid(axis="y", alpha=0.25)
    axis.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); st.pyplot(fig, clear_figure=True)
    lines = []
    for number, note in enumerate(notes.itertuples(), start=1):
        heading = f"**{note.month:%B %Y}" + (" (likely cause):**" if note.status == "likely" else ":**")
        lines.append(f"{number}. {heading} {note.note}" + (f" [Source]({note.source})" if note.source else ""))
    if lines:
        st.markdown("\n".join(lines))


st.title(f"Which {name} topics do people read about?" if name else "Which topics do people read about?")
st.write("Real monthly page views of English Wikipedia articles. This measures attention, not opinion: "
         "a topic can be widely read for good or bad reasons.")

st.subheader("Most-read topics")
if not attention_path.exists():
    st.info("The Wikipedia table is missing. Run `python -m samples.validation.build_attention`.")
else:
    attention = pd.read_csv(attention_path)
    attention["views"] += attention["redirect_views"] - attention["misdirected_views"]
    attention["views"] = attention["views"].where(attention["views"] > 0)  # no article yet: blank, not zero
    months = sorted(attention["month"].unique())
    groups = st.multiselect("Topic groups", sorted(attention["group"].unique()), default=None,
                            placeholder="All groups")
    if groups:
        attention = attention[attention["group"].isin(groups)]
    month = st.selectbox("Month", months, index=len(months) - 1)
    chosen = attention[attention["month"] == month].dropna(subset=["views"]).nlargest(15, "views").sort_values("views")
    fig, axis = plt.subplots(figsize=(9, max(2.0, 0.4 * len(chosen) + 1)))
    bars = axis.barh(chosen["keyword"], chosen["views"], color="#0e7c66")
    axis.bar_label(bars, labels=[f"{value:,.0f}" for value in chosen["views"]], padding=3)
    axis.set_title(f"Most-read topics, {month}")
    axis.set_xlabel("Page views in the month")
    axis.margins(x=0.12); fig.tight_layout(); st.pyplot(fig, clear_figure=True)
    table = attention.pivot(index="keyword", columns="month", values="views").sort_values(months[-1], ascending=False)
    st.write("Views by month")
    st.dataframe(table.style.format("{:,.0f}", na_rep="–"), use_container_width=True)
    st.caption(settings.get("table_note", "") + "Source: Wikimedia pageviews (CC0).")
if trends_path.exists():
    st.divider()
    st.subheader("How attention changed over time")
    trends = pd.read_csv(trends_path, parse_dates=["month"])
    available = sorted(trends["keyword"].unique())
    default = [t for t in settings.get("default_topics", []) if t in available] or available[:3]
    topics = st.multiselect("Topics to compare", available, default=default, max_selections=6)
    peak_notes = (pd.read_csv(peak_notes_path, parse_dates=["month"], keep_default_na=False) if peak_notes_path.exists()
                  else pd.DataFrame(columns=["keyword", "month", "note", "status", "source"]))
    for topic in topics:
        chart_trend(trends[trends["keyword"] == topic], topic, peak_notes[peak_notes["keyword"] == topic])
    st.caption(f"The charts stop at {trends['month'].max():%B %Y}. " + settings.get("trend_note", "") +
               "Each chart has its own scale. Values are views per million views of English Wikipedia, so growth "
               "or decline of Wikipedia itself is taken out. Known bots are left out, so these figures are lower than the "
               "monthly table above. The dashed line marks May 2020: before it, hidden bots could not be separated. "
               "Old titles and other names for an article are added together, except in months when a name led to a different article. "
               "A peak shows that people looked, not why; only the numbered ones have been looked into. Source: Wikimedia pageviews (CC0).")
