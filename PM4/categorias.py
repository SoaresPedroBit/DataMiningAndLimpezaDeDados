"""
PM4 - Tradução das categorias de produto para português.

A coluna `product_category_grouped` (criada no PM3) vem em inglês. Este
módulo centraliza o dicionário PT-BR e a função de mapeamento, usados tanto
pelo script de gráficos quanto pelo dashboard.
"""

CATEGORIAS_PT = {
    "auto": "Automotivo",
    "baby": "Bebês",
    "bed_bath_table": "Cama, mesa e banho",
    "computers_accessories": "Informática e acessórios",
    "consoles_games": "Consoles e games",
    "cool_stuff": "Utilidades / novidades",
    "electronics": "Eletrônicos",
    "fashion_bags_accessories": "Moda, bolsas e acessórios",
    "furniture_decor": "Móveis e decoração",
    "garden_tools": "Ferramentas de jardim",
    "health_beauty": "Saúde e beleza",
    "housewares": "Utilidades domésticas",
    "office_furniture": "Móveis de escritório",
    "outros": "Outros",
    "perfumery": "Perfumaria",
    "pet_shop": "Pet shop",
    "sports_leisure": "Esporte e lazer",
    "stationery": "Papelaria",
    "telephony": "Telefonia",
    "toys": "Brinquedos",
    "unknown_category": "Categoria desconhecida",
    "watches_gifts": "Relógios e presentes",
}


def traduzir(serie):
    """Recebe uma Series do pandas e devolve os rótulos em português."""
    return serie.map(CATEGORIAS_PT).fillna(serie)
