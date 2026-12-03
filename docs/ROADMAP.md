# Roadmap, exoplanet-classifier

> Classificação morfológica de exoplanetas com Machine Learning.
> Projeto N3 de Ciência de Dados (ESOFT, turma 6NB) e peça de portfólio público.

---

## Metadados do projeto

| Campo | Valor |
|---|---|
| Nome | exoplanet-classifier |
| Natureza | Acadêmico + Portfólio |
| Metodologia | CRISP-DM |
| Stack | Python 3.12, uv, pandas, scikit-learn, LightGBM, Streamlit |
| Repositório | `github.com/<usuario>/exoplanet-classifier` |
| Entrega do texto | **01/12/2026** (hoje) |
| Apresentação | **04/12/2026** (sexta, 10 min + 5 min arguição) |
| Horizonte do portfólio | aberto, pós 04/12 |

### Legenda de status

| Ícone | Significado |
|---|---|
| ✅ | Concluído |
| 🟡 | Em andamento |
| 🔴 | Bloqueando entrega acadêmica |
| 🟢 | Planejado, não bloqueia entrega |
| ⚪ | Opcional, pós entrega |

### Prioridade das trilhas

1. **Trilha Acadêmica (T-A)**, bloqueante. Tudo que a rubrica cobra: texto, notebook funcional, apresentação, três gráficos EDA, comparação de modelos, matriz de confusão.
2. **Trilha Portfólio (T-P)**, não bloqueante. Dashboard deployada, CI, testes, Model Card, README polido.

As duas trilhas correm em paralelo a partir da quarta 02/12. Antes disso, foco exclusivo em T-A.

---

## Fase 0, Setup, ✅ CONCLUÍDA

**Objetivo.** Deixar o chão pronto para escrever código.

| Entregável | Status |
|---|---|
| Repo Git local inicializado | ✅ |
| Projeto uv com Python 3.12 | ✅ |
| Dependências instaladas (pandas, sklearn, lightgbm, streamlit, etc) | ✅ |
| Dev tooling (ruff, pytest, pre-commit, jupyterlab, nbstripout) | ✅ |
| `.pre-commit-config.yaml` | ✅ |
| Estrutura de pastas CRISP-DM | ✅ |
| `.gitignore` | ✅ |
| Script de download (`download_data.py`) | ✅ |
| Base PSCompPars baixada (`data/raw/pscomppars.csv`, 83 MB, 6.473 planetas) | ✅ |
| Commit inicial `ec66d38` | ✅ |

**Decisões tomadas nesta fase.**
- Dados brutos **não** versionados (vão no `.gitignore`), só o script de download.
- Pasta `src/exoplanet/` como pacote Python (acessível via `import exoplanet.*` depois do `uv sync`).
- Pre-commit obriga ruff e nbstripout; ninguém commita notebook com output poluído.

---

## Fase 1, Núcleo lógico (src/exoplanet/), 🔴 BLOQUEANTE PARA T-A

**Objetivo.** Transformar a pasta `src/exoplanet/` em pacote funcional, com os seis módulos preenchidos e importáveis pelos notebooks.

**Pré-requisitos.** Fase 0.

**Janela sugerida.** Terça 01/12, 12:30 às 15:00 (2h30).

### Entregáveis

| Módulo | Função | LOC alvo | Status |
|---|---|---|---|
| `src/exoplanet/__init__.py` | Expor versão e imports principais | 10 | 🔴 |
| `src/exoplanet/io.py` | Carregar CSV cru, salvar parquet processado | 30 | 🔴 |
| `src/exoplanet/labels.py` | Aplicar regra de rotulação morfológica (R⊕) | 40 | 🔴 |
| `src/exoplanet/features.py` | Engenharia de atributos + lista `FEATURE_COLS` | 40 | 🔴 |
| `src/exoplanet/preprocess.py` | `ColumnTransformer` com imputação + scaler | 25 | 🔴 |
| `src/exoplanet/models.py` | Fábrica de pipelines (Dummy, LogReg, RF) | 35 | 🔴 |
| `src/exoplanet/evaluate.py` | Métricas, matriz de confusão, relatório | 30 | 🔴 |

### Decisões técnicas fixadas

- **Rótulo.** 5 classes por faixa de raio: Terrestre (≤1,25), Super Terra (≤2,0), Mini Netuno (≤4,0), Netuniano (≤6,0), Gigante Gasoso (>6,0). Documentar que vem da literatura.
- **Raio FORA das features.** Como o rótulo deriva do raio, incluí-lo como feature é circular. Decisão metodológica central, defender na arguição.
- **Atributos de entrada:** `pl_bmasse`, `pl_orbper`, `pl_orbsmax`, `pl_eqt`, `pl_insol`, `st_teff`, `st_rad`, `st_mass` + engineered (`density_proxy`, `log_period`, `log_insol`, `radius_ratio`, `in_habitable_zone`).
- **Imputação.** Mediana para numéricas, dentro do pipeline (sem vazamento).
- **Baseline obrigatório.** `DummyClassifier(strategy="most_frequent")`. Se o modelo principal não bater, está errado.

### Critérios de aceite

- `uv run python -c "from exoplanet.labels import classify_by_radius; print(classify_by_radius(1.0))"` imprime `Terrestre`.
- `uv run python -c "from exoplanet.io import load_raw; print(load_raw().shape)"` funciona.
- Pre-commit passa (`uv run pre-commit run --all-files`).

### Riscos

- `pyproject.toml` pode não estar configurado para instalar `src/` como pacote editável. Se `import exoplanet` falhar, adicionar `[tool.uv] package = true` ou configurar `[tool.hatch.build.targets.wheel]`.

---

## Fase 2, Análise exploratória (EDA), 🔴 BLOQUEANTE PARA T-A

**Objetivo.** Entregar os três gráficos obrigatórios da rubrica, com título que expressa descoberta e interpretação escrita.

**Pré-requisitos.** Fase 1 (`io.py`, `labels.py`).

**Janela sugerida.** Terça 01/12, 15:00 às 16:30 (1h30).

### Entregáveis

| Artefato | Caminho | Status |
|---|---|---|
| Notebook de EDA | `notebooks/02_data_understanding.ipynb` | 🔴 |
| Gráfico 1 (vale de Fulton) | `reports/figures/01_fulton_gap.png` | 🔴 |
| Gráfico 2 (massa × raio por classe) | `reports/figures/02_mass_radius.png` | 🔴 |
| Gráfico 3 (métodos ao longo do tempo) | `reports/figures/03_discovery_methods.png` | 🔴 |
| Tabela de ausências top 20 | impressa no notebook | 🔴 |

### Títulos obrigatórios (pré escritos para a rubrica)

- **Gráfico 1.** *"A distribuição de raios revela o vale de Fulton: dois picos separados por lacuna em torno de 1,8 R⊕."*
- **Gráfico 2.** *"No diagrama massa × raio, a região de 2 a 10 M⊕ concentra a ambiguidade entre super terras e mini netunos."*
- **Gráfico 3.** *"O método de trânsito domina o catálogo desde 2014, introduzindo viés em favor de planetas quentes e de período curto."*

### Critérios de aceite

- Notebook roda do começo ao fim sem erro (`Restart & Run All`).
- As três figuras PNG existem em `reports/figures/`.
- Cada figura tem título que expressa descoberta (não só "Histograma de raio").
- Notebook exporta uma célula final com os números que vão para o texto (shape, % ausência, top colunas).

---

## Fase 3, Modelagem e avaliação, 🔴 BLOQUEANTE PARA T-A

**Objetivo.** Treinar os três modelos, comparar, extrair matriz de confusão e importância de atributos.

**Pré-requisitos.** Fases 1 e 2.

**Janela sugerida.** Terça 01/12, 16:30 às 18:30 (2h).

### Entregáveis

| Artefato | Caminho | Status |
|---|---|---|
| Notebook de preprocessamento | `notebooks/03_data_preparation.ipynb` | 🔴 |
| Notebook de modelagem | `notebooks/04_modeling.ipynb` | 🔴 |
| Notebook de avaliação | `notebooks/05_evaluation.ipynb` | 🔴 |
| Modelo serializado | `models/rf_model.joblib` | 🔴 |
| Matriz de confusão PNG | `reports/figures/04_confusion_matrix.png` | 🔴 |
| Feature importance PNG | `reports/figures/05_feature_importance.png` | 🔴 |
| Tabela comparativa de métricas | impressa, para colar no texto | 🔴 |

### Decisões técnicas fixadas

- **Split.** 80/20 estratificado, `random_state=42`.
- **Validação cruzada.** `StratifiedKFold(n_splits=5)`.
- **Métricas primárias.** Acurácia balanceada e F1 macro (classes desbalanceadas).
- **Comparações obrigatórias.**
  1. Modelo principal vs Dummy (prova que aprendeu).
  2. Modelo principal vs LogReg (prova que não linearidade paga o custo).

### Critérios de aceite

- Modelo principal supera Dummy em acurácia balanceada por margem ≥20 pp.
- Matriz de confusão mostra concentração de erro entre Super Terra e Mini Netuno (consistente com a hipótese H2).
- `rf_model.joblib` carrega com `joblib.load()` sem erro e prediz em uma amostra nova.

### Riscos

- **LightGBM.** Se der problema de instalação em macOS Apple Silicon, fallback para Random Forest (já incluído). Decisão tomada.
- **Classes muito desbalanceadas (gigantes gasosos dominam).** Mitigação: `class_weight="balanced"` em todos os modelos.

---

## Fase 4, Texto final preenchido, 🔴 BLOQUEANTE PARA T-A (ENTREGA HOJE)

**Objetivo.** Entregar o PDF do relatório com todos os `[PREENCHER]` substituídos pelos números reais e pelas 5 figuras.

**Pré-requisitos.** Fases 1 a 3.

**Janela sugerida.** Terça 01/12, 18:30 às 21:00 (2h30).

### Entregáveis

| Artefato | Caminho | Status |
|---|---|---|
| Relatório final PDF | `reports/Relatorio_Final_Exoplanetas.pdf` | 🔴 |
| Comprovante de envio | conforme regra da disciplina | 🔴 |

### Checklist de preenchimento

- [ ] Capa: nomes completos do grupo e nome da professora
- [ ] 3.1: número de linhas e colunas da base
- [ ] 3.3: % ausência em `pl_bmasse`
- [ ] 3.4 (Gráfico 3): % dominância do trânsito
- [ ] 3 figuras EDA inseridas (seções 3.4)
- [ ] 4.1: número de registros após limpeza
- [ ] 5.2: nome e hiperparâmetros do modelo principal
- [ ] 6.2: valores da tabela comparativa (bal acc e F1 macro dos 3 modelos)
- [ ] 6.3: diferenças em pontos percentuais
- [ ] 2 figuras de avaliação inseridas (seção 6)
- [ ] 7: URL da dashboard (se já tiver) ou marcar como "em deploy"
- [ ] 7: limiar de confiança escolhido

### Critérios de aceite

- Zero ocorrências de `[PREENCHER]` no PDF final (`grep` após conversão para texto).
- PDF enviado dentro do prazo (vale 1,0 ponto da rubrica).
- Grupo tem cópia do PDF e do notebook executado.

### Plano B

Se Fase 3 atrasar e não houver números reais até 20:00, enviar o texto com os `[PREENCHER]` substituídos por valores provisórios marcados como "estimativa preliminar, sujeita a revisão", e corrigir no dia da apresentação. Nunca deixar de enviar.

---

## Fase 5, Dashboard interativa, 🟢 TRILHA PORTFÓLIO

**Objetivo.** Dashboard Streamlit pública que serve o modelo para qualquer visitante.

**Pré-requisitos.** Fase 3 (modelo serializado existe).

**Janela sugerida.** Quarta 02/12 e quinta 03/12.

### Entregáveis

| Artefato | Caminho | Status |
|---|---|---|
| App Streamlit | `app/streamlit_app.py` | 🟢 |
| Arquivo `requirements.txt` para Streamlit Cloud | `app/requirements.txt` | 🟢 |
| Deploy público | Streamlit Community Cloud | 🟢 |
| GIF demonstrando o uso | `reports/figures/dashboard_demo.gif` | 🟢 |

### Páginas da dashboard

1. **Panorama.** Cards com contagens totais, distribuição por classe, planetas por método.
2. **Exploração.** Os três gráficos EDA, agora interativos com Plotly, com filtros por ano e método.
3. **Classificador.** Formulário onde o usuário informa massa, período, insolação e temperatura estelar; devolve classe predita + probabilidades por classe.
4. **Sobre o modelo.** Métricas, matriz de confusão, feature importance, link para o repo, Model Card embutido.

### Critérios de aceite

- Dashboard acessível por URL pública.
- Previsão interativa funciona para três planetas conhecidos (Kepler-22 b, TRAPPIST-1 e, 51 Peg b).
- GIF de 10 a 15 segundos no topo do README.

### Riscos

- Streamlit Community Cloud pode demorar no cold start. Mitigação: aceitar e explicar no README.

---

## Fase 6, Portfólio (código), 🟢 TRILHA PORTFÓLIO

**Objetivo.** Elevar o repositório ao padrão esperado pelo mercado.

**Pré-requisitos.** Fases 1 a 3.

**Janela sugerida.** Quarta 02/12 à noite + após 04/12.

### Entregáveis

| Artefato | Caminho | Status |
|---|---|---|
| Testes de rotulação | `tests/test_labels.py` | 🟢 |
| Testes de preprocessamento | `tests/test_preprocess.py` | 🟢 |
| CI GitHub Actions (lint + test) | `.github/workflows/ci.yml` | 🟢 |
| README polido com badges e GIF | `README.md` | 🟢 |
| Model Card | `reports/model_card.md` | 🟢 |
| Análise SHAP (opcional mas recomendado) | `notebooks/06_interpretability.ipynb` | ⚪ |
| LICENSE MIT | `LICENSE` | 🟢 |

### README deve conter

1. Badge de CI, licença, versão Python.
2. GIF da dashboard no topo.
3. Pergunta de negócio em 3 linhas.
4. Tabela de métricas por modelo.
5. Link para a dashboard deployada.
6. Instruções de reprodução em menos de 5 comandos.
7. Link para o Model Card.
8. Créditos do grupo.

### Model Card deve conter

- Propósito e uso pretendido.
- Dados de treino (origem, período, pré-processamento).
- Métricas e comparações.
- Limitações (viés amostral, circularidade do rótulo).
- Uso inadequado (não usar para decisões de missão real).
- Considerações éticas (baixas aqui, mas o exercício mostra maturidade).

### Critérios de aceite

- CI verde no `main`.
- `pytest` passa.
- README renderiza bonito na página do GitHub.
- Dashboard deployada funcionando, link no README.

---

## Fase 7, Apresentação oral, 🔴 BLOQUEANTE PARA T-A

**Objetivo.** Apresentar em 10 minutos com cobertura das 6 etapas CRISP-DM e responder arguição.

**Pré-requisitos.** Fases 2, 3 e 4.

**Janela sugerida.** Preparação quinta 03/12, apresentação sexta 04/12.

### Entregáveis

| Artefato | Caminho | Status |
|---|---|---|
| Slides | `reports/slides.pdf` ou `slides.pptx` | 🟢 |
| Script da fala (roteiro cronometrado) | `reports/script_apresentacao.md` | 🟢 |
| GIF ou vídeo backup da dashboard | caso o deploy caia no dia | 🟢 |

### Cronometragem dos 10 minutos

| Bloco | Tempo | Quem fala | Conteúdo |
|---|---|---|---|
| Abertura | 1 min | Integrante A | Pergunta de negócio e para quem ela importa |
| Dados e EDA | 2 min | Integrante B | Fonte, variáveis, os 3 gráficos |
| Preparação | 1 min | Integrante C | Rótulo, ausências, decisão sobre o raio |
| Modelagem | 2 min | Integrante D | Dummy → LogReg → RF, validação |
| Avaliação | 2 min | Integrante E | Métricas, matriz, limitações |
| Recomendação | 1 min | Integrante F | Dashboard ao vivo, chamada para ação |
| Encerramento | 1 min | Integrante A | Trabalho futuro |

### Perguntas prováveis de arguição (preparar respostas curtas)

1. "Por que classificação e não agrupamento?"
2. "Se o rótulo vem do raio e vocês tiram o raio das features, o que o modelo está realmente aprendendo?"
3. "Por que acurácia balanceada e não acurácia simples?"
4. "Qual foi a maior fonte de erro do modelo?"
5. "Qual decisão vocês apoiam com esse modelo?"
6. "Qual é a principal limitação?"

### Critérios de aceite

- Ensaio cronometrado pelo menos 2 vezes antes de sexta.
- Dashboard aberta em aba separada no navegador, pronta para demo.
- Cada integrante sabe resumir qualquer etapa (todos podem ser sorteados).

---

## Fase 8, Pós entrega (opcional), ⚪ PORTFÓLIO AVANÇADO

**Objetivo.** Transformar o repositório em peça de portfólio diferenciada. Cronograma aberto.

### Itens

| Item | Benefício | Esforço |
|---|---|---|
| Tracking com MLflow local | Mostra maturidade de MLOps | Baixo |
| Tuning com Optuna | Ganho marginal de métrica | Médio |
| Análise SHAP integrada à dashboard | Interpretabilidade visível | Médio |
| Post no blog pessoal explicando o projeto | Divulgação e narrativa | Médio |
| Fork do projeto adaptado para outra base astronômica | Mostra generalização | Alto |
| Video de 2 min demonstrando no LinkedIn | Visibilidade profissional | Baixo |

Nenhum destes é necessário para a nota ou para o portfólio ser considerado "pronto". São upgrades.

---

## Dependências entre fases

```
Fase 0 (✅ feita)
   │
   ▼
Fase 1 (núcleo src/) ──┬─> Fase 2 (EDA) ─┐
                       │                  ├─> Fase 4 (texto)  ───> ENTREGA 01/12
                       └─> Fase 3 (modelagem) ─────────────────────────┘
                                   │
                                   ▼
                              Fase 5 (dashboard)  ┐
                              Fase 6 (portfolio)  ├─> Fase 7 (apresentação) ───> 04/12
                                                   ┘
                                                   │
                                                   ▼
                                              Fase 8 (pós, aberta)
```

---

## Caminho crítico

Em ordem estrita, com janelas de tempo fechadas:

| Hora de 01/12 | O que fazer | Duração |
|---|---|---|
| 12:30 a 15:00 | Fase 1: preencher os 6 módulos `src/exoplanet/` | 2h30 |
| 15:00 a 16:30 | Fase 2: notebook de EDA + 3 figuras | 1h30 |
| 16:30 a 17:00 | Pausa / almoço atrasado | 30 min |
| 17:00 a 19:00 | Fase 3: notebook de modelagem + figuras de avaliação | 2h |
| 19:00 a 21:00 | Fase 4: preencher texto com números reais, exportar PDF, enviar | 2h |

Margem total disponível de 12:30 a 23:59: ~11h30.
Caminho crítico: 8h30.
Folga: 3h, para imprevistos.

---

## Riscos globais

| Risco | Probabilidade | Impacto | Mitigação |
|---|---|---|---|
| `uv` não reconhece `src/` como pacote | Média | Alto | Adicionar config correta em `pyproject.toml` antes de qualquer `import` |
| LightGBM não compila em macOS | Baixa | Médio | Fallback para Random Forest, já incluído |
| Deploy da dashboard cai no dia da apresentação | Baixa | Alto | GIF gravado como backup, mostrar sem internet |
| Integrante do grupo não entrega sua parte | Média | Médio | Rodízio de leitura cruzada, cada um conhece todas as etapas |
| Classe minoritária (Terrestre) tem muito pouco dado | Alta | Médio | Explicar na seção 6.6 como limitação, não forçar métrica inviável |
| Prazo apertado leva a bugs no texto | Média | Médio | Revisão cruzada obrigatória antes do envio |

---

## Decisões arquiteturais consolidadas

Lista para consulta rápida durante execução e defesa na arguição.

1. **Tabela escolhida.** PSCompPars (não PS), porque entrega 1 linha por planeta e dispensa deduplicação.
2. **Extração.** API TAP, script `download_data.py`, reprodutível.
3. **Rótulo.** Regra por faixas de raio, 5 classes. Fonte: Kopparapu et al. e revisões.
4. **Raio excluído das features.** Decisão metodológica central. Documentar e defender.
5. **Metodologia.** CRISP-DM, 6 etapas explicitamente nomeadas no texto.
6. **Comparação mínima.** Dummy, LogReg, Random Forest. Dois níveis de comparação justificada.
7. **Métricas.** Acurácia balanceada + F1 macro como primárias.
8. **Validação.** 5-fold estratificado, `random_state=42`.
9. **Stack de dashboard.** Streamlit + Plotly, deploy no Streamlit Community Cloud.
10. **Documentação.** README + Model Card como peças de portfólio.
11. **Testes.** Mínimo em `labels.py` e `preprocess.py`, não cobertura total.
12. **CI.** GitHub Actions com lint (ruff) e testes (pytest).
13. **Dados não versionados.** Script baixa, repositório fica leve.
14. **Modelo versionado localmente.** `models/rf_model.joblib`, não vai pro git (pesado), vai pro deploy via build step ou upload manual.

---

## O que NÃO entra neste projeto

Lista explícita de escopo negativo, para evitar scope creep sob pressão.

- Deep learning (PyTorch, Keras). Não melhora tabular pequeno.
- Modelagem de habitabilidade por critérios astrobiológicos complexos.
- Análise de curvas de luz brutas.
- API REST para servir o modelo. A dashboard faz o papel.
- Autenticação, usuários, banco de dados persistente.
- Internacionalização. Texto em português, interface da dashboard em português.
- Integração com outras bases (Kepler, TESS brutos).

Esses itens podem virar Fase 8 depois. Durante 01/12 a 04/12, não existem.
