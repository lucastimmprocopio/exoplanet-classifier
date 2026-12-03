"""Testes da regra de rotulação morfológica."""

from __future__ import annotations

import math

import pandas as pd
import pytest

from exoplanet.labels import CLASSES, add_label, classify_by_radius


@pytest.mark.parametrize(
    "radius,expected",
    [
        (0.5, "Terrestre"),
        (1.0, "Terrestre"),
        (1.25, "Terrestre"),
        (1.26, "Super Terra"),
        (2.0, "Super Terra"),
        (2.1, "Mini Netuno"),
        (4.0, "Mini Netuno"),
        (4.1, "Netuniano"),
        (6.0, "Netuniano"),
        (6.1, "Gigante Gasoso"),
        (20.0, "Gigante Gasoso"),
    ],
)
def test_classify_boundaries(radius, expected):
    assert classify_by_radius(radius) == expected


def test_classify_nan():
    assert classify_by_radius(float("nan")) is None


def test_classes_are_five_and_unique():
    assert len(CLASSES) == 5
    assert len(set(CLASSES)) == 5


def test_add_label_preserves_rows_and_fills_label():
    df = pd.DataFrame({"pl_rade": [1.0, 3.0, 10.0, math.nan]})
    out = add_label(df)
    assert len(out) == len(df)
    assert out.loc[0, "label"] == "Terrestre"
    assert out.loc[1, "label"] == "Mini Netuno"
    assert out.loc[2, "label"] == "Gigante Gasoso"
    assert pd.isna(out.loc[3, "label"])
