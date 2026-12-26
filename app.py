from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st
from sklearn.base import clone
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.model_selection import train_test_split
from wordcloud import STOPWORDS, WordCloud

from src.data.preprocessing import preprocess
from src.data.prompt_guard import PromptRejected, validate_prompt
from src.models.predict import load_model, predict
from src.models.train import train_model
from src.monitoring.drift import data_drift, model_drift

st.set_page_config(page_title="SocialPulse AI Lab", page_icon="📊", layout="wide")
st.markdown("""
<style>
.stApp { background: #f4f6f1; }
[data-testid="stMetric"] { background: white; border: 1px solid #d7dfd2; padding: 14px; border-radius: 8px; }
h1, h2, h3 { color: #173b35; }
</style>
""", unsafe_allow_html=True)


def chart_sentiment_counts(frame: pd.DataFrame) -> None:
    counts = frame["sentiment"].value_counts().reindex(["positive", "neutral", "negative"], fill_value=0)
    fig, axis = plt.subplots(figsize=(7, 3.5))
    bars = axis.bar(counts.index.str.title(), counts.values, color=["#0e7c66", "#e0a458", "#c94c4c"])
    axis.set_title("Labeled Reddit posts by sentiment")
    axis.set_xlabel("Sentiment class")
    axis.set_ylabel("Number of posts")
    axis.grid(axis="y", alpha=0.25)
    axis.bar_label(bars, padding=3)
    fig.tight_layout()
    st.pyplot(fig, clear_figure=True)


def metric_card(label: str, value: str, help_text: str) -> None:
    st.metric(label, value, help=help_text)


st.title("SocialPulse AI Lab")
st.caption("A practical Reddit sentiment dashboard: business KPIs, model quality, NLP signals, and monitoring.")

model_path = Path("artifacts/model.joblib")
data_path = Path("data/raw/philips_social.csv")
static_path = Path("data/static/reddit_posts.csv")
if not data_path.exists():
    data_path = static_path
if not model_path.exists() and data_path.exists():
    with st.spinner("Preparing the classroom model from the bundled Reddit dataset..."):
        train_model(pd.read_csv(data_path), model_path)
if not model_path.exists() or not data_path.exists():
    st.error("No dataset is available. Run `python -m src.data.ingestion --static` first.")
    st.stop()

model = load_model(model_path)
data = preprocess(pd.read_csv(data_path))
if "sentiment" not in data:
    st.error("The dataset needs a sentiment column for this dashboard.")
    st.stop()

data["predicted_sentiment"] = model.predict(data["text_clean"])
data["confidence"] = model.predict_proba(data["text_clean"]).max(axis=1)
reference = data.iloc[: max(1, len(data) // 2)].copy()
current = data.iloc[max(1, len(data) // 2):].copy()
reference_predictions = pd.Series(reference["predicted_sentiment"])
current_predictions = pd.Series(current["predicted_sentiment"])

tab_prediction, tab_model, tab_data, tab_features = st.tabs([
    "1. Prediction & KPIs", "2. Model evaluation & drift", "3. Data drift & NLP", "4. Feature importance"
])

with tab_prediction:
    st.subheader("Executive snapshot")
    positive_share = (data["sentiment"] == "positive").mean()
    negative_share = (data["sentiment"] == "negative").mean()
    average_confidence = data["confidence"].mean()
    first, second, third, fourth = st.columns(4)
    with first: metric_card("Posts analyzed", f"{len(data):,}", "Rows in the current Reddit dataset")
    with second: metric_card("Positive share", f"{positive_share:.1%}", "Share of labeled posts marked positive")
    with third: metric_card("Negative share", f"{negative_share:.1%}", "Share of labeled posts marked negative")
    with fourth: metric_card("Avg. confidence", f"{average_confidence:.1%}", "Mean probability of the predicted class")
    left, right = st.columns([1.2, 1])
    with left:
        chart_sentiment_counts(data)
    with right:
        st.subheader("View posts")
        sentiment_filter = st.multiselect("Sentiment filter", ["positive", "neutral", "negative"], default=["positive", "neutral", "negative"])
        visible = data[data["sentiment"].isin(sentiment_filter)]
        columns = [column for column in ["text", "sentiment", "confidence", "subreddit", "score", "permalink"] if column in visible]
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
            second.metric("Confidence", f"{result['confidence']:.1%}")

with tab_model:
    st.subheader("Model evaluation")
    st.write("Metrics are calculated on a stratified holdout set, not on the data used to fit the model.")
    train_text, test_text, train_label, test_label = train_test_split(
        data["text_clean"], data["sentiment"], test_size=0.25, random_state=42, stratify=data["sentiment"]
    )
    evaluation_model = clone(model).fit(train_text, train_label)
    predictions = evaluation_model.predict(test_text)
    report = classification_report(test_label, predictions, output_dict=True, zero_division=0)
    first, second, third = st.columns(3)
    with first: metric_card("Accuracy", f"{accuracy_score(test_label, predictions):.1%}", "Correct predictions divided by holdout rows")
    with second: metric_card("Macro F1", f"{f1_score(test_label, predictions, average='macro'):.1%}", "Average F1 across sentiment classes")
    with third: metric_card("Holdout rows", f"{len(test_label)}", "Rows reserved for evaluation")
    left, right = st.columns(2)
    with left:
        matrix = confusion_matrix(test_label, predictions, labels=evaluation_model.classes_)
        fig, axis = plt.subplots(figsize=(5, 4))
        sns.heatmap(matrix, annot=True, fmt="d", cmap="Greens", cbar=False, ax=axis,
                    xticklabels=[label.title() for label in evaluation_model.classes_],
                    yticklabels=[label.title() for label in evaluation_model.classes_])
        axis.set_title("Holdout confusion matrix")
        axis.set_xlabel("Predicted sentiment")
        axis.set_ylabel("Actual sentiment")
        fig.tight_layout(); st.pyplot(fig, clear_figure=True)
    with right:
        per_class = pd.DataFrame(report).T.loc[[label for label in evaluation_model.classes_], ["precision", "recall", "f1-score"]]
        fig, axis = plt.subplots(figsize=(6, 4))
        per_class.plot.bar(ax=axis, color=["#0e7c66", "#e0a458", "#c94c4c"])
        axis.set_title("Precision, recall, and F1 by class")
        axis.set_xlabel("Sentiment class")
        axis.set_ylabel("Score (0 to 1)")
        axis.set_ylim(0, 1.05); axis.tick_params(axis="x", rotation=0); axis.legend(title="Metric")
        fig.tight_layout(); st.pyplot(fig, clear_figure=True)
    st.subheader("Model drift")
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
