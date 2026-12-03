"""Carregamento e persistência dos dados do catálogo PSCompPars."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_PATH = PROJECT_ROOT / "data" / "raw" / "pscomppars.csv"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"


def load_raw(path: Path | str = RAW_PATH) -> pd.DataFrame:
    """Carrega o CSV cru do PSCompPars."""
    return pd.read_csv(path, low_memory=False)


def save_processed(df: pd.DataFrame, name: str) -> Path:
    """Salva um DataFrame processado em parquet dentro de data/processed/."""
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    out = PROCESSED_DIR / f"{name}.parquet"
    df.to_parquet(out, index=False)
    return out


def load_processed(name: str) -> pd.DataFrame:
    """Carrega um parquet de data/processed/."""
    return pd.read_parquet(PROCESSED_DIR / f"{name}.parquet")
