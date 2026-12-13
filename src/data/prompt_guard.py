"""Regex-only screening for user-submitted text before it reaches the model.

Rules are deliberately simple and deterministic. They catch empty or symbol-only
input, control characters, markup/script injection, prompt-injection phrases,
flooding (repeated characters or words) and link spam. No ML classifier is used.
"""
from __future__ import annotations
import re

MAX_CHARS = 5000

RULES: list[tuple[str, re.Pattern]] = [
    ("control characters",
     re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")),
    ("script or embedded markup",
     re.compile(r"<\s*/?\s*(?:script|iframe|object|embed|svg|style)\b|javascript\s*:", re.IGNORECASE)),
    ("prompt-injection phrase",
     re.compile(
         r"\b(?:ignore|disregard|forget|override)\s+(?:all\s+|any\s+|the\s+|your\s+)?"
         r"(?:previous|prior|above|earlier|system)\s+(?:instructions?|prompts?|rules?|messages?)"
         r"|\b(?:reveal|show|print|leak)\s+(?:your\s+|the\s+)?(?:system\s+prompt|hidden\s+instructions?)"
         r"|\byou\s+are\s+now\s+(?:in\s+)?(?:developer|dan\b|jailbr\w*|unrestricted)"
         r"|</?\s*(?:system|assistant|user)\s*>"
         r"|\[/?INST\]|<\|im_(?:start|end)\|>",
         re.IGNORECASE)),
    ("repeated character flood",
     re.compile(r"([^\s])\1{19,}")),
    ("repeated word flood",
     re.compile(r"\b(\w+)(?:\s+\1\b){9,}", re.IGNORECASE)),
    ("link spam",
     re.compile(r"(?:https?://|www\.)\S+(?:\s+(?:https?://|www\.)\S+){4,}", re.IGNORECASE)),
    ("no words to analyse",
     re.compile(r"^[\W_]+$")),
]


class PromptRejected(ValueError):
    """Raised when submitted text fails screening."""


def screen_text(text: str, max_chars: int = MAX_CHARS) -> list[str]:
    """Return the names of every rule the text breaks (empty list means it passes)."""
    value = str(text).strip()
    if not value:
        return ["empty text"]
    if len(value) > max_chars:
        return [f"longer than {max_chars} characters"]
    return [name for name, pattern in RULES if pattern.search(value)]


def validate_prompt(text: str, max_chars: int = MAX_CHARS) -> str:
    """Return the stripped text if it passes, otherwise raise PromptRejected."""
    problems = screen_text(text, max_chars)
    if problems:
        raise PromptRejected("; ".join(problems))
    return str(text).strip()
