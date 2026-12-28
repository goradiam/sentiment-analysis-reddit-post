from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st
from wordcloud import STOPWORDS, WordCloud

from src.data.preprocessing import preprocess
from src.data.prompt_guard import PromptRejected, validate_prompt
from src.data.validation import validate_frame
from src.models.baseline import word_list_accuracy
from src.models.crossval import cross_validate, held_out_predictions
from src.models.predict import load_model, predict
from src.models.train import build_model, train_model
from src.monitoring.drift import data_drift, model_drift

st.set_page_config(page_title="SocialPulse AI Lab", page_icon="📊", layout="wide")
st.markdown("""
<style>
.stApp { background: #f4f6f1; }
[data-testid="stMetric"] { background: white; border: 1px solid #d7dfd2; padding: 14px; border-radius: 8px; }
h1, h2, h3 { color: #173b35; }
</style>
""", unsafe_allow_html=True)


TREND_START, TREND_END = pd.Timestamp("2017-12-01"), pd.Timestamp("2027-01-01")
BOT_FILTER_START = pd.Timestamp("2020-05-01")  # Wikimedia began separating automated traffic
MIN_DRIFT_ROWS = 50  # per period; below this a drift chart is mostly noise


@st.cache_data(show_spinner="Checking the model on posts it has not seen...")
def evaluate_labelled(texts: list[str], cleaned: list[str], labels: list[str]) -> dict:
    """Cross-validated scores and held-out predictions for labelled posts."""
    predicted, confidence = held_out_predictions(build_model, cleaned, labels)
    return {"scores": cross_validate(build_model, cleaned, labels, permutations=0),
            "word_list": word_list_accuracy(texts, labels),
            "predicted": predicted.tolist(), "confidence": confidence.tolist()}


def chart_sentiment_counts(frame: pd.DataFrame) -> None:
    counts = frame["predicted_sentiment"].value_counts().reindex(["positive", "neutral", "negative"], fill_value=0)
    fig, axis = plt.subplots(figsize=(7, 3.5))
    bars = axis.bar(counts.index.str.title(), counts.values, color=["#0e7c66", "#e0a458", "#c94c4c"])
    axis.set_title("Posts by predicted sentiment")
    axis.set_xlabel("Sentiment class")
    axis.set_ylabel("Number of posts")
    axis.grid(axis="y", alpha=0.25)
    axis.bar_label(bars, padding=3)
    fig.tight_layout()
    st.pyplot(fig, clear_figure=True)


def chart_trend(series: pd.DataFrame, topic: str, notes: pd.DataFrame) -> None:
    """One topic on its own scale, with a fixed time axis so the charts line up.

    Months with a note are numbered on the chart and explained below it."""
    fig, axis = plt.subplots(figsize=(10, 2.4))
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
    axis.grid(axis="y", alpha=0.25)
    axis.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); st.pyplot(fig, clear_figure=True)
    lines = []
    for number, note in enumerate(notes.itertuples(), start=1):
        heading = f"**{note.month:%B %Y}" + (" (likely cause):**" if note.status == "likely" else ":**")
        lines.append(f"{number}. {heading} {note.note}" + (f" [Source]({note.source})" if note.source else ""))
    if lines:
        st.markdown("\n".join(lines))


def metric_card(label: str, value: str, help_text: str) -> None:
    st.metric(label, value, help=help_text)


st.title("SocialPulse AI Lab")
st.caption("A practical Reddit sentiment dashboard: business KPIs, model quality, NLP signals, and monitoring.")

model_path = Path("artifacts/model.joblib")
data_path = Path("data/raw/philips_social.csv")
static_path = Path("data/static/reddit_posts.csv")
attention_path = Path("data/static/wikipedia_attention.csv")
trends_path = Path("data/static/wikipedia_trends.csv")
peak_notes_path = Path("data/static/wikipedia_peak_notes.csv")
if not data_path.exists():
    data_path = static_path
if not model_path.exists() and data_path.exists():
    with st.spinner("Preparing the classroom model from the bundled Reddit dataset..."):
        training = pd.read_csv(data_path)
        train_model(training if "sentiment" in training else pd.read_csv(static_path), model_path)
if not model_path.exists() or not data_path.exists():
    st.error("No dataset is available. Run `python -m src.data.ingestion --static` first.")
    st.stop()

model = load_model(model_path)
data = preprocess(pd.read_csv(data_path))
labelled = "sentiment" in data and bool(data["sentiment"].notna().all())
data = validate_frame(data, require_labels=labelled)
if labelled:
    # The saved model has seen these posts, so show predictions made without them.
    evaluation = evaluate_labelled(data["text"].tolist(), data["text_clean"].tolist(), data["sentiment"].tolist())
    data["predicted_sentiment"], data["confidence"] = evaluation["predicted"], evaluation["confidence"]
    scores = evaluation["scores"]
    st.warning(
        f"Teaching demo. On posts it has not seen, the model is right about {scores['accuracy']:.0%} of the time "
        f"(likely range {scores['accuracy_low']:.0%} to {scores['accuracy_high']:.0%}, from {scores['rows']} posts). "
        "Do not use it to judge real opinion."
    )
else:
    evaluation = None
    data["predicted_sentiment"] = model.predict(data["text_clean"])
    data["confidence"] = model.predict_proba(data["text_clean"]).max(axis=1)
    st.warning("These posts have no labels, so the accuracy of the predictions below is unknown.")
if "created_at" in data:
    data = data.sort_values("created_at", kind="stable").reset_index(drop=True)
reference = data.iloc[: max(1, len(data) // 2)].copy()
current = data.iloc[max(1, len(data) // 2):].copy()
reference_predictions = pd.Series(reference["predicted_sentiment"])
current_predictions = pd.Series(current["predicted_sentiment"])

tab_prediction, tab_model, tab_data, tab_features, tab_wiki = st.tabs([
    "1. Prediction & KPIs", "2. Model evaluation & drift", "3. Data drift & NLP", "4. Feature importance",
    "5. Wikipedia attention"
])

with tab_prediction:
    st.subheader("Executive snapshot")
    positive_share = (data["predicted_sentiment"] == "positive").mean()
    negative_share = (data["predicted_sentiment"] == "negative").mean()
    average_confidence = data["confidence"].mean()
    first, second, third, fourth = st.columns(4)
    with first: metric_card("Posts analyzed", f"{len(data):,}", "Rows in the current Reddit dataset")
    with second: metric_card("Predicted positive", f"{positive_share:.0%}", "Share of posts the model calls positive")
    with third: metric_card("Predicted negative", f"{negative_share:.0%}", "Share of posts the model calls negative")
    with fourth: metric_card("Avg. confidence", f"{average_confidence:.0%}", "Mean probability of the predicted class. A three-way guess would be 33%")
    left, right = st.columns([1.2, 1])
    with left:
        chart_sentiment_counts(data)
    with right:
        st.subheader("View posts")
        sentiment_filter = st.multiselect("Sentiment filter", ["positive", "neutral", "negative"], default=["positive", "neutral", "negative"])
        visible = data[data["predicted_sentiment"].isin(sentiment_filter)]
        columns = [column for column in ["text", "predicted_sentiment", "sentiment", "confidence", "subreddit", "score", "permalink"] if column in visible]
        st.dataframe(visible[columns].head(30), use_container_width=True, hide_index=True)
    st.divider()
    st.subheader("Try a new Reddit post")
    text = st.text_area("Post text", "The Philips airfryer is fantastic and easy to clean!", height=100)
    if st.button("Run sentiment prediction", type="primary"):
        try:
            cleaned_text = validate_prompt(text)
        except PromptRejected as error:
            st.warning(f"This text was not analysed: {error}.")
        else:
            result = predict(cleaned_text, model=model)
            first, second = st.columns(2)
            first.metric("Predicted sentiment", result["sentiment"].title())
            second.metric("Confidence", f"{result['confidence']:.0%}")
            if result["warning"]:
                st.warning(result["warning"])

with tab_model:
    st.subheader("Model evaluation")
    if evaluation is None:
        st.info("Add a sentiment column with labels to measure accuracy.")
    else:
        st.write("Every post is scored by models that did not train on it, repeated 20 times and averaged.")
        first, second, third, fourth = st.columns(4)
        with first: metric_card("Accuracy", f"{scores['accuracy']:.0%}", "Average share of correct predictions")
        with second: metric_card("Likely range", f"{scores['accuracy_low']:.0%} to {scores['accuracy_high']:.0%}", "Approximate 95% range for this number of posts")
        with third: metric_card("Word-list baseline", f"{evaluation['word_list']:.0%}", "VADER, which needs no training. The model should beat this")
        with fourth: metric_card("Negative posts found", f"{scores['recall_by_class'].get('negative', 0):.0%}", "Share of truly negative posts called negative")
        names = [name.title() for name in scores["classes"]]
        fig, axis = plt.subplots(figsize=(6, 3.5))
        sns.heatmap(pd.DataFrame(scores["confusion_share"]), annot=True, fmt=".0%", cmap="Greens", cbar=False,
                    vmin=0, vmax=1, ax=axis, xticklabels=names, yticklabels=names)
        axis.set_title("Where posts of each true class end up")
        axis.set_xlabel("Predicted sentiment")
        axis.set_ylabel("Actual sentiment")
        fig.tight_layout(); st.pyplot(fig, clear_figure=True)
    st.subheader("Model drift")
    if len(reference) < MIN_DRIFT_ROWS:
        st.info(f"Shown for teaching only: each period has about {len(reference)} posts, too few to show real drift.")
    drift = model_drift(reference_predictions, current_predictions)
    drift_frame = pd.DataFrame({"Reference period": drift["reference_distribution"], "Current period": drift["current_distribution"]}).fillna(0).reindex(["positive", "neutral", "negative"])
    fig, axis = plt.subplots(figsize=(8, 3.5))
    drift_frame.mul(100).plot.bar(ax=axis, color=["#5c677d", "#0e7c66"])
    axis.set_title("Predicted sentiment mix by monitoring period")
    axis.set_xlabel("Predicted sentiment class")
    axis.set_ylabel("Share of posts (%)")
    axis.tick_params(axis="x", rotation=0); axis.legend(title="Period"); fig.tight_layout(); st.pyplot(fig, clear_figure=True)

with tab_data:
    st.subheader("Data drift monitoring")
    st.write("The Kolmogorov-Smirnov test compares text-shape distributions between reference and current posts. A p-value below 0.05 is a drift signal.")
    if len(reference) < MIN_DRIFT_ROWS:
        st.info(f"Shown for teaching only: each period has about {len(reference)} posts, too few to show real drift.")
    results = data_drift(reference, current)
    drift_frame = pd.DataFrame(results).T
    drift_frame["status"] = drift_frame["drifted"].map({True: "Drift signal", False: "Stable"})
    drift_frame.index = drift_frame.index.str.replace("_", " ").str.title()
    st.dataframe(drift_frame.style.format({"statistic": "{:.3f}", "p_value": "{:.3f}"}), use_container_width=True)
    fig, axis = plt.subplots(figsize=(8, 3.5))
    axis.bar(drift_frame.index, drift_frame["statistic"], color="#0e7c66")
    axis.axhline(0.2, color="#c94c4c", linestyle="--", label="Illustrative alert line")
    axis.set_title("Data drift statistic by text feature")
    axis.set_xlabel("Text feature")
    axis.set_ylabel("KS statistic (0 to 1)")
    axis.tick_params(axis="x", rotation=35); axis.legend(); fig.tight_layout(); st.pyplot(fig, clear_figure=True)
    st.divider()
    st.subheader("NLP vocabulary cloud")
    words = " ".join(data["text_clean"].tolist())
    cloud = WordCloud(width=1100, height=420, background_color="white", colormap="GnBu", stopwords=STOPWORDS, collocations=False).generate(words)
    fig, axis = plt.subplots(figsize=(12, 4.5)); axis.imshow(cloud, interpolation="bilinear"); axis.axis("off"); fig.tight_layout(pad=0); st.pyplot(fig, clear_figure=True)
    st.caption("Larger words appear more often in the current Reddit post collection; frequency is not sentiment or importance.")

with tab_features:
    st.subheader("Feature importance")
    st.write("TF-IDF weights show which terms push the logistic regression decision toward each selected class.")
    vectorizer = model.named_steps["tfidf"]
    classifier = model.named_steps["classifier"]
    terms = vectorizer.get_feature_names_out()
    selected_class = st.selectbox("Sentiment class", classifier.classes_)
    class_index = list(classifier.classes_).index(selected_class)
    weights = classifier.coef_[class_index]
    positive_indices = weights.argsort()[-15:][::-1]
    negative_indices = weights.argsort()[:15]
    importance = pd.concat([
        pd.DataFrame({"term": terms[negative_indices], "weight": weights[negative_indices]}),
        pd.DataFrame({"term": terms[positive_indices], "weight": weights[positive_indices]}),
    ]).drop_duplicates("term").sort_values("weight")
    fig, axis = plt.subplots(figsize=(9, 7))
    colors = ["#c94c4c" if value < 0 else "#0e7c66" for value in importance["weight"]]
    axis.barh(importance["term"], importance["weight"], color=colors)
    axis.set_title(f"Top terms influencing {selected_class.title()} decisions")
    axis.set_xlabel("Logistic regression coefficient")
    axis.set_ylabel("TF-IDF term or phrase")
    axis.axvline(0, color="#173b35", linewidth=0.8); fig.tight_layout(); st.pyplot(fig, clear_figure=True)
    st.caption("Green terms support the selected class; red terms pull away from it. This is association, not causation.")

with tab_wiki:
    st.subheader("Which Philips-related topics people read about")
    st.write("Real monthly page views of English Wikipedia articles. This measures attention, not opinion: "
             "a topic can be widely read for good or bad reasons.")
    if not attention_path.exists():
        st.info("The Wikipedia table is missing. Run `python -m samples.validation.build_attention`.")
    else:
        attention = pd.read_csv(attention_path)
        months = sorted(attention["month"].unique())
        groups = st.multiselect("Topic groups", sorted(attention["group"].unique()), default=None,
                                placeholder="All groups")
        if groups:
            attention = attention[attention["group"].isin(groups)]
        month = st.selectbox("Month", months, index=len(months) - 1)
        chosen = attention[attention["month"] == month].nlargest(15, "views").sort_values("views")
        fig, axis = plt.subplots(figsize=(9, max(2.0, 0.4 * len(chosen) + 1)))
        bars = axis.barh(chosen["keyword"], chosen["views"], color="#0e7c66")
        axis.bar_label(bars, labels=[f"{value:,}" for value in chosen["views"]], padding=3)
        axis.set_title(f"Most-read topics, {month}")
        axis.set_xlabel("Page views in the month")
        axis.margins(x=0.12); fig.tight_layout(); st.pyplot(fig, clear_figure=True)
        table = attention.pivot(index="keyword", columns="month", values="views").sort_values(months[-1], ascending=False)
        st.write("Views by month")
        st.dataframe(table.style.format("{:,.0f}"), use_container_width=True)
        st.caption("Three separate Augusts, not a trend line. Views are not adjusted for changes in total Wikipedia "
                   "traffic and include bots, so compare topics within a month rather than one topic across months. "
                   "Source: Wikimedia pageviews (CC0).")
    if trends_path.exists():
        st.divider()
        st.subheader("How attention changed over time")
        trends = pd.read_csv(trends_path, parse_dates=["month"])
        topics = st.multiselect("Topics to compare", sorted(trends["keyword"].unique()),
                                default=["Philips", "Respironics", "Sleep apnea"], max_selections=6)
        peak_notes = pd.read_csv(peak_notes_path, parse_dates=["month"], keep_default_na=False)
        for topic in topics:
            chart_trend(trends[trends["keyword"] == topic], topic, peak_notes[peak_notes["keyword"] == topic])
        st.caption("Each chart has its own scale. Values are views per million views of English Wikipedia, so growth "
                   "or decline of Wikipedia itself is taken out. Known bots are left out, so these figures are lower than the "
                   "monthly table above. The dashed line marks May 2020: before it, hidden bots could not be separated. "
                   "Old and new article titles are added together. "
                   "A peak shows that people looked, not why; only the numbered ones have been looked into. Source: Wikimedia pageviews (CC0).")
