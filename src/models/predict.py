from __future__ import annotations
from pathlib import Path
import joblib
from src.data.preprocessing import clean_text

MIN_KNOWN_WORDS = 0.5


def load_model(path: str | Path = "artifacts/model.joblib"):
    return joblib.load(path)


def known_word_share(cleaned: str, model) -> float:
    """Share of the words in the text that the model saw in training."""
    vectorizer = model.named_steps["tfidf"]
    words = vectorizer.build_tokenizer()(cleaned)
    return sum(word in vectorizer.vocabulary_ for word in words) / len(words) if words else 0.0


def predict(text: str, model=None, model_path: str = "artifacts/model.joblib") -> dict:
    model = model or load_model(model_path)
    cleaned = clean_text(text)
    label = str(model.predict([cleaned])[0])
    probabilities = model.predict_proba([cleaned])[0]
    known = known_word_share(cleaned, model)
    warning = None
    if known < MIN_KNOWN_WORDS:
        warning = f"The model knows only {known:.0%} of the words in this text, so the result is unreliable."
    return {"sentiment": label, "confidence": float(max(probabilities)), "text": text,
            "known_word_share": known, "warning": warning}
