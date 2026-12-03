"""Pacote exoplanet-classifier: classificação morfológica de exoplanetas."""

__version__ = "0.1.0"

from exoplanet import evaluate, features, io, labels, models, preprocess

__all__ = [
    "__version__",
    "evaluate",
    "features",
    "io",
    "labels",
    "models",
    "preprocess",
]


def main() -> None:
    print(f"exoplanet-classifier v{__version__}")
