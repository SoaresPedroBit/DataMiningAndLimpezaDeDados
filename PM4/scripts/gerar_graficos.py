"""
PM4 - Geração das visualizações estáticas (PNG) para o relatório.

Lê a base tratada no PM3 e gera os gráficos que compõem as "visualizações
construídas" do relatório, salvando em PM4/graficos/. Não utiliza gráficos
de pizza/rosca (proibidos no enunciado); inclui tipos mais complexos como
Pareto, mapas de calor, dispersão e histograma.

Uso:
    python scripts/gerar_graficos.py
"""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
import seaborn as sns

# ---------------------------------------------------------------------------
# Configuração geral
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parents[1]            # .../PM4
sys.path.insert(0, str(BASE_DIR))
from categorias import traduzir  # noqa: E402

PROJ_DIR = BASE_DIR.parent                                # .../PM3
DADOS = PROJ_DIR / "PM3_Tratamento_Dados" / "dados_tratados" / "dataset_final_tratado.csv"
SAIDA = BASE_DIR / "graficos"
SAIDA.mkdir(exist_ok=True)

sns.set_theme(style="whitegrid", palette="deep")
plt.rcParams["figure.dpi"] = 110
plt.rcParams["savefig.bbox"] = "tight"
plt.rcParams["axes.titlesize"] = 13
plt.rcParams["axes.titleweight"] = "bold"

MESES = {
    1: "Jan", 2: "Fev", 3: "Mar", 4: "Abr", 5: "Mai", 6: "Jun",
    7: "Jul", 8: "Ago", 9: "Set", 10: "Out", 11: "Nov", 12: "Dez",
}
ROTULO_PAGAMENTO = {
    "credit_card": "Cartão de crédito", "boleto": "Boleto",
    "voucher": "Voucher", "debit_card": "Cartão de débito",
}


def reais(x, _=None):
    """Formata valores grandes em R$ (milhões/mil)."""
    if abs(x) >= 1_000_000:
        return f"R$ {x/1_000_000:.1f}M"
    if abs(x) >= 1_000:
        return f"R$ {x/1_000:.0f}k"
    return f"R$ {x:.0f}"


def carregar() -> pd.DataFrame:
    print(f"Lendo base tratada: {DADOS}")
    df = pd.read_csv(DADOS)
    df["data_pedido"] = pd.to_datetime(df["order_purchase_timestamp"], errors="coerce")
    df["categoria_pt"] = traduzir(df["product_category_grouped"])
    df["pagamento_pt"] = df["payment_type"].map(ROTULO_PAGAMENTO).fillna(df["payment_type"])
    return df


def salvar(fig, nome: str):
    caminho = SAIDA / nome
    fig.savefig(caminho)
    plt.close(fig)
    print(f"  -> salvo {caminho.name}")


# ---------------------------------------------------------------------------
# Gráfico 1 — Faturamento por categoria (barras horizontais, Top 10)
# ---------------------------------------------------------------------------
def g1_faturamento_categoria(df: pd.DataFrame):
    top = (
        df.groupby("categoria_pt")["price"]
        .sum().sort_values(ascending=False).head(10).iloc[::-1]
    )
    fig, ax = plt.subplots(figsize=(9, 5.2))
    bars = ax.barh(top.index, top.values, color=sns.color_palette("crest", len(top)))
    ax.set_title("Top 10 categorias por faturamento")
    ax.set_xlabel("Faturamento (soma de price)")
    ax.set_ylabel("")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(reais))
    for b in bars:
        ax.text(b.get_width(), b.get_y() + b.get_height() / 2,
                f"  {reais(b.get_width())}", va="center", fontsize=8)
    salvar(fig, "g1_faturamento_categoria.png")


# ---------------------------------------------------------------------------
# Gráfico 2 — Pareto de categorias (barras + linha de % acumulado)
# ---------------------------------------------------------------------------
def g2_pareto_categorias(df: pd.DataFrame):
    fat = df.groupby("categoria_pt")["price"].sum().sort_values(ascending=False).head(15)
    acum = fat.cumsum() / df["price"].sum() * 100

    fig, ax1 = plt.subplots(figsize=(11, 5.5))
    bars = ax1.bar(range(len(fat)), fat.values,
                   color=sns.color_palette("crest", len(fat)))
    ax1.set_ylabel("Faturamento", color="#1f6f54")
    ax1.yaxis.set_major_formatter(mticker.FuncFormatter(reais))
    ax1.set_xticks(range(len(fat)))
    ax1.set_xticklabels(fat.index, rotation=45, ha="right", fontsize=8)

    ax2 = ax1.twinx()
    ax2.plot(range(len(fat)), acum.values, color="#c0392b",
             marker="o", linewidth=2, label="% acumulado")
    ax2.axhline(80, color="gray", linestyle="--", linewidth=1)
    ax2.set_ylabel("% acumulado", color="#c0392b")
    ax2.set_ylim(0, 105)
    ax2.yaxis.set_major_formatter(mticker.PercentFormatter())
    for i, v in enumerate(acum.values):
        ax2.text(i, v + 2, f"{v:.0f}%", ha="center", fontsize=7, color="#c0392b")

    ax1.set_title("Pareto — concentração do faturamento por categoria")
    salvar(fig, "g2_pareto_categorias.png")


# ---------------------------------------------------------------------------
# Gráfico 3 — Evolução do faturamento mensal (linha)
# ---------------------------------------------------------------------------
def g3_evolucao_mensal(df: pd.DataFrame):
    serie = (
        df.dropna(subset=["data_pedido"])
        .assign(mes=lambda d: d["data_pedido"].dt.to_period("M").dt.to_timestamp())
        .groupby("mes")["price"].sum().sort_index()
    )
    serie = serie["2017-01-01":"2018-08-01"]
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(serie.index, serie.values, marker="o", color="#1f6f54", linewidth=2)
    ax.fill_between(serie.index, serie.values, alpha=0.12, color="#1f6f54")
    ax.set_title("Evolução do faturamento mensal (Jan/2017 a Ago/2018)")
    ax.set_xlabel("Mês")
    ax.set_ylabel("Faturamento")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(reais))
    salvar(fig, "g3_evolucao_mensal.png")


# ---------------------------------------------------------------------------
# Gráfico 4 — Mapa de calor: faturamento por ano x mês (sazonalidade)
# ---------------------------------------------------------------------------
def g4_heatmap_sazonalidade(df: pd.DataFrame):
    d = df.dropna(subset=["data_pedido"]).copy()
    d = d[d["ano_pedido"].isin([2017, 2018])]
    piv = d.pivot_table(index="ano_pedido", columns="mes_pedido",
                        values="price", aggfunc="sum")
    piv = piv.reindex(columns=range(1, 13))
    if 2018 in piv.index:               # coleta de 2018 é parcial após agosto -> mascara set/out/...
        piv.loc[2018, range(9, 13)] = np.nan
    piv.columns = [MESES[m] for m in piv.columns]
    fig, ax = plt.subplots(figsize=(11, 3.4))
    sns.heatmap(piv / 1000, annot=True, fmt=".0f", cmap="YlGnBu",
                linewidths=.5, cbar_kws={"label": "Faturamento (R$ mil)"}, ax=ax)
    ax.set_title("Mapa de calor — faturamento por ano × mês (R$ mil)")
    ax.set_xlabel("Mês")
    ax.set_ylabel("Ano")
    salvar(fig, "g4_heatmap_sazonalidade.png")


# ---------------------------------------------------------------------------
# Gráfico 5 — Pedidos por estado (barras, Top 10)
# ---------------------------------------------------------------------------
def g5_pedidos_estado(df: pd.DataFrame):
    top = df["customer_state"].value_counts().head(10)
    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.bar(top.index, top.values, color=sns.color_palette("flare", len(top)))
    ax.set_title("Top 10 estados por volume de pedidos")
    ax.set_xlabel("UF do cliente")
    ax.set_ylabel("Nº de itens/pedidos")
    for b in bars:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height(),
                f"{int(b.get_height()):,}".replace(",", "."),
                ha="center", va="bottom", fontsize=8)
    salvar(fig, "g5_pedidos_estado.png")


# ---------------------------------------------------------------------------
# Gráfico 6 — Histograma do valor do item (distribuição de price)
# ---------------------------------------------------------------------------
def g6_histograma_preco(df: pd.DataFrame):
    precos = df["price"].dropna()
    precos = precos[precos <= 500]      # foca na massa de dados (corta cauda longa)
    fig, ax = plt.subplots(figsize=(9.5, 5))
    ax.hist(precos, bins=40, color="#2a8a7a", edgecolor="white")
    media = df["price"].mean()
    mediana = df["price"].median()
    ax.axvline(media, color="#c0392b", linestyle="--", linewidth=1.5,
               label=f"Média = R$ {media:.0f}")
    ax.axvline(mediana, color="#34495e", linestyle=":", linewidth=1.5,
               label=f"Mediana = R$ {mediana:.0f}")
    ax.set_title("Distribuição do valor do item (price ≤ R$ 500)")
    ax.set_xlabel("Valor do item (R$)")
    ax.set_ylabel("Frequência")
    ax.legend()
    salvar(fig, "g6_histograma_preco.png")


# ---------------------------------------------------------------------------
# Gráfico 7 — Distribuição das avaliações (review_score)
# ---------------------------------------------------------------------------
def g7_avaliacoes(df: pd.DataFrame):
    dist = df["review_score"].value_counts().sort_index()
    pct = dist / dist.sum() * 100
    cores = ["#c0392b", "#e67e22", "#f1c40f", "#7dcea0", "#1f6f54"]
    fig, ax = plt.subplots(figsize=(8.5, 5))
    bars = ax.bar(dist.index.astype(int).astype(str), dist.values, color=cores)
    ax.set_title("Distribuição das notas de avaliação (review_score)")
    ax.set_xlabel("Nota (1 a 5)")
    ax.set_ylabel("Nº de avaliações")
    for b, p in zip(bars, pct):
        ax.text(b.get_x() + b.get_width() / 2, b.get_height(),
                f"{p:.1f}%", ha="center", va="bottom", fontsize=9)
    salvar(fig, "g7_avaliacoes.png")


# ---------------------------------------------------------------------------
# Gráfico 8 — Tempo de entrega x nota (boxplot)
# ---------------------------------------------------------------------------
def g8_entrega_vs_nota(df: pd.DataFrame):
    d = df.dropna(subset=["tempo_entrega_dias", "review_score"]).copy()
    d = d[(d["tempo_entrega_dias"] >= 0) & (d["tempo_entrega_dias"] <= 60)]
    d["nota"] = d["review_score"].astype(int).astype(str)
    ordem = ["1", "2", "3", "4", "5"]
    fig, ax = plt.subplots(figsize=(9, 5))
    sns.boxplot(data=d, x="nota", y="tempo_entrega_dias", hue="nota", order=ordem,
                legend=False, palette="crest", showfliers=False, ax=ax)
    ax.set_title("Tempo de entrega por nota de avaliação")
    ax.set_xlabel("Nota da avaliação")
    ax.set_ylabel("Tempo de entrega (dias)")
    salvar(fig, "g8_entrega_vs_nota.png")


# ---------------------------------------------------------------------------
# Gráfico 9 — Dispersão: preço x frete (com tendência)
# ---------------------------------------------------------------------------
def g9_dispersao_preco_frete(df: pd.DataFrame):
    d = df.dropna(subset=["price", "freight_value"]).copy()
    d = d[(d["price"] <= 600) & (d["freight_value"] <= 120)]
    amostra = d.sample(min(6000, len(d)), random_state=42)
    cor = amostra["interestadual"].map({True: "#c0392b", False: "#1f6f54"})
    fig, ax = plt.subplots(figsize=(9.5, 5.5))
    ax.scatter(amostra["price"], amostra["freight_value"], s=10, alpha=0.35,
               c=cor, edgecolors="none")
    # linha de tendência
    coef = np.polyfit(d["price"], d["freight_value"], 1)
    xs = np.linspace(0, 600, 50)
    ax.plot(xs, np.polyval(coef, xs), color="#34495e", linewidth=2,
            label=f"Tendência (frete ≈ {coef[0]:.3f}·preço + {coef[1]:.1f})")
    from matplotlib.lines import Line2D
    legenda = [
        Line2D([0], [0], marker="o", color="w", markerfacecolor="#c0392b",
               markersize=8, label="Interestadual"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor="#1f6f54",
               markersize=8, label="Mesmo estado"),
    ]
    h, _ = ax.get_legend_handles_labels()
    ax.legend(handles=h + legenda)
    ax.set_title("Dispersão — valor do item × frete")
    ax.set_xlabel("Valor do item (R$)")
    ax.set_ylabel("Frete (R$)")
    salvar(fig, "g9_dispersao_preco_frete.png")


# ---------------------------------------------------------------------------
# Gráfico 10 — Mapa de calor de correlação entre variáveis numéricas
# ---------------------------------------------------------------------------
def g10_heatmap_correlacao(df: pd.DataFrame):
    cols = {
        "price": "Valor item",
        "freight_value": "Frete",
        "valor_total_pedido": "Valor total",
        "freight_ratio": "Frete/Preço",
        "payment_installments": "Parcelas",
        "product_weight_g": "Peso (g)",
        "tempo_entrega_dias": "Tempo entrega",
        "atraso_entrega_dias": "Atraso entrega",
        "review_score": "Avaliação",
    }
    corr = df[list(cols)].rename(columns=cols).corr(numeric_only=True)
    fig, ax = plt.subplots(figsize=(8.5, 7))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="RdBu_r", center=0,
                vmin=-1, vmax=1, linewidths=.5, square=True,
                cbar_kws={"label": "Correlação de Pearson"}, ax=ax)
    ax.set_title("Mapa de calor — correlação entre variáveis numéricas")
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right")
    salvar(fig, "g10_heatmap_correlacao.png")


# ---------------------------------------------------------------------------
# Gráfico 11 — Barras empilhadas 100%: meio de pagamento por ano
# (substitui o gráfico de pizza, proibido)
# ---------------------------------------------------------------------------
def g11_pagamento_por_ano(df: pd.DataFrame):
    d = df[df["ano_pedido"].isin([2016, 2017, 2018])]
    piv = (
        d.pivot_table(index="ano_pedido", columns="pagamento_pt",
                      values="order_id", aggfunc="count", fill_value=0)
    )
    prop = piv.div(piv.sum(axis=1), axis=0) * 100
    ordem = [c for c in ["Cartão de crédito", "Boleto", "Cartão de débito", "Voucher"]
             if c in prop.columns]
    prop = prop[ordem]
    cores = sns.color_palette("crest", len(ordem))
    fig, ax = plt.subplots(figsize=(9, 5.2))
    base = np.zeros(len(prop))
    for cor, col in zip(cores, prop.columns):
        ax.bar(prop.index.astype(str), prop[col], bottom=base, label=col, color=cor)
        for i, (b, v) in enumerate(zip(base, prop[col])):
            if v >= 4:
                ax.text(i, b + v / 2, f"{v:.0f}%", ha="center", va="center",
                        color="white", fontsize=8, fontweight="bold")
        base += prop[col].values
    ax.set_title("Composição dos meios de pagamento por ano (%)")
    ax.set_xlabel("Ano do pedido")
    ax.set_ylabel("Participação (%)")
    ax.set_ylim(0, 100)
    ax.legend(title="Meio de pagamento", bbox_to_anchor=(1.01, 1), loc="upper left")
    salvar(fig, "g11_pagamento_por_ano.png")


def main():
    df = carregar()
    print("Gerando gráficos...")
    g1_faturamento_categoria(df)
    g2_pareto_categorias(df)
    g3_evolucao_mensal(df)
    g4_heatmap_sazonalidade(df)
    g5_pedidos_estado(df)
    g6_histograma_preco(df)
    g7_avaliacoes(df)
    g8_entrega_vs_nota(df)
    g9_dispersao_preco_frete(df)
    g10_heatmap_correlacao(df)
    g11_pagamento_por_ano(df)
    print(f"\nConcluído. {len(list(SAIDA.glob('*.png')))} gráficos em {SAIDA}")


if __name__ == "__main__":
    main()
