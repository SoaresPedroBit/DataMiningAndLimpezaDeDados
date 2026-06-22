# Projeto Mensal 4 — Visualização de Dados e Business Intelligence

**Disciplina:** Visualização de Dados / Business Intelligence
**Base:** Brazilian E-Commerce Public Dataset by Olist (tratada no PM3)
**Data:** Junho de 2026

**Autores:**
- Pedro Lucas de Oliveira Soares
- Fabiano da Silva Santos
- Pedro Henrique Alves
- Felipe Jacinto Camilo

---

## 1. Introdução

Este projeto dá continuidade ao **PM3 — Tratamento de Dados**. Enquanto o PM3
teve como foco a preparação da base (ingestão, limpeza, padronização e
validação de qualidade), o PM4 utiliza esse **dataset final tratado** para
transformar os dados em **gráficos, indicadores e um dashboard interativo**
que apoiem a tomada de decisão.

O princípio que guiou a construção foi simples: cada gráfico precisa
responder a uma pergunta. Por isso, partimos de perguntas analíticas e só
então escolhemos as visualizações.

### 1.1. Tema da base

A base trata de **vendas de e-commerce no Brasil**. Reúne aproximadamente
**99 mil pedidos** realizados entre 2016 e 2018 em diversos marketplaces
atendidos pela Olist, com informações de produtos, categorias, valores,
pagamentos, avaliações de clientes, localização e logística de entrega.

Após o tratamento do PM3, a base materializa **112.650 registros** (1 linha
por item de pedido) e **47 colunas**.

### 1.2. Fonte dos dados

- **Origem:** *Brazilian E-Commerce Public Dataset by Olist*, publicado no
  Kaggle pela Olist Store.
- **Link:** <https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce>
- **Licença:** CC BY-NC-SA 4.0
- **Período coberto:** setembro/2016 a outubro/2018.

### 1.3. Relação com o PM3

O PM4 consome diretamente o arquivo
`PM3_Tratamento_Dados/dados_tratados/dataset_final_tratado.csv`, produzido
pelo pipeline do PM3. Esse tratamento foi essencial para o PM4 porque já
entregou colunas derivadas que viabilizam as análises sem retrabalho, por
exemplo:

| Recurso criado no PM3 | Uso no PM4 |
|---|---|
| `ano_pedido`, `mes_pedido`, `trimestre_pedido` | Análises de evolução temporal |
| `valor_total_pedido`, `faixa_preco` | Indicadores de faturamento e ticket |
| `product_category_grouped` | Agrupamento de categorias para os rankings |
| `tempo_entrega_dias`, `atraso_entrega_dias`, `entregue_no_prazo` | Indicadores logísticos |
| `satisfacao`, `review_score` | Análise de satisfação do cliente |
| `customer_state`, `interestadual` | Análise regional |

---

## 2. Briefing da visualização

| Item | Definição |
|---|---|
| **Tema da base** | Vendas de e-commerce brasileiro (Olist), 2016–2018. |
| **Problema que ajuda a entender** | Onde está concentrado o faturamento, como as vendas evoluem no tempo e o que influencia a satisfação do cliente. |
| **Quem usaria para decidir** | Gestão comercial e de marketing (foco de categorias e regiões), equipe de logística (prazos de entrega) e diretoria (visão geral de desempenho). |
| **Indicadores principais** | Faturamento total, nº de pedidos, ticket médio, avaliação média, % entregue no prazo. |

### 2.1. Perguntas analíticas

1. **Quais categorias de produto concentram o maior faturamento?**
   (concentração de resultados em poucas categorias)
2. **Como o faturamento evolui ao longo do tempo?**
   (crescimento ou queda no período)
3. **Quais estados concentram o maior volume de vendas?**
   (distribuição regional)
4. **Como os clientes avaliam suas compras e o que influencia essa nota?**
   (satisfação e relação com o tempo de entrega)
5. **Quais meios de pagamento os clientes mais utilizam?**
   (perfil de pagamento)

---

## 3. Indicadores utilizados (KPIs)

Calculados sobre a base completa (e recalculados dinamicamente no dashboard
conforme os filtros):

| Indicador | Valor (base completa) | Fórmula |
|---|---|---|
| **Faturamento total** | **R$ 13,59 milhões** | soma de `price` |
| **Pedidos únicos** | **98.666** | contagem distinta de `order_id` |
| **Ticket médio (por item)** | **R$ 120,65** | média de `price` |
| **Avaliação média** | **4,03 ⭐** | média de `review_score` |
| **Entregue no prazo** | **90,1%** | média de `entregue_no_prazo` |

Indicadores complementares: frete médio R$ 19,99; média de 3,0 parcelas;
63,8% dos pedidos são interestaduais.

---

## 4. Planejamento dos gráficos

Foram planejados **11 gráficos**, incluindo tipos mais complexos (Pareto,
mapas de calor, dispersão com tendência e histograma). **Não foi utilizado
gráfico de pizza/rosca**, vedado pelo enunciado; a composição percentual é
mostrada por barras empilhadas 100%.

| # | Título | Tipo | Colunas | Pergunta que responde | Justificativa |
|---|---|---|---|---|---|
| 1 | Top 10 categorias por faturamento | Barras horizontais | `categoria_pt`, `price` | P1 — concentração por categoria | Barras horizontais facilitam comparar e ranquear muitas categorias com rótulos legíveis. |
| 2 | Pareto de categorias | Barras + linha de % acumulado | `categoria_pt`, `price` | P1 — concentração (regra 80/20) | O Pareto mostra simultaneamente o valor de cada categoria e o quanto poucas concentram o total. |
| 3 | Evolução do faturamento mensal | Linha / área | `order_purchase_timestamp`, `price` | P2 — crescimento no tempo | Gráfico de linha é o padrão para evidenciar tendência de uma série temporal. |
| 4 | Faturamento por ano × mês | Mapa de calor | `ano_pedido`, `mes_pedido`, `price` | P2 — sazonalidade | O heatmap revela padrões sazonais cruzando duas dimensões temporais em uma matriz de cores. |
| 5 | Top 10 estados por volume | Barras (colunas) | `customer_state` | P3 — distribuição regional | Colunas comparam volumes entre categorias discretas (UFs) de forma direta. |
| 6 | Distribuição do valor do item | Histograma | `price` | Perfil de preços / ticket | Mostra a forma da distribuição (assimetria à direita) e posiciona média vs mediana. |
| 7 | Distribuição das avaliações | Colunas (frequência) | `review_score` | P4 — satisfação | Mostra a frequência de cada nota e revela a forma da distribuição. |
| 8 | Tempo de entrega por nota | Boxplot | `review_score`, `tempo_entrega_dias` | P4 — o que influencia a nota | Boxplot compara a distribuição de uma variável numérica entre grupos. |
| 9 | Valor do item × frete | Dispersão + tendência | `price`, `freight_value`, `interestadual` | Relação preço/frete e impacto do envio | A dispersão revela correlação e o efeito de pedidos interestaduais no frete. |
| 10 | Correlação entre variáveis | Mapa de calor | 9 variáveis numéricas | O que se relaciona na base | A matriz de correlação resume, em uma figura, todas as relações lineares entre as métricas. |
| 11 | Meios de pagamento por ano | Barras empilhadas 100% | `payment_type`, `ano_pedido` | P5 — perfil de pagamento | Substitui a pizza (proibida) e ainda mostra a evolução da composição ano a ano. |

---

## 5. Visualizações construídas e interpretação

> Os gráficos abaixo estão em `PM4/graficos/` e são reproduzíveis com
> `python scripts/gerar_graficos.py`. As categorias, que na base vêm em
> inglês (`product_category_grouped`), foram traduzidas para português via
> `categorias.py`.

### 5.1. Top 10 categorias por faturamento

![Faturamento por categoria](../graficos/g1_faturamento_categoria.png)

**Interpretação:** o faturamento é concentrado. As **3 categorias de topo
respondem por 33,7% de toda a receita**, e o grupo **Outros** (categorias de
menor volume agregadas no PM3) lidera com 15,6%. Logo na sequência aparecem
**Saúde e beleza**, **Relógios e presentes** e **Cama, mesa e banho**. Essa
concentração indica que ações comerciais e de estoque nas categorias líderes
têm maior impacto no resultado — devem receber prioridade na tomada de
decisão.

### 5.2. Pareto — concentração do faturamento por categoria

![Pareto de categorias](../graficos/g2_pareto_categorias.png)

**Interpretação:** o Pareto confirma e quantifica a concentração. A linha de
percentual acumulado mostra que **as 9 maiores categorias (de 22) já somam
cerca de 80% do faturamento** — um padrão próximo da regra 80/20. Em termos
práticos, monitorar e abastecer bem esse núcleo de categorias garante o
controle da maior parte da receita, enquanto a cauda longa tem peso
individual pequeno.

### 5.3. Evolução do faturamento mensal

![Evolução mensal](../graficos/g3_evolucao_mensal.png)

**Interpretação:** há **forte tendência de crescimento** entre 2017 e meados
de 2018. As vendas saltam de patamares baixos no início de 2017 para
acima de R$ 800 mil/mês em 2018. Destaca-se o **pico de novembro/2017
(R$ 1,01 milhão)**, compatível com a **Black Friday** — um sinal claro de
sazonalidade que deve orientar planejamento de campanhas e estoque. A queda
das pontas extremas da série (2016 e set/2018) decorre de meses com coleta
parcial de dados, por isso foram recortados.

### 5.4. Mapa de calor — faturamento por ano × mês

![Heatmap sazonalidade](../graficos/g4_heatmap_sazonalidade.png)

**Interpretação:** o mapa de calor cruza ano e mês e torna a **sazonalidade
visível pela intensidade da cor**. Fica evidente o salto de patamar de 2017
para 2018 (linha de 2018 inteira mais escura) e o destaque de **Nov/2017
(R$ 1.010 mil)**, célula mais intensa de 2017. As células em branco
correspondem a meses sem coleta completa de dados. Esse panorama ajuda a
planejar estoque e campanhas para os meses historicamente mais fortes.

### 5.5. Top 10 estados por volume de pedidos

![Pedidos por estado](../graficos/g5_pedidos_estado.png)

**Interpretação:** as vendas são **geograficamente concentradas no
Sudeste**. **São Paulo sozinho representa 42,1%** dos registros e, somado a
RJ e MG, chega a **66,7%**. A região Sudeste concentra **65,4% do
faturamento**. Isso revela tanto dependência de um único mercado quanto
**oportunidade de expansão** nas demais regiões, hoje sub-representadas.

### 5.6. Histograma do valor do item

![Histograma de preço](../graficos/g6_histograma_preco.png)

**Interpretação:** a distribuição de preços é **fortemente assimétrica à
direita**: a maior parte dos itens custa pouco e há uma cauda longa de
produtos caros. Por isso a **média (R$ 120,65) é bem maior que a mediana
(R$ 74,90)** — metade dos itens é vendida por menos de R$ 75. Para decisão,
isso mostra que o negócio é movido por **alto volume de itens de baixo
valor**, e que a média isolada superestima o "produto típico".

### 5.7. Distribuição das avaliações

![Avaliações](../graficos/g7_avaliacoes.png)

**Interpretação:** a satisfação é **majoritariamente positiva**: **74,9% das
avaliações são nota 4 ou 5**, com a nota 5 isolada respondendo por 56%.
Porém, há um ponto de atenção: a **nota 1 concentra 12,5%** das avaliações —
mais do que as notas 2 e 3. Esse padrão "muitos satisfeitos, mas uma cauda
relevante de insatisfeitos" sugere investigar o que gera as piores
experiências.

### 5.8. Tempo de entrega por nota de avaliação

![Entrega x nota](../graficos/g8_entrega_vs_nota.png)

**Interpretação:** o boxplot conecta as visualizações 5.7 e 5.8 e responde
"o que influencia a nota". Existe **relação clara: quanto maior o tempo de
entrega, pior a avaliação**. Pedidos com **nota 5 levaram em média 10,7
dias**, enquanto os de **nota 1 levaram 19,6 dias** — quase o dobro. A
mediana e a dispersão também crescem nas notas baixas. **Logística é,
portanto, alavanca direta de satisfação:** reduzir prazos tende a elevar as
notas.

### 5.9. Dispersão — valor do item × frete

![Dispersão preço x frete](../graficos/g9_dispersao_preco_frete.png)

**Interpretação:** a dispersão mostra uma **relação positiva moderada** entre
valor do item e frete (a tendência sobe da esquerda para a direita), mas o
fator mais visível é o **tipo de envio**: os pontos vermelhos (pedidos
**interestaduais**, 63,8% do total) concentram-se nos **fretes mais altos**,
enquanto os verdes (mesmo estado) ficam na faixa baixa. Confirma que a
**distância logística encarece o frete** — relevante para política de fretes
e localização de centros de distribuição.

### 5.10. Mapa de calor — correlação entre variáveis

![Heatmap de correlação](../graficos/g10_heatmap_correlacao.png)

**Interpretação:** a matriz de correlação resume as relações da base. Os
destaques: **peso × frete (0,61)** e **preço × frete (0,41)** — frete sobe
com produtos mais pesados e caros; **tempo de entrega × atraso (0,60)**; e,
sobretudo, as correlações **negativas da avaliação com tempo de entrega
(−0,30) e atraso (−0,23)** — quanto mais demora/atrasa, menor a nota. Isso
reforça, agora de forma quantitativa, a conclusão do boxplot: **entrega é o
principal driver de satisfação na base**.

### 5.11. Composição dos meios de pagamento por ano

![Pagamento por ano](../graficos/g11_pagamento_por_ano.png)

**Interpretação:** em vez de uma pizza (proibida), as barras empilhadas 100%
mostram a composição **e sua estabilidade ao longo do tempo**. O **cartão de
crédito domina (~76–78% ao ano)**, seguido do **boleto (~19–21%)**; débito e
voucher são residuais. A proporção quase não muda entre 2016, 2017 e 2018,
indicando um **comportamento de pagamento consolidado** — políticas de
parcelamento no crédito seguem sendo o fator mais sensível para a conversão.

---

## 6. Dashboard final

Construímos um **dashboard interativo em Streamlit**
(`app/dashboard.py`) que reúne os principais resultados em uma única tela.

### 6.1. Componentes

- **Título e fonte dos dados** no cabeçalho (Olist / Kaggle, base do PM3).
- **5 indicadores principais (KPIs)** no topo, recalculados conforme os
  filtros: faturamento, pedidos únicos, ticket médio, avaliação média e
  % entregue no prazo. *(o mínimo exigido é 3)*
- **8 gráficos + 1 ranking-tabela:** categorias (barras), evolução mensal
  (linha), estados (barras), avaliações (colunas), **mapa de calor de
  sazonalidade**, **dispersão preço × frete com tendência**, histograma de
  valor do item e meios de pagamento por ano (barras empilhadas). Nenhum
  gráfico de pizza/rosca. *(o mínimo exigido é 4)*
- **4 filtros interativos** na barra lateral: **ano**, **estado (UF)**,
  **categoria** e **meio de pagamento**. *(o mínimo exigido é 1)*

Todos os elementos são reativos: ao alterar um filtro, KPIs e gráficos se
atualizam automaticamente.

### 6.2. Como executar

```bash
# a partir da pasta PM4
pip install -r requirements.txt
streamlit run app/dashboard.py
```

O navegador abre em `http://localhost:8501`.

### 6.3. Prints do dashboard



---

## 7. Conclusão

A análise da base Olist tratada no PM3 permitiu transformar dados em
informação acionável. Os principais achados:

1. **Faturamento concentrado** em poucas categorias (top 3 = 33,7%).
2. **Crescimento consistente** das vendas em 2017–2018, com pico sazonal de
   Black Friday em novembro.
3. **Forte concentração regional** no Sudeste (SP = 42% dos pedidos),
   apontando dependência de mercado e espaço para expansão.
4. **Satisfação alta** (75% de notas 4–5), porém com cauda relevante de
   insatisfeitos, **fortemente associada ao tempo de entrega** — pedidos mal
   avaliados demoram quase o dobro.
5. **Cartão de crédito** como meio de pagamento dominante (76%).

Para a tomada de decisão, isso recomenda: priorizar as categorias e regiões
líderes, planejar estoque/campanhas para a sazonalidade, **investir em
redução de prazo de entrega como alavanca de satisfação** e diversificar
geograficamente as vendas.

O PM4 cumpriu o objetivo de partir de uma base real tratada e produzir
visualizações que respondem a perguntas de negócio, consolidadas em um
dashboard interativo.

---

### Fonte dos dados

Brazilian E-Commerce Public Dataset by Olist — Kaggle
(<https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce>),
licença CC BY-NC-SA 4.0. Base tratada no Projeto Mensal 3.
