# PM4 — Visualização de Dados e Business Intelligence

Projeto Mensal 4: construção de visualizações, indicadores e um **dashboard
interativo** a partir da base **Olist** tratada no **PM3**.

## Estrutura

```
PM4/
├── app/
│   └── dashboard.py          # Dashboard interativo (Streamlit) com filtros e KPIs
├── categorias.py             # Dicionário de tradução das categorias (EN -> PT)
├── scripts/
│   ├── gerar_graficos.py     # Gera os 11 gráficos (PNG) usados no relatório
│   └── gerar_docx.py         # Converte o relatório Markdown para .docx
├── graficos/                 # Saída dos gráficos estáticos (.png)
├── relatorio/
│   ├── RELATORIO_PM4.md       # Relatório final (briefing, perguntas, análises)
│   └── RELATORIO_PM4.docx     # Mesmo relatório em Word (gerado a partir do .md)
├── requirements.txt
├── instrucoes.txt            # Enunciado do projeto
└── README.md                 # Este arquivo
```

## Fonte dos dados

Brazilian E-Commerce Public Dataset by Olist (Kaggle) — base tratada no PM3,
lida de `../PM3_Tratamento_Dados/dados_tratados/dataset_final_tratado.csv`.

## Como executar

A partir da pasta `PM4/`:

```bash
# 1. instalar dependências
pip install -r requirements.txt

# 2. (opcional) regenerar os gráficos estáticos do relatório
python scripts/gerar_graficos.py

# 3. (opcional) gerar a versão .docx do relatório
python scripts/gerar_docx.py

# 4. abrir o dashboard interativo
streamlit run app/dashboard.py
```

O dashboard abre em <http://localhost:8501>.

## Gerar os prints do dashboard

O entregável pede prints (ou link) do dashboard. Com o app em execução:

1. Rode `streamlit run app/dashboard.py` e abra o navegador.
2. Capture a **visão geral** (KPIs + gráficos sem filtro).
3. Aplique um filtro (ex.: estado **SP** na barra lateral) e capture
   novamente, evidenciando a interatividade.
4. Salve as imagens em `graficos/` (ex.: `print_dashboard_geral.png`,
   `print_dashboard_filtro_sp.png`) e insira-as na seção 6.3 do relatório.

## Conteúdo do dashboard

- **5 indicadores (KPIs):** faturamento, pedidos únicos, ticket médio,
  avaliação média, % entregue no prazo.
- **8 visualizações + ranking-tabela:** categorias, evolução mensal, estados,
  avaliações, mapa de calor de sazonalidade, dispersão preço × frete,
  histograma de valor do item e meios de pagamento por ano.
  Sem gráficos de pizza/rosca (proibidos no enunciado).
- **4 filtros:** ano, estado (UF), categoria e meio de pagamento.

## Gráficos do relatório (pasta `graficos/`)

11 visualizações estáticas, incluindo tipos complexos: **Pareto**, **dois
mapas de calor** (sazonalidade e correlação), **dispersão com linha de
tendência**, **histograma** e **barras empilhadas 100%**.
