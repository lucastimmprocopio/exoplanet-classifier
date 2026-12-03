"""Rotulação morfológica de exoplanetas por faixa de raio (R⊕).

Faixas baseadas em Kopparapu et al. e revisões da literatura de classificação
morfológica. O raio é a variável que define o rótulo e, por isso, NÃO entra
como feature no treino (evita circularidade).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

CLASSES = ["Terrestre", "Super Terra", "Mini Netuno", "Netuniano", "Gigante Gasoso"]

RADIUS_BINS = [
    (1.25, "Terrestre"),
    (2.0, "Super Terra"),
    (4.0, "Mini Netuno"),
    (6.0, "Netuniano"),
]


def classify_by_radius(radius: float) -> str:
    """Retorna a classe morfológica para um raio planetário em R⊕."""
    if radius is None or (isinstance(radius, float) and np.isnan(radius)):
        return None  # type: ignore[return-value]
    for limit, label in RADIUS_BINS:
        if radius <= limit:
            return label
    return "Gigante Gasoso"


def add_label(
    df: pd.DataFrame, radius_col: str = "pl_rade", label_col: str = "label"
) -> pd.DataFrame:
    """Aplica classify_by_radius à coluna de raio e devolve o DataFrame com o rótulo."""
    out = df.copy()
    out[label_col] = out[radius_col].apply(classify_by_radius)
    return out
