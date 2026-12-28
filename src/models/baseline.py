"""VADER word-list baseline (MIT licence): the score a trained model has to beat.

It needs no training. The cut-offs are the ones its authors recommend.
"""
from __future__ import annotations
from functools import lru_cache
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

CUT_OFF = 0.05


@lru_cache(maxsize=1)
def _analyzer() -> SentimentIntensityAnalyzer:
    return SentimentIntensityAnalyzer()


def word_list_sentiment(text: str) -> str:
    """Label one text. Pass the original text: VADER uses capitals, punctuation and emoji."""
    score = _analyzer().polarity_scores(str(text))["compound"]
    if score >= CUT_OFF:
        return "positive"
    return "negative" if score <= -CUT_OFF else "neutral"


def word_list_accuracy(texts, labels) -> float:
    hits = [word_list_sentiment(text) == label for text, label in zip(texts, labels, strict=True)]
    return sum(hits) / len(hits)
