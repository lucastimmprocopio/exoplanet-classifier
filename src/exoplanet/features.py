"""Engenharia de atributos para o classificador morfológico.

O raio planetário (`pl_rade`) é DELIBERADAMENTE excluído das features,
pois é a variável que define o rótulo.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

RAW_FEATURES = [
    "pl_bmasse",  # massa (M⊕)
    "pl_orbper",  # período orbital (dias)
    "pl_orbsmax",  # semi-eixo maior (UA)
    "pl_eqt",  # temperatura de equilíbrio (K)
    "pl_insol",  # insolação (unidades terrestres)
    "st_teff",  # temperatura efetiva estelar (K)
    "st_rad",  # raio estelar (R☉)
    "st_mass",  # massa estelar (M☉)
]

ENGINEERED_FEATURES = [
    "density_proxy",
    "log_period",
    "log_insol",
    "radius_ratio",
    "in_habitable_zone",
]

FEATURE_COLS = RAW_FEATURES + ENGINEERED_FEATURES


def add_engineered(df: pd.DataFrame) -> pd.DataFrame:
    """Gera as colunas engineered. Não usa `pl_rade` como feature direta."""
    out = df.copy()
    # density proxy: massa / raio^3 (adimensional em escala terrestre)
    out["density_proxy"] = out["pl_bmasse"] / (out["pl_rade"] ** 3)
    out["log_period"] = np.log10(out["pl_orbper"].where(out["pl_orbper"] > 0))
    out["log_insol"] = np.log10(out["pl_insol"].where(out["pl_insol"] > 0))
    # razão entre raio planetário e raio estelar (em unidades consistentes R⊕ / R☉)
    out["radius_ratio"] = out["pl_rade"] / out["st_rad"]
    # zona habitável aproximada por insolação (0.35 a 1.75 S⊕)
    out["in_habitable_zone"] = (
        (out["pl_insol"] >= 0.35) & (out["pl_insol"] <= 1.75)
    ).astype(int)
    return out


def select_features(df: pd.DataFrame) -> pd.DataFrame:
    """Devolve apenas as colunas listadas em FEATURE_COLS."""
    return df[FEATURE_COLS].copy()
