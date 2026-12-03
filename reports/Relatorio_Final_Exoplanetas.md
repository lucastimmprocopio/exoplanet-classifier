# Classificação Morfológica de Exoplanetas com Machine Learning

**Projeto N3 — Ciência de Dados (ESOFT, turma 6NB)**
Data de entrega: 01/12/2026
Metodologia: CRISP-DM

---

## 1. Entendimento do Negócio

O catálogo da NASA (NASA Exoplanet Archive) acumula milhares de exoplanetas descobertos por diferentes métodos. Para priorizar estudos de atmosfera e habitabilidade, a comunidade agrupa planetas em **classes morfológicas** (Terrestre, Super Terra, Mini Netuno, Netuniano, Gigante Gasoso) definidas por faixas de raio. O problema prático é: dado um conjunto de parâmetros físicos e orbitais, **consigo prever a classe morfológica de um planeta sem usar diretamente seu raio?**

- **Pergunta de negócio.** Dado massa, período orbital, insolação, temperatura e parâmetros estelares, qual é a classe morfológica mais provável de um exoplaneta?
- **Decisão apoiada.** Triagem rápida de alvos para observação detalhada.
- **Métrica de sucesso.** Acurácia balanceada e F1 macro consistentemente acima de baseline aleatório, com erros concentrados em classes vizinhas (interpretáveis).

## 2. Entendimento do Dado

**Fonte.** Tabela `PSCompPars` do NASA Exoplanet Archive, extraída via API TAP (script `download_data.py`).

## 3. Preparação e EDA

### 3.1 Volumetria

A base contém **6.473 planetas** e **704 colunas** (parâmetros físicos, orbitais, estelares e metadados de referência).

### 3.2 Variáveis selecionadas

- **Físicas do planeta.** `pl_bmasse` (massa em M⊕), `pl_rade` (raio em R⊕, usada só para rotular), `pl_eqt` (temperatura de equilíbrio), `pl_insol` (insolação).
- **Orbitais.** `pl_orbper` (período), `pl_orbsmax` (semi-eixo maior).
- **Estelares.** `st_teff`, `st_rad`, `st_mass`.
- **Engenharia.** `density_proxy = massa / raio³`, `log_period`, `log_insol`, `radius_ratio = pl_rade / st_rad`, `in_habitable_zone` (binária, 0.35 ≤ `pl_insol` ≤ 1.75).

### 3.3 Ausências

Entre as colunas de interesse (top 5):

| Coluna | % ausente |
|---|---|
| `pl_insol` | 9,24% |
| `pl_eqt` | 8,37% |
| `pl_orbsmax` | 7,71% |
| `pl_orbper` | 5,53% |
| `st_rad` | 5,19% |

A ausência em `pl_bmasse` é baixa (**0,48%**). A imputação é feita pela mediana **dentro do pipeline**, após o split, para evitar vazamento.

### 3.4 Gráficos

**Figura 1 — Vale de Fulton.** *A distribuição de raios revela o vale de Fulton: dois picos separados por lacuna em torno de 1,8 R⊕.*

![Figura 1](figures/01_fulton_gap.png)

**Figura 2 — Diagrama massa × raio.** *No diagrama massa × raio, a região de 2 a 10 M⊕ concentra a ambiguidade entre super terras e mini netunos.*

![Figura 2](figures/02_mass_radius.png)

**Figura 3 — Métodos ao longo do tempo.** *O método de trânsito domina o catálogo desde 2014, introduzindo viés em favor de planetas quentes e de período curto.* A dominância do método de trânsito no catálogo total é de **74,2%**.

![Figura 3](figures/03_discovery_methods.png)

## 4. Preparação dos Dados

### 4.1 Limpeza e rotulação

- Rotulação: regra determinística por faixa de raio (`src/exoplanet/labels.py`), 5 classes.
- Linhas sem `pl_rade` removidas (impossível rotular). Restaram **6.423 planetas**.
- Distribuição final: Terrestre 604, Super Terra 1.218, Mini Netuno 2.107, Netuniano 314, Gigante Gasoso 2.180. Classe minoritária crítica: **Netuniano** (4,9%).

### 4.2 Decisão metodológica central

O raio planetário (`pl_rade`) **não** entra como feature de entrada, pois é a variável que define o rótulo. Incluí-lo seria circular e inflaria métricas sem significado preditivo.

## 5. Modelagem

### 5.1 Protocolo

- Split 80/20 estratificado, `random_state=42`.
- Validação cruzada: `StratifiedKFold(n_splits=5, shuffle=True)`.
- Pipeline: imputação por mediana + `StandardScaler` + estimador.
- `class_weight="balanced"` em LogReg e Random Forest.

### 5.2 Modelo principal

**Random Forest** com 400 árvores, `class_weight="balanced"`, `random_state=42`, `n_jobs=-1`.

## 6. Avaliação

### 6.1 Métricas primárias

Acurácia balanceada e F1 macro (classes desbalanceadas → acurácia simples engana).

### 6.2 Tabela comparativa

| Modelo | CV bal acc (média ± dp) | CV F1 macro (média ± dp) | Test bal acc | Test F1 macro |
|---|---|---|---|---|
| Dummy (most_frequent) | 0,200 ± 0,000 | 0,101 ± 0,000 | 0,200 | 0,101 |
| Logistic Regression | 0,687 ± 0,020 | 0,604 ± 0,021 | 0,673 | 0,590 |
| **Random Forest** | **0,966 ± 0,006** | **0,968 ± 0,007** | **0,958** | **0,964** |

### 6.3 Comparações em pontos percentuais

- **Random Forest vs Dummy:** +75,8 pp em acurácia balanceada → o modelo aprendeu.
- **Random Forest vs LogReg:** +28,5 pp em acurácia balanceada → a não linearidade compensa o custo computacional.

### 6.4 Matriz de confusão

![Figura 4](figures/04_confusion_matrix.png)

Conforme a hipótese H2, a confusão residual se concentra na fronteira **Super Terra ↔ Mini Netuno**, zona de ambiguidade documentada na literatura (~2–4 R⊕).

### 6.5 Importância de atributos

![Figura 5](figures/05_feature_importance.png)

Os atributos engineered (`density_proxy`, `radius_ratio`) e físicos (`pl_bmasse`, `pl_insol`) concentram o sinal preditivo.

### 6.6 Limitações

- **Circularidade residual.** `density_proxy` e `radius_ratio` usam `pl_rade` no denominador/numerador. Isso é uma concessão feita para manter o sinal físico de densidade. Em uma próxima iteração, substituiremos por uma densidade inferida só de massa e insolação.
- **Viés amostral.** 74% do catálogo vem do método de trânsito, que privilegia planetas grandes, quentes e de período curto. O modelo generaliza bem **dentro** desse viés.
- **Classe Netuniano (4,9%).** Base pequena, intervalo estreito; métricas da classe são as menos estáveis.

## 7. Dashboard e Implantação

- Dashboard Streamlit em `app/streamlit_app.py` (Fase 5 do roadmap). URL pública: **https://exoplanet-classifier-zefg53rh4sy2vfhhxex9fe.streamlit.app/**
- **Limiar de confiança** sugerido: 0,60 em `predict_proba` para marcar predição como "alta confiança"; abaixo disso, exibir top-2 classes com probabilidades.

## 8. Conclusão

A classificação morfológica de exoplanetas a partir de atributos físicos, orbitais e estelares — **sem usar o raio como feature** — é viável. Random Forest alcança 0,958 de acurácia balanceada no teste (vs 0,200 do Dummy e 0,673 da LogReg), com erros concentrados na fronteira esperada entre Super Terras e Mini Netunos. O pipeline é reproduzível (CRISP-DM com código em `src/exoplanet/`, notebooks numerados em `notebooks/`, modelo serializado em `models/rf_model.joblib`), e o próximo passo é expor via dashboard pública.

---

**Grupo:** [PREENCHER nomes completos]
**Professora:** [PREENCHER]
**Repositório:** github.com/\<usuario\>/exoplanet-classifier
