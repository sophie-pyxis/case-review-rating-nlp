"""Predict a 1 to 5 rating from the review text alone."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import cohen_kappa_score, f1_score, mean_absolute_error
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline

# Known only after the rating, or personal. Neither may reach the model.
FORBIDDEN = {"recommends", "reviewer_gender", "reviewer_birth_year", "reviewer_state"}


def build() -> Pipeline:
    # Two-word terms keep "não recomendo" apart from "recomendo". Stop words stay for that reason.
    words = TfidfVectorizer(
        lowercase=True, strip_accents="unicode", ngram_range=(1, 2), min_df=3, sublinear_tf=True
    )
    return Pipeline(
        [("words", words), ("model", LogisticRegression(max_iter=2000, class_weight="balanced"))]
    )


def split(frame: pd.DataFrame, seed: int = 0) -> tuple[pd.DataFrame, pd.DataFrame]:
    """No product is on both sides, so the test shows how the model does on new products."""
    folds = GroupShuffleSplit(n_splits=1, test_size=0.25, random_state=seed)
    train, test = next(folds.split(frame, groups=frame["product_id"]))
    return frame.iloc[train], frame.iloc[test]


def metrics(truth: pd.Series, predicted: np.ndarray) -> dict[str, float]:
    return {
        "mean_absolute_error": round(float(mean_absolute_error(truth, predicted)), 3),
        "quadratic_kappa": round(
            float(cohen_kappa_score(truth, predicted, weights="quadratic")), 3
        ),
        "macro_f1": round(float(f1_score(truth, predicted, average="macro")), 3),
    }


def evaluate(frame: pd.DataFrame) -> dict[str, dict[str, float]]:
    train, test = split(frame)
    model = build().fit(train["text"], train["rating"])
    baseline = DummyClassifier(strategy="prior").fit(train["text"], train["rating"])
    return {
        "always the most common rating": metrics(test["rating"], baseline.predict(test["text"])),
        "text model": metrics(test["rating"], model.predict(test["text"])),
    }


def main() -> None:
    from .synthetic import reviews

    print(pd.DataFrame(evaluate(reviews())).T.to_string())


if __name__ == "__main__":
    main()
