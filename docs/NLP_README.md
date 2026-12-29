# NLP in SocialPulse AI: approach, pros, cons and language support

This note describes the text-processing and modelling choices in the project, what each one is good for, what it costs, and which languages it actually handles.

> `main` keeps this code but ships no trained model. The demo model, its 24 invented posts and the sentiment dashboard are on the [`learning`](https://github.com/goradiam/sentiment-analysis-reddit-post/tree/learning) branch.

## 1. What the pipeline does

| Stage | Where | What it does |
|---|---|---|
| Input validation | `src/data/validation.py`, `src/data/prompt_guard.py` | Drops empty text and duplicates; rejects symbol-only input, control characters, markup, prompt-injection phrases, floods and link spam. |
| Cleaning | `src/data/preprocessing.py` → `clean_text()` | Regex: replaces URLs with `url`, mentions with `user`, removes `#` (keeps the hashtag word), collapses whitespace, lowercases. |
| Features | `TfidfVectorizer(ngram_range=(1, 2), max_features=10000)` | Unigrams and bigrams weighted by TF-IDF. |
| Classifier | `LogisticRegression(max_iter=1000, class_weight="balanced")` | Three classes: `positive`, `neutral`, `negative`. |
| Monitoring | `src/features/text_features.py`, `src/monitoring/drift.py` | Simple counts (characters, words, `!`, `?`, hashtags, mentions, URLs) and KS tests between reference and current periods. |

`configs/model_config.yaml` also lists a `transformer` block (`distilbert-base-uncased`, 2 epochs). **That block is not implemented.** Only the TF-IDF baseline is trained.

## 2. Why these choices

- **Regex cleaning** is deterministic, fast, and easy to test (`tests/test_core.py` checks it).
- **TF-IDF + logistic regression** works on a very small labelled set, trains in seconds on CPU, needs no GPU or model download, and its coefficients can be read directly.
- **Bigrams** capture short phrases such as "not good" and "easy to clean" that single words miss.
- **`class_weight="balanced"`** stops the majority class from dominating when labels are uneven (the invented examples have 9 positive, 8 neutral, 7 negative rows).

## 3. Pros

- Transparent: every prediction can be traced to weighted words and phrases.
- Lightweight: no external model or network call at inference, which keeps the API simple to deploy.
- Reproducible: fixed `random_state=42` and stratified splits.
- Easy to extend: the cleaning and feature steps are small, separate functions.
- Guarded input: the regex screening in `prompt_guard.py` blocks obvious junk before it reaches the model.

## 4. Cons and limitations

### Modelling
- **Very small training data.** The only labelled posts so far are 24 invented ones. Accuracy and F1 numbers from them are not reliable estimates of real performance.
- **No understanding of context.** TF-IDF ignores word order beyond bigrams, so negation further apart than two words ("not what I expected at all") and sarcasm are missed.
- **Vocabulary limit.** `max_features=10000` silently drops rarer terms, which matters for product names, slang and misspellings.
- **Out-of-vocabulary words** get no weight. New product models or new slang are invisible until retraining.
- **Neutral is hard.** Posts that are questions or mixed ("Love the design, but delivery was late") fall between classes.

### Text cleaning
- **Lowercasing and `#` removal** lose the difference between a hashtag and a normal word, and between "US" and "us".
- **URLs and mentions are replaced by placeholder words** (`url`, `user`). They become features, which can make the model learn that "a post has a link" means something about sentiment.
- **Emoji and punctuation** are mostly discarded by the default tokenizer. 😍 and 😡 carry strong sentiment that this pipeline cannot see.
- **No spelling normalisation, stemming or lemmatisation.** "cleaned", "cleaning" and "clean" are separate features.
- **No stopword handling in the model**, so common words add noise.

### Monitoring
- The drift tests use simple text statistics, not vocabulary or embedding drift. A change in topic can go unnoticed if the lengths and punctuation counts stay similar.

## 5. Language support

**Summary: the project is built for English only.** Other languages are not supported and will give unreliable results.

| Language or script | Status | Why |
|---|---|---|
| English | Supported (intended) | Examples and the tokenizer's word rules are all English-oriented. |
| Other Latin-script European languages (French, German, Spanish, Portuguese, Italian) | Weak | The tokenizer handles accented letters as word characters, so text is not corrupted. But there is no language-specific stopword list, no stemming, and no training data, so the model has no learned knowledge of those words. Accuracy on these texts has not been measured and should be assumed poor. |
| Hindi, Chinese, Japanese, Arabic, Korean, Russian and other non-Latin scripts | Not supported | The default TF-IDF tokenizer keeps runs of two or more word characters (`\b\w\w+\b`). Chinese and Japanese have no spaces between words, so whole phrases become single tokens. Hindi vowel signs split words into pieces. With no training data in these languages, results are not meaningful. |
| Code-mixed text (for example Hinglish, Spanglish) | Weak | English tokens are learned, but the other-language words are unknown and carry no weight. Sentiment words in the second language are ignored. |
| Emoji-only or symbol-only posts | Not supported | Rejected by the input guard ("no words to analyse") because the tokenizer finds nothing to score. |

Things that would be required before claiming multilingual support:

1. Labelled data in each target language.
2. A multilingual tokenizer or model (the config's `distilbert-base-uncased` is English-only; a multilingual model such as XLM-R would be the natural replacement).
3. Language detection, so each post is routed to the right model or flagged.
4. Per-language evaluation on a holdout set before any dashboard number is shown.

## 6. Practical advice for users of this project

- Treat the sentiment output as a rough signal for English posts, and as a reviewed label for anything else.
- Check the model's word weights before trusting a surprising prediction. They show what drove it.
- If you add data, add labels for each language and class, and retrain; do not only add more English rows.
- Keep the guard in `src/data/prompt_guard.py` in place. It is a regex filter, not a language check, so it will not catch non-English abuse or spam.

## 7. Quick reference

- Model: TF-IDF (1–2 grams, 10k features) + balanced logistic regression.
- Cleaning: `src/data/preprocessing.py::clean_text`.
- Input screening: `src/data/prompt_guard.py::validate_prompt` (regex only).
- Supported language: English. Weak: other Latin-script languages. Not supported: non-Latin scripts and emoji-only text.

## 8. Sources

| Claim | Source | How it was checked |
|---|---|---|
| Lowercasing, and which characters count as words | [scikit-learn, `TfidfVectorizer`](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html) | Run on short examples in French, Chinese, Hindi, Korean, Arabic and emoji, 2026-12-29 |
| `distilbert-base-uncased` is for English | [Model page](https://huggingface.co/distilbert/distilbert-base-uncased) (Apache 2.0) | Language tag read 2026-12-29 |
| The word list used as the baseline | [VADER](https://github.com/cjhutto/vaderSentiment) (MIT) | See `LICENCE_RISK_REGISTER.md` |
| 24 invented posts, and the model's scores on them | Our own test, [`SENTIMENT_MODEL_REVIEW.md`](https://github.com/goradiam/sentiment-analysis-reddit-post/blob/sentiment/docs/SENTIMENT_MODEL_REVIEW.md) on the `sentiment` branch | Repeated cross-validation |

**Not measured:** how well the model works on any real comments, or in any language. The pros, cons and language ratings above are reasoning from how the method works, not test results.
