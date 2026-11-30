"""Baixa a tabela PSCompPars do NASA Exoplanet Archive via API TAP.

Uso:
    uv run python download_data.py

Gera: data/raw/pscomppars.csv
"""

from __future__ import annotations

import sys
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

TAP_URL = "https://exoplanetarchive.ipac.caltech.edu/TAP/sync"
OUT_PATH = Path("data/raw/pscomppars.csv")

# Colunas essenciais ao projeto. Use "*" para baixar a tabela completa.
COLUMNS = "*"
TABLE = "pscomppars"


def build_query() -> str:
    return f"select {COLUMNS} from {TABLE}"


def download() -> None:
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    params = {"query": build_query(), "format": "csv"}
    url = f"{TAP_URL}?{urlencode(params)}"
    print(f"Consultando: {url}")

    req = Request(url, headers={"User-Agent": "exoplanet-classifier/0.1"})
    try:
        with urlopen(req, timeout=300) as resp:  # noqa: S310 (URL fixa e confiável)
            data = resp.read()
    except Exception as exc:  # noqa: BLE001
        print(f"ERRO ao baixar: {exc}", file=sys.stderr)
        sys.exit(1)

    if data[:1] == b"<" or b"ERROR" in data[:200].upper():
        print("ERRO: resposta inesperada do servidor (não é CSV):", file=sys.stderr)
        print(data[:500].decode("utf-8", "replace"), file=sys.stderr)
        sys.exit(1)

    OUT_PATH.write_bytes(data)
    n_lines = data.count(b"\n")
    size_mb = len(data) / 1e6
    print(f"OK: {OUT_PATH} ({size_mb:.1f} MB, ~{n_lines - 1} linhas)")


if __name__ == "__main__":
    download()
