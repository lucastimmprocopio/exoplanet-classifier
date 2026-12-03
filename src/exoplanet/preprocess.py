"""ColumnTransformer com imputação e escalonamento, sem vazamento de dados."""

from __future__ import annotations

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from exoplanet.features import FEATURE_COLS


def build_preprocessor(feature_cols: list[str] | None = None) -> ColumnTransformer:
    """Pipeline numérico: mediana + StandardScaler, aplicado via ColumnTransformer."""
    cols = feature_cols or FEATURE_COLS
    numeric_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )
    return ColumnTransformer(
        transformers=[("num", numeric_pipeline, cols)],
        remainder="drop",
    )
