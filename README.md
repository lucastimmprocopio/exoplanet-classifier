# 🪐 exoplanet-classifier

[![CI](https://github.com/lucastimm/exoplanet-classifier/actions/workflows/ci.yml/badge.svg)](https://github.com/lucastimm/exoplanet-classifier/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.12%2B-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

Classificação morfológica de exoplanetas (Terrestre, Super Terra, Mini Netuno, Netuniano, Gigante Gasoso) a partir do catálogo **PSCompPars** da NASA, usando `scikit-learn` e Streamlit. Projeto N3 de Ciência de Dados (ESOFT, turma 6NB) e peça de portfólio.

## Pergunta de negócio

> Dado um exoplaneta descrito por massa, período orbital, insolação e parâmetros da estrela hospedeira, qual é sua classe morfológica mais provável — **sem** usar o raio como feature (ele é o que define o rótulo)?

## Resultado

| Modelo | Acurácia balanceada (teste) | F1 macro (teste) |
|---|---|---|
| Dummy (most_frequent) | 0,200 | 0,101 |
| Logistic Regression | 0,673 | 0,590 |
| **Random Forest** | **0,958** | **0,964** |

- **+75,8 pp** sobre o Dummy → o modelo aprendeu.
- **+28,5 pp** sobre LogReg → a não linearidade compensa.
- Erro residual se concentra na fronteira Super Terra ↔ Mini Netuno (zona de ambiguidade conhecida na literatura).

![Vale de Fulton](reports/figures/01_fulton_gap.png)

## Dashboard

**Dashboard pública:** https://exoplanet-classifier-zefg53rh4sy2vfhhxex9fe.streamlit.app/

Rodar localmente:

```bash
uv run streamlit run app/streamlit_app.py
```

Páginas: Panorama · Exploração interativa · Classificador · Sobre o modelo.

## Reprodução em 4 comandos

```bash
uv sync
uv run python download_data.py
uv run jupyter nbconvert --to notebook --execute --inplace notebooks/*.ipynb
uv run pytest
```

## Estrutura

```
src/exoplanet/     módulos (io, labels, features, preprocess, models, evaluate)
notebooks/         02 EDA · 03 preparação · 04 modelagem · 05 avaliação
reports/           figuras, relatório final (md/html/pdf), model_card.md
app/               dashboard Streamlit
tests/             pytest (labels + preprocess)
.github/workflows/ CI (ruff + pytest)
```

## Decisões arquiteturais

1. **Rótulo por faixa de raio** (Kopparapu et al.), 5 classes.
2. **`pl_rade` fora das features** — decisão metodológica central, evita circularidade.
3. **CRISP-DM** explícito nos nomes dos notebooks.
4. **Imputação no pipeline** (mediana) — sem vazamento após o split.
5. **Baseline obrigatório** (Dummy) para provar que o modelo aprendeu.
6. **`class_weight="balanced"`** em LogReg e RF por conta do desbalanceamento.

Detalhes e limitações no [Model Card](reports/model_card.md).

## Licença

MIT. Ver [LICENSE](LICENSE).

---

Autoria: Lucas Timm · ESOFT 6NB · dezembro/2026
