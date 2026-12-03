# Model Card — exoplanet-classifier

## Propósito e uso pretendido

Classificar um exoplaneta em uma das 5 classes morfológicas (Terrestre, Super Terra, Mini Netuno, Netuniano, Gigante Gasoso) a partir de parâmetros físicos, orbitais e estelares. Uso pretendido: **triagem exploratória** de candidatos para estudos mais aprofundados e peça pedagógica em curso de Ciência de Dados.

**Não** é adequado para decisões científicas de missão, publicação astrofísica, nem para substituir análise de curva de luz, espectroscopia ou modelagem física.

## Dados de treino

- **Origem.** Tabela `PSCompPars` do NASA Exoplanet Archive, acessada via API TAP.
- **Snapshot.** Baixado em dezembro/2026 (script `download_data.py`, reprodutível).
- **Volume.** 6.473 planetas × 704 colunas no bruto; 6.423 planetas após remover linhas sem `pl_rade` (necessário para rotular).
- **Pré-processamento.** Imputação por mediana e `StandardScaler` dentro do pipeline (sem vazamento). Engenharia de atributos: `density_proxy`, `log_period`, `log_insol`, `radius_ratio`, `in_habitable_zone`.
- **Rótulo.** Regra determinística por faixa de raio (Kopparapu et al. e revisões):
  - Terrestre ≤ 1,25 R⊕
  - Super Terra ≤ 2,0 R⊕
  - Mini Netuno ≤ 4,0 R⊕
  - Netuniano ≤ 6,0 R⊕
  - Gigante Gasoso > 6,0 R⊕

## Protocolo e métricas

- **Split.** 80/20 estratificado, `random_state=42`.
- **Validação cruzada.** StratifiedKFold(n_splits=5, shuffle=True).
- **Métricas primárias.** Acurácia balanceada e F1 macro (classes desbalanceadas).

| Modelo | CV bal acc | Test bal acc | Test F1 macro |
|---|---|---|---|
| Dummy (most_frequent) | 0,200 | 0,200 | 0,101 |
| Logistic Regression | 0,687 | 0,673 | 0,590 |
| **Random Forest** (principal) | **0,966** | **0,958** | **0,964** |

## Limitações

- **Circularidade residual.** Os engineered `density_proxy` (massa/raio³) e `radius_ratio` (raio planetário / raio estelar) ainda usam `pl_rade`. O raio está fora como feature direta, mas o modelo mantém sinal indireto através desses atributos. É uma concessão deliberada para preservar o significado físico de densidade; versões futuras substituirão por densidade inferida de massa e insolação.
- **Viés amostral.** 74,2% do catálogo vem do método de trânsito, enviesado para planetas quentes, de período curto e orbitando estrelas brilhantes. O modelo generaliza bem **dentro** desse viés; extrapolações para planetas longe desse regime são menos confiáveis.
- **Classe minoritária.** Netuniano responde por apenas 4,9% da base pós-limpeza. Métricas por classe são as menos estáveis nessa categoria.
- **Rótulo determinístico.** A regra por raio é uma simplificação pedagógica; literaturas mais recentes propõem fronteiras probabilísticas ou baseadas em composição.

## Uso inadequado

- Decisões de alocação de tempo de telescópio ou publicação científica.
- Classificação de candidatos sem raio medido (o rótulo é o próprio raio).
- Inferência de habitabilidade: a flag `in_habitable_zone` é um proxy grosseiro de insolação, nada mais.

## Considerações éticas

Baixo potencial de dano: o domínio é científico, não envolve pessoas, decisões médicas, financeiras ou de contratação. O exercício importa pela **maturidade de documentação**: todo modelo que serve decisões — mesmo as inofensivas — deveria vir acompanhado de um Model Card.

## Reprodutibilidade

```bash
uv sync
uv run python download_data.py        # baixa data/raw/pscomppars.csv
uv run jupyter nbconvert --to notebook --execute --inplace notebooks/03_data_preparation.ipynb
uv run jupyter nbconvert --to notebook --execute --inplace notebooks/04_modeling.ipynb
uv run pytest
```

Autor principal: Lucas Timm · ESOFT 6NB · dezembro/2026
