"""Métricas e utilitários de avaliação."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.metrics import (
    balanced_accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
)


def compute_metrics(y_true, y_pred) -> dict[str, float]:
    """Acurácia balanceada + F1 macro, as duas métricas primárias do projeto."""
    return {
        "balanced_accuracy": float(balanced_accuracy_score(y_true, y_pred)),
        "f1_macro": float(f1_score(y_true, y_pred, average="macro")),
    }


def confusion_df(y_true, y_pred, labels: list[str]) -> pd.DataFrame:
    """Matriz de confusão como DataFrame rotulado."""
    cm = confusion_matrix(y_true, y_pred, labels=labels)
    return pd.DataFrame(cm, index=labels, columns=labels)


def full_report(y_true, y_pred, labels: list[str] | None = None) -> str:
    """Relatório textual completo do sklearn."""
    return classification_report(y_true, y_pred, labels=labels, zero_division=0)


def feature_importance_df(model, feature_names: list[str]) -> pd.DataFrame:
    """Extrai feature_importances_ de um pipeline terminando em um estimador compatível."""
    clf = model.named_steps["clf"] if hasattr(model, "named_steps") else model
    importances = getattr(clf, "feature_importances_", None)
    if importances is None:
        importances = np.abs(getattr(clf, "coef_", np.zeros(len(feature_names)))).mean(
            axis=0
        )
    return (
        pd.DataFrame({"feature": feature_names, "importance": importances})
        .sort_values("importance", ascending=False)
        .reset_index(drop=True)
    )
