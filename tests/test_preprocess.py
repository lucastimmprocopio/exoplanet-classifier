"""Testes do pipeline de preprocessamento."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from exoplanet.features import FEATURE_COLS, add_engineered
from exoplanet.preprocess import build_preprocessor


@pytest.fixture
def sample_frame() -> pd.DataFrame:
    df = pd.DataFrame(
        {
            "pl_bmasse": [1.0, 10.0, np.nan, 300.0],
            "pl_orbper": [10.0, 50.0, 400.0, 3.5],
            "pl_orbsmax": [0.1, 0.3, 1.0, 0.05],
            "pl_eqt": [800.0, 400.0, 250.0, 1200.0],
            "pl_insol": [100.0, 5.0, 1.0, 1500.0],
            "st_teff": [5500.0, 5800.0, 5200.0, 6000.0],
            "st_rad": [1.0, 1.1, 0.9, 1.3],
            "st_mass": [1.0, 1.0, 0.9, 1.1],
            "pl_rade": [1.2, 2.5, 1.0, 12.0],
        }
    )
    return add_engineered(df)


def test_feature_cols_excludes_pl_rade():
    assert "pl_rade" not in FEATURE_COLS


def test_feature_cols_has_expected_size():
    assert len(FEATURE_COLS) == 13


def test_preprocessor_imputes_and_scales(sample_frame):
    prep = build_preprocessor()
    X = prep.fit_transform(sample_frame[FEATURE_COLS])
    # shape bate
    assert X.shape == (len(sample_frame), len(FEATURE_COLS))
    # sem NaN após imputação
    assert not np.isnan(X).any()
    # colunas escaladas têm média ~0 (sem NaN interferindo)
    assert np.allclose(X.mean(axis=0), 0, atol=1e-7)


def test_engineered_features_present(sample_frame):
    for col in [
        "density_proxy",
        "log_period",
        "log_insol",
        "radius_ratio",
        "in_habitable_zone",
    ]:
        assert col in sample_frame.columns


def test_in_habitable_zone_is_binary(sample_frame):
    assert set(sample_frame["in_habitable_zone"].unique()).issubset({0, 1})
