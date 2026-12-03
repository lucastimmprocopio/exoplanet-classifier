# Script da apresentação — Classificação Morfológica de Exoplanetas

**Duração:** 10 min + 5 min arguição · **Data:** 04/12/2026

> O roadmap divide em 6 blocos entre integrantes A-F. Em apresentação individual, um só locutor conduz todos; os tempos continuam valendo.

---

## Bloco 1 · Abertura (1 min)

> "Boa tarde. Vou apresentar um projeto de classificação morfológica de exoplanetas usando aprendizado de máquina sobre o catálogo PSCompPars da NASA.
>
> A pergunta de negócio é simples: **dado um exoplaneta descrito por massa, período orbital, insolação e parâmetros da sua estrela — mas sem saber o raio dele — eu consigo prever a que classe morfológica ele pertence?** Terrestre, Super Terra, Mini Netuno, Netuniano ou Gigante Gasoso.
>
> Isso importa para triagem de alvos observacionais. Antes de agendar tempo de telescópio para estudo de atmosfera, você quer um palpite rápido de que tipo de planeta tem pela frente."

---

## Bloco 2 · Dados e EDA (2 min)

> "Usei a tabela PSCompPars do NASA Exoplanet Archive, puxada via API TAP com um script reprodutível. São **6.473 planetas e 704 colunas** no bruto.
>
> Três gráficos de EDA guiaram as decisões.
>
> **Gráfico 1 — vale de Fulton.** A distribuição de raios tem dois picos separados por uma lacuna em torno de 1,8 R⊕. Esse vale é um achado de Fulton et al. 2017 e justifica usar o raio como discriminador morfológico.
>
> **Gráfico 2 — massa × raio por classe.** A zona de 2 a 10 M⊕ concentra a ambiguidade entre super terras e mini netunos — isso prevê onde o modelo vai errar.
>
> **Gráfico 3 — métodos ao longo do tempo.** 74% do catálogo vem de trânsito, dominante desde 2014. Isso enviesa a amostra a favor de planetas quentes e de período curto — e eu documento isso como limitação."

---

## Bloco 3 · Preparação (1 min)

> "Duas decisões importantes na preparação.
>
> **Primeira:** os rótulos vêm de uma regra determinística baseada em faixas de raio (Kopparapu e revisões). 5 classes.
>
> **Segunda — e essa é a decisão metodológica central do projeto —** o raio planetário **não** entra como feature de entrada. Ele é a variável que define o rótulo. Se eu incluísse, estaria pedindo para o modelo adivinhar o próprio rótulo. É circular.
>
> Ausências são baixas nas colunas críticas — 0,48% em `pl_bmasse`. A imputação por mediana fica dentro do pipeline, aplicada depois do split, para não vazar."

---

## Bloco 4 · Modelagem (2 min)

> "Comparei três modelos em dois níveis.
>
> **Primeiro nível:** o Dummy, que sempre chuta a classe majoritária. Serve para provar que o modelo aprendeu alguma coisa.
>
> **Segundo nível:** uma regressão logística, para medir se a não linearidade compensa.
>
> **Terceiro:** o modelo principal, Random Forest com 400 árvores, `class_weight="balanced"` para lidar com desbalanceamento, e `random_state=42`.
>
> Protocolo: split 80/20 estratificado, validação cruzada 5-fold estratificada."

---

## Bloco 5 · Avaliação (2 min)

> "Métricas primárias: acurácia balanceada e F1 macro — acurácia simples engana com classes desbalanceadas.
>
> **Resultado:**
> - Dummy: 0,200 de acurácia balanceada.
> - LogReg: 0,673.
> - **Random Forest: 0,958.**
>
> Isso é +75,8 pontos percentuais sobre o Dummy — o modelo aprendeu. E +28,5 pp sobre a LogReg — a não linearidade compensa.
>
> **Matriz de confusão.** Como a EDA previu, o erro residual se concentra na fronteira Super Terra ↔ Mini Netuno. É um erro interpretável.
>
> **Limitações honestas:**
> 1. Os atributos engineered `density_proxy` e `radius_ratio` ainda usam o raio no cálculo. É circularidade residual — admito e documento no Model Card.
> 2. 74% do catálogo é trânsito: o modelo generaliza dentro desse viés.
> 3. A classe Netuniano tem só 4,9% da base — métricas da classe são as menos estáveis."

---

## Bloco 6 · Recomendação e dashboard (1 min)

> "Para que serve isso? Montei uma dashboard Streamlit com quatro páginas: panorama do catálogo, exploração interativa com filtros, um **classificador ao vivo** onde você informa os parâmetros e recebe a classe predita e as probabilidades, e uma página sobre o modelo com o Model Card.
>
> Sugiro um limiar de confiança de 0,60 — abaixo disso, mostrar as duas classes mais prováveis em vez de forçar uma só.
>
> **Demo rápida.** [Abrir a aba da dashboard, preset Kepler-22 b → Mini Netuno.]"

---

## Bloco 7 · Encerramento (1 min)

> "Para fechar, dois pontos.
>
> **Trabalho futuro:**
> - Substituir `density_proxy` por uma densidade inferida só de massa e insolação, eliminando a circularidade residual.
> - Testar com planetas futuros detectados por outros métodos (RV, imaging) para validar a generalização fora do viés de trânsito.
>
> **E, principalmente, o que eu levo desse projeto:** CRISP-DM não é burocracia — a decisão de tirar o raio das features só foi possível porque a etapa 2, o entendimento do dado, antecedeu a modelagem. Se eu tivesse ido direto para scikit-learn, teria publicado 99% de acurácia espúria.
>
> Obrigado. Repositório no GitHub, dashboard em deploy, Model Card linkado no README. Perguntas?"

---

## Perguntas prováveis de arguição (respostas curtas)

### 1. "Por que classificação e não agrupamento?"

> "Porque existe uma taxonomia aceita pela literatura (Kopparapu et al. e revisões), com classes bem definidas por faixas de raio. Agrupamento faria sentido se a estrutura das classes fosse desconhecida — não é o caso. Classificação me dá, de brinde, uma métrica concreta contra uma verdade de referência."

### 2. "Se o rótulo vem do raio e vocês tiram o raio das features, o que o modelo está realmente aprendendo?"

> "Está aprendendo a **relação física** entre massa, insolação, parâmetros estelares e o raio resultante. A física por trás disso é real: um planeta de 300 M⊕ com insolação alta em órbita curta tende a inchar e virar gigante gasoso. O modelo captura esse acoplamento. Admito uma circularidade residual via `density_proxy` e `radius_ratio`, que ainda usam o raio — está documentado como limitação."

### 3. "Por que acurácia balanceada e não acurácia simples?"

> "Porque as classes são desbalanceadas. O Dummy, só chutando a classe majoritária, atinge aproximadamente 34% de acurácia simples — parece bom, mas o modelo não aprendeu nada. Acurácia balanceada é a média das taxas de acerto por classe, e expõe isso: o Dummy cai para 0,200."

### 4. "Qual foi a maior fonte de erro do modelo?"

> "A fronteira entre Super Terra e Mini Netuno, na região de 2 a 4 R⊕. Isso é consistente com o vale de Fulton e com a literatura — a transição física entre planetas rochosos grandes e envelopados com hidrogênio é gradual. Em termos práticos, uma predição Super Terra ou Mini Netuno com confiança abaixo de 0,60 deve ser tratada como 'provavelmente um dos dois'."

### 5. "Qual decisão vocês apoiam com esse modelo?"

> "Triagem exploratória: priorização de candidatos para estudo de atmosfera ou missão de caracterização. Não substitui análise espectroscópica. É um primeiro filtro barato."

### 6. "Qual é a principal limitação?"

> "A dependência do viés amostral do método de trânsito — 74% do catálogo. O modelo funciona bem dentro desse regime (planetas quentes, período curto, estrelas brilhantes). Fora dele, confiança cai. A próxima iteração testaria em amostra de velocidade radial pura."

---

## Checklist pré-apresentação

- [ ] Ensaio cronometrado pelo menos 2 vezes antes de sexta
- [ ] Dashboard aberta em aba separada, preset Kepler-22 b carregado
- [ ] GIF de backup salvo offline caso o deploy caia
- [ ] PDF do relatório final impresso ou acessível
- [ ] Quem apresenta cada bloco (se em grupo) definido por escrito
