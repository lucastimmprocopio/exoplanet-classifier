"""Fábrica de pipelines (preprocessador + estimador)."""

from __future__ import annotations

from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from exoplanet.preprocess import build_preprocessor

RANDOM_STATE = 42


def make_dummy() -> Pipeline:
    return Pipeline(
        steps=[
            ("prep", build_preprocessor()),
            (
                "clf",
                DummyClassifier(strategy="most_frequent", random_state=RANDOM_STATE),
            ),
        ]
    )


def make_logreg() -> Pipeline:
    return Pipeline(
        steps=[
            ("prep", build_preprocessor()),
            (
                "clf",
                LogisticRegression(
                    max_iter=2000,
                    class_weight="balanced",
                    random_state=RANDOM_STATE,
                ),
            ),
        ]
    )


def make_random_forest() -> Pipeline:
    return Pipeline(
        steps=[
            ("prep", build_preprocessor()),
            (
                "clf",
                RandomForestClassifier(
                    n_estimators=400,
                    class_weight="balanced",
                    random_state=RANDOM_STATE,
                    n_jobs=-1,
                ),
            ),
        ]
    )


MODEL_FACTORIES = {
    "dummy": make_dummy,
    "logreg": make_logreg,
    "random_forest": make_random_forest,
}
