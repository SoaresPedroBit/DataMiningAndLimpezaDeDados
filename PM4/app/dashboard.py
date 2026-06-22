"""
PM4 - Dashboard interativo (Streamlit) sobre a base Olist tratada no PM3.

Executar a partir da pasta PM4:
    streamlit run app/dashboard.py

Contém:
  - Título e fonte dos dados
  - Filtros interativos (ano, estado, categoria, meio de pagamento)
  - Indicadores principais (KPIs)
  - Gráficos que respondem às perguntas analíticas do relatório
"""

import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# ---------------------------------------------------------------------------
# Configuração
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parents[1]
PROJ_DIR = BASE_DIR.parent
sys.path.insert(0, str(BASE_DIR))
from categorias import traduzir  # noqa: E402
DADOS = PROJ_DIR / "PM3_Tratamento_Dados" / "dados_tratados" / "dataset_final_tratado.csv"

st.set_page_config(page_title="PM4 — Dashboard Olist", page_icon="📊", layout="wide")

ROTULO_PAGAMENTO = {
    "credit_card": "Cartão de crédito",
    "boleto": "Boleto",
    "voucher": "Voucher",
    "debit_card": "Cartão de débito",
}
MESES_NOME = {
    1: "Jan", 2: "Fev", 3: "Mar", 4: "Abr", 5: "Mai", 6: "Jun",
    7: "Jul", 8: "Ago", 9: "Set", 10: "Out", 11: "Nov", 12: "Dez",
}


@st.cache_data
def carregar_dados() -> pd.DataFrame:
    df = pd.read_csv(DADOS)
    df["data_pedido"] = pd.to_datetime(df["order_purchase_timestamp"], errors="coerce")
    df["mes_ref"] = df["data_pedido"].dt.to_period("M").dt.to_timestamp()
    df["pagamento_pt"] = df["payment_type"].map(ROTULO_PAGAMENTO).fillna(df["payment_type"])
    df["categoria_pt"] = traduzir(df["product_category_grouped"])
    return df


def fmt_reais(v: float) -> str:
    if abs(v) >= 1_000_000:
        return f"R$ {v/1_000_000:.2f} mi"
    if abs(v) >= 1_000:
        return f"R$ {v/1_000:.1f} mil"
    return f"R$ {v:,.2f}"


df = carregar_dados()

# ---------------------------------------------------------------------------
# Cabeçalho
# ---------------------------------------------------------------------------
st.title("📊 Dashboard de Vendas — E-Commerce Olist")
st.caption(
    "Fonte: Brazilian E-Commerce Public Dataset by Olist (Kaggle). "
    "Base tratada no PM3 · Projeto Mensal 4."
)

# ---------------------------------------------------------------------------
# Filtros (sidebar)
# ---------------------------------------------------------------------------
st.sidebar.header("Filtros")

anos = sorted(df["ano_pedido"].dropna().unique().astype(int))
anos_sel = st.sidebar.multiselect("Ano do pedido", anos, default=anos)

estados = sorted(df["customer_state"].dropna().unique())
estados_sel = st.sidebar.multiselect(
    "Estado do cliente (UF)", estados, default=[],
    help="Vazio = todos os estados",
)

categorias = sorted(df["categoria_pt"].dropna().unique())
cat_sel = st.sidebar.multiselect(
    "Categoria do produto", categorias, default=[],
    help="Vazio = todas as categorias",
)

pagamentos = sorted(df["pagamento_pt"].dropna().unique())
pag_sel = st.sidebar.multiselect("Meio de pagamento", pagamentos, default=pagamentos)

# Aplica filtros
f = df.copy()
if anos_sel:
    f = f[f["ano_pedido"].isin(anos_sel)]
if estados_sel:
    f = f[f["customer_state"].isin(estados_sel)]
if cat_sel:
    f = f[f["categoria_pt"].isin(cat_sel)]
if pag_sel:
    f = f[f["pagamento_pt"].isin(pag_sel)]

st.sidebar.markdown("---")
st.sidebar.metric("Registros filtrados", f"{len(f):,}".replace(",", "."))

if f.empty:
    st.warning("Nenhum registro para os filtros selecionados. Ajuste os filtros.")
    st.stop()

# ---------------------------------------------------------------------------
# Indicadores principais (KPIs)
# ---------------------------------------------------------------------------
faturamento = f["price"].sum()
n_pedidos = f["order_id"].nunique()
ticket = f["price"].mean()
review_medio = f["review_score"].mean()
prazo = f["entregue_no_prazo"].mean() * 100

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Faturamento", fmt_reais(faturamento))
c2.metric("Pedidos únicos", f"{n_pedidos:,}".replace(",", "."))
c3.metric("Ticket médio (item)", fmt_reais(ticket))
c4.metric("Avaliação média", f"{review_medio:.2f} ⭐")
c5.metric("Entregue no prazo", f"{prazo:.1f}%")

st.markdown("---")

# ---------------------------------------------------------------------------
# Linha 1 de gráficos: categorias + evolução temporal
# ---------------------------------------------------------------------------
col_a, col_b = st.columns(2)

with col_a:
    st.subheader("Top 10 categorias por faturamento")
    top_cat = (
        f.groupby("categoria_pt")["price"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )
    fig_cat = px.bar(
        top_cat, x="price", y="categoria_pt",
        orientation="h", color="price", color_continuous_scale="Teal",
        labels={"price": "Faturamento (R$)", "categoria_pt": ""},
    )
    fig_cat.update_layout(yaxis=dict(autorange="reversed"), coloraxis_showscale=False,
                          margin=dict(l=10, r=10, t=10, b=10), height=400)
    st.plotly_chart(fig_cat, use_container_width=True)

with col_b:
    st.subheader("Evolução do faturamento mensal")
    serie = f.dropna(subset=["mes_ref"]).groupby("mes_ref")["price"].sum().reset_index()
    fig_lin = px.area(
        serie, x="mes_ref", y="price", markers=True,
        labels={"mes_ref": "Mês", "price": "Faturamento (R$)"},
    )
    fig_lin.update_traces(line_color="#1f6f54")
    fig_lin.update_layout(margin=dict(l=10, r=10, t=10, b=10), height=400)
    st.plotly_chart(fig_lin, use_container_width=True)

# ---------------------------------------------------------------------------
# Linha 2 de gráficos: estados + avaliações
# ---------------------------------------------------------------------------
col_c, col_d = st.columns(2)

with col_c:
    st.subheader("Top 10 estados por volume de pedidos")
    top_uf = f["customer_state"].value_counts().head(10).reset_index()
    top_uf.columns = ["UF", "qtd"]
    fig_uf = px.bar(
        top_uf, x="UF", y="qtd", color="qtd", color_continuous_scale="Sunsetdark",
        labels={"qtd": "Nº de itens/pedidos", "UF": "Estado"},
    )
    fig_uf.update_layout(coloraxis_showscale=False,
                         margin=dict(l=10, r=10, t=10, b=10), height=400)
    st.plotly_chart(fig_uf, use_container_width=True)

with col_d:
    st.subheader("Distribuição das avaliações")
    dist = f["review_score"].value_counts().sort_index().reset_index()
    dist.columns = ["nota", "qtd"]
    dist["nota"] = dist["nota"].astype(int).astype(str)
    fig_rev = px.bar(
        dist, x="nota", y="qtd", color="nota",
        color_discrete_sequence=["#c0392b", "#e67e22", "#f1c40f", "#7dcea0", "#1f6f54"],
        labels={"qtd": "Nº de avaliações", "nota": "Nota (1 a 5)"},
    )
    fig_rev.update_layout(showlegend=False,
                          margin=dict(l=10, r=10, t=10, b=10), height=400)
    st.plotly_chart(fig_rev, use_container_width=True)

# ---------------------------------------------------------------------------
# Linha 3: mapa de calor de sazonalidade + dispersão preço x frete
# ---------------------------------------------------------------------------
col_e, col_f = st.columns(2)

with col_e:
    st.subheader("Mapa de calor — faturamento por ano × mês")
    haz = f.dropna(subset=["data_pedido"]).copy()
    piv = haz.pivot_table(index="ano_pedido", columns="mes_pedido",
                          values="price", aggfunc="sum").reindex(columns=range(1, 13))
    if 2018 in piv.index:
        piv.loc[2018, range(9, 13)] = None
    piv.columns = [MESES_NOME[m] for m in piv.columns]
    fig_hm = px.imshow(
        piv / 1000, text_auto=".0f", aspect="auto",
        color_continuous_scale="YlGnBu",
        labels=dict(x="Mês", y="Ano", color="R$ mil"),
    )
    fig_hm.update_layout(margin=dict(l=10, r=10, t=10, b=10), height=400,
                         coloraxis_showscale=False)
    st.plotly_chart(fig_hm, use_container_width=True)

with col_f:
    st.subheader("Dispersão — valor do item × frete")
    disp = f.dropna(subset=["price", "freight_value"])
    disp = disp[(disp["price"] <= 600) & (disp["freight_value"] <= 120)]
    disp = disp.sample(min(5000, len(disp)), random_state=42)
    disp = disp.assign(Envio=disp["interestadual"].map({True: "Interestadual",
                                                         False: "Mesmo estado"}))
    fig_sc = px.scatter(
        disp, x="price", y="freight_value", color="Envio", opacity=0.45,
        color_discrete_map={"Interestadual": "#c0392b", "Mesmo estado": "#1f6f54"},
        labels={"price": "Valor do item (R$)", "freight_value": "Frete (R$)"},
        trendline="ols", trendline_scope="overall", trendline_color_override="#34495e",
    )
    fig_sc.update_layout(margin=dict(l=10, r=10, t=10, b=10), height=400,
                         legend=dict(orientation="h", y=1.1))
    st.plotly_chart(fig_sc, use_container_width=True)

# ---------------------------------------------------------------------------
# Linha 4: histograma de ticket + meios de pagamento por ano (barras)
# ---------------------------------------------------------------------------
col_g, col_h = st.columns(2)

with col_g:
    st.subheader("Distribuição do valor do item (≤ R$ 500)")
    hp = f.loc[f["price"] <= 500, "price"]
    fig_h = px.histogram(hp, nbins=40, color_discrete_sequence=["#2a8a7a"],
                         labels={"value": "Valor do item (R$)"})
    fig_h.add_vline(x=f["price"].mean(), line_dash="dash", line_color="#c0392b",
                    annotation_text="Média")
    fig_h.update_layout(showlegend=False, margin=dict(l=10, r=10, t=10, b=10),
                        height=400, yaxis_title="Frequência")
    st.plotly_chart(fig_h, use_container_width=True)

with col_h:
    st.subheader("Composição dos meios de pagamento por ano")
    pag = (f.pivot_table(index="ano_pedido", columns="pagamento_pt",
                         values="order_id", aggfunc="count", fill_value=0))
    prop = (pag.div(pag.sum(axis=1), axis=0) * 100).reset_index()
    prop_long = prop.melt(id_vars="ano_pedido", var_name="Meio", value_name="pct")
    fig_pg = px.bar(
        prop_long, x="ano_pedido", y="pct", color="Meio",
        color_discrete_sequence=px.colors.sequential.Teal_r,
        labels={"ano_pedido": "Ano", "pct": "Participação (%)"},
    )
    fig_pg.update_layout(barmode="stack", margin=dict(l=10, r=10, t=10, b=10),
                         height=400, legend=dict(orientation="h", y=-0.2))
    st.plotly_chart(fig_pg, use_container_width=True)

# ---------------------------------------------------------------------------
# Linha 5: ranking por estado (tabela)
# ---------------------------------------------------------------------------
st.subheader("Ranking — desempenho por estado")
rank = (
    f.groupby("customer_state")
    .agg(faturamento=("price", "sum"),
         pedidos=("order_id", "nunique"),
         ticket_medio=("price", "mean"),
         avaliacao=("review_score", "mean"))
    .sort_values("faturamento", ascending=False)
    .head(10)
    .reset_index()
)
rank.columns = ["UF", "Faturamento", "Pedidos", "Ticket médio", "Avaliação"]
st.dataframe(
    rank.style.format({
        "Faturamento": "R$ {:,.0f}",
        "Ticket médio": "R$ {:,.2f}",
        "Avaliação": "{:.2f}",
        "Pedidos": "{:,.0f}",
    }),
    use_container_width=True, hide_index=True,
)

st.markdown("---")
st.caption("PM4 · Visualização de Dados e BI — dados tratados no PM3 (Olist / Kaggle).")
