# PM3 — Projeto Mensal 3: Tratamento de Dados

## Descrição

Projeto da disciplina de Tratamento de Dados que aplica o ciclo completo de
preparação de uma base de dados real: ingestão dos dados brutos, limpeza,
padronização, validação de qualidade, geração de dados tratados e
documentação dos artefatos produzidos. Toda a execução é reproduzível a
partir do notebook principal e segue uma estrutura compatível com práticas
de DataOps (separação clara entre dados brutos, dados tratados, código e
documentação).

## Autores

- Pedro Lucas de Oliveira Soares
- Fabiano da Silva Santos
- Pedro Henrique Alves
- Felipe Jacinto Camilo

## Base de dados utilizada

**Brazilian E-Commerce Public Dataset by Olist** — disponibilizado no
Kaggle pela Olist Store, contém aproximadamente 100 mil pedidos realizados
entre 2016 e 2018 em diversos marketplaces brasileiros, incluindo
informações de clientes, vendedores, produtos, pagamentos, avaliações e
geolocalização.

- Link: https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce
- Licença: CC BY-NC-SA 4.0
- Arquivos (9 CSVs):
  - `olist_orders_dataset.csv`
  - `olist_order_items_dataset.csv`
  - `olist_products_dataset.csv`
  - `olist_order_payments_dataset.csv`
  - `olist_customers_dataset.csv`
  - `olist_sellers_dataset.csv`
  - `olist_geolocation_dataset.csv`
  - `olist_order_reviews_dataset.csv`
  - `product_category_name_translation.csv`

## Estrutura de pastas

```
PM3_Tratamento_Dados/
├── dados_brutos/        # CSVs originais baixados do Kaggle (não modificar)
├── dados_tratados/      # Saídas após limpeza, padronização e validação
├── notebooks/           # Notebooks Jupyter com o pipeline reproduzível
├── documentacao/        # Relatório, catálogo de dados e demais artefatos
├── requirements.txt     # Dependências Python do projeto
└── README.md            # Este arquivo
```

## Instruções de reprodução

1. **Clonar/baixar este projeto** e abrir a pasta `PM3_Tratamento_Dados/`.

2. **Baixar a base de dados** manualmente em
   https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce e extrair
   os 9 arquivos CSV diretamente em `dados_brutos/` (sem renomear).

3. **Criar e ativar um ambiente virtual** (recomendado Python 3.10+):

   ```bash
   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   # Linux/macOS
   source .venv/bin/activate
   ```

4. **Instalar as dependências**:

   ```bash
   pip install -r requirements.txt
   ```

5. **Executar o notebook principal**:

   ```bash
   jupyter notebook notebooks/
   ```

   Rodar as células em ordem. Os arquivos tratados serão gravados em
   `dados_tratados/` e os artefatos de documentação em `documentacao/`.

## Observações

- Os arquivos em `dados_brutos/` não devem ser editados manualmente; toda
  transformação é feita pelo notebook e materializada em `dados_tratados/`.
- O catálogo de dados e o relatório final descrevem cada coluna, regra de
  qualidade aplicada e decisão de tratamento tomada durante o projeto.
