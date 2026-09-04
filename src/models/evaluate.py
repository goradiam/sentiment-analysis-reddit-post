from __future__ import annotations
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from sklearn.metrics import ConfusionMatrixDisplay, classification_report, confusion_matrix
from src.data.preprocessing import preprocess


def evaluate(model, frame: pd.DataFrame, output_dir: str | Path = "artifacts") -> dict:
    data = preprocess(frame)
    actual = data["sentiment"]
    predicted = model.predict(data["text_clean"])
    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)
    report = classification_report(actual, predicted, output_dict=True, zero_division=0)
    ConfusionMatrixDisplay(confusion_matrix(actual, predicted), display_labels=model.classes_).plot(cmap="Blues")
    plt.tight_layout(); plt.savefig(directory / "confusion_matrix.png", dpi=150); plt.close()
    return report
