# Otimizacao de Delivery, Combos e Eficiencia Operacional

Projeto ponta a ponta de analise de dados e Business Intelligence focado em operacoes de delivery e restaurantes de servico rapido (QSR). O objetivo e responder a tres perguntas de negocio essenciais para o setor: onde estao os gargalos de tempo (cozinha vs. logistica), qual e o impacto real dos cupons na margem e quais combinacoes de produtos podem aumentar o ticket medio.

## Arquitetura do Projeto

1. **Engenharia de Dados Sinteticos (`src/gerar_dados.py`)**: Script em Python para geracao de uma base realista com 12.000 pedidos, 2.500 clientes e 4 unidades, modelada em Esquema Estrela e exportada em CSV e SQLite (`data/processed/foodtech.db`).
2. **Camada Analitica SQL (`sql/queries_negocio.sql`)**: Consultas em SQLite utilizando CTEs e Window Functions para mensurar o funil operacional, a rentabilidade de cupons, o efeito climatico no SLA e a taxa de recompra em 30 dias.
3. **Inteligencia e Machine Learning (`notebooks/`)**: Analise de cesta de compras com algoritmo Apriori (Market Basket Analysis) para recomendacao de combos e modelo de classificacao para estimar risco de atraso. *(Em desenvolvimento)*
4. **Visualizacao Executiva (`powerbi/`)**: Dashboard em Power BI com layout dark mode estruturado no Figma, dividido em visao executiva/margem, funil operacional (SLA) e inteligencia de combos. *(Em desenvolvimento)*

## Estrutura de Pastas

```text
otimizacao-delivery-combos-bi/
├── data/
│   ├── raw/
│   └── processed/
├── notebooks/
├── powerbi/
├── sql/
│   └── queries_negocio.sql
├── src/
│   └── gerar_dados.py
├── .gitignore
├── README.md
└── requirements.txt
```