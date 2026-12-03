# Valores para preencher o template `[PREENCHER]`

Gerado em 02/12/2026, após execução das Fases 1–3.

## Checklist da Fase 4 (roadmap)

| Item | Valor |
|---|---|
| **3.1** linhas × colunas da base | **6.473 × 704** |
| **3.3** % ausência em `pl_bmasse` | **0,48%** |
| **3.4** % dominância do método de trânsito | **74,2%** |
| **4.1** registros após limpeza (remoção de sem `pl_rade`) | **6.423** |
| **5.2** modelo principal | **Random Forest** (n_estimators=400, class_weight="balanced", random_state=42, n_jobs=-1) |
| **6.2** Dummy — bal acc / F1 macro (teste) | **0,200 / 0,101** |
| **6.2** LogReg — bal acc / F1 macro (teste) | **0,673 / 0,590** |
| **6.2** Random Forest — bal acc / F1 macro (teste) | **0,958 / 0,964** |
| **6.3** RF − Dummy (bal acc) | **+75,8 pp** |
| **6.3** RF − LogReg (bal acc) | **+28,5 pp** |
| **7** URL da dashboard | **https://exoplanet-classifier-zefg53rh4sy2vfhhxex9fe.streamlit.app/** |
| **7** limiar de confiança escolhido | **0,60 em `predict_proba`** |

## Figuras já geradas (todas em `reports/figures/`)

| Figura | Arquivo | Legenda sugerida |
|---|---|---|
| 1 | `01_fulton_gap.png` | A distribuição de raios revela o vale de Fulton: dois picos separados por lacuna em torno de 1,8 R⊕. |
| 2 | `02_mass_radius.png` | No diagrama massa × raio, a região de 2 a 10 M⊕ concentra a ambiguidade entre super terras e mini netunos. |
| 3 | `03_discovery_methods.png` | O método de trânsito domina o catálogo desde 2014, introduzindo viés em favor de planetas quentes e de período curto. |
| 4 | `04_confusion_matrix.png` | Matriz de confusão (Random Forest): confusão se concentra entre Super Terra e Mini Netuno. |
| 5 | `05_feature_importance.png` | Importância de atributos (Random Forest): massa, insolação e densidade carregam o sinal morfológico. |

## Validação cruzada (opcional, para o texto)

- **Protocolo:** 80/20 estratificado + StratifiedKFold(n_splits=5), random_state=42.
- Dummy — CV bal acc: 0,200 ± 0,000
- LogReg — CV bal acc: 0,687 ± 0,020
- Random Forest — CV bal acc: 0,966 ± 0,006 (baixo desvio ⇒ estável)

## Distribuição por classe (pós-limpeza, 6.423 planetas)

| Classe | n | % |
|---|---|---|
| Terrestre | 604 | 9,4% |
| Super Terra | 1.218 | 19,0% |
| Mini Netuno | 2.107 | 32,8% |
| Netuniano | 314 | 4,9% |
| Gigante Gasoso | 2.180 | 33,9% |
