import sqlite3
import pandas as pd
from mlxtend.frequent_patterns import apriori, association_rules
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report

# conectar ao banco SQLite
conn = sqlite3.connect("data/processed/foodtech.db")
fato_pedidos = pd.read_sql("SELECT * FROM fato_pedidos", conn)
fato_itens = pd.read_sql("SELECT * FROM fato_itens_pedido", conn)
dim_produtos = pd.read_sql("SELECT * FROM dim_produtos", conn)
conn.close()

# 1. MARKET BASKET ANALYSIS (APRIORI - COMBOS)

itens_nomes = fato_itens.merge(dim_produtos[["id_produto", "nome_produto"]], on="id_produto")

cesta = (
    itens_nomes
    .groupby(["id_pedido", "nome_produto"])["quantidade"]
    .sum()
    .unstack()
    .fillna(0)
)
# converter para booleano (0 ou 1)
cesta_bin = (cesta > 0).astype(bool)

# encontrar conjuntos frequentes e regras de associacao
frequent_itemsets = apriori(cesta_bin, min_support=0.05, use_colnames=True)
regras = association_rules(frequent_itemsets, metric="lift", min_threshold=1.1)

# formatar para o Power BI
regras_pbi = pd.DataFrame({
    "item_base": regras["antecedents"].apply(lambda x: ", ".join(sorted(list(x)))),
    "item_sugerido": regras["consequents"].apply(lambda x: ", ".join(sorted(list(x)))),
    "suporte": regras["support"].round(4),
    "confianca": regras["confidence"].round(4),
    "lift": regras["lift"].round(2),
}).sort_values(by="lift", ascending=False)

regras_pbi.to_csv("data/processed/regras_combos.csv", index=False)
print(f"Regras de combo salvas: {len(regras_pbi)} combinacoes encontradas.")


# 2. PREDICAO DE RISCO DE ATRASO (SLA)

df_ml = fato_pedidos.copy()
df_ml["data_hora_pedido"] = pd.to_datetime(df_ml["data_hora_pedido"])
df_ml["hora"] = df_ml["data_hora_pedido"].dt.hour
df_ml["dia_semana"] = df_ml["data_hora_pedido"].dt.dayofweek
df_ml["is_fim_semana"] = df_ml["dia_semana"].isin([4, 5, 6]).astype(int)

# variaveis disponiveis no momento do pedido
features = ["id_loja", "distancia_km", "hora", "dia_semana", "is_fim_semana", "usou_cupom", "clima"]
X = pd.get_dummies(df_ml[features], columns=["clima", "id_loja"], drop_first=False)
y = df_ml["sla_estourado"]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)

modelo = RandomForestClassifier(n_estimators=100, max_depth=8, random_state=42)
modelo.fit(X_train, y_train)

y_pred = modelo.predict(X_test)
print("\nRelatorio de Classificacao (SLA Estourado):")
print(classification_report(y_test, y_pred))

# exportar importancia das variaveis para o Power BI
importancia = pd.DataFrame({
    "variavel": X.columns,
    "importancia_pct": (modelo.feature_importances_ * 100).round(2)
}).sort_values(by="importancia_pct", ascending=False)

importancia.to_csv("data/processed/risco_atraso_features.csv", index=False)
print("Importancia das variaveis salva em data/processed/risco_atraso_features.csv")