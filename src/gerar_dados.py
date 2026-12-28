import os
import sqlite3
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

np.random.seed(42)

# diretorios
os.makedirs("data/raw", exist_ok=True)
os.makedirs("data/processed", exist_ok=True)

# 1. DIM_LOJAS
dim_lojas = pd.DataFrame([
    {"id_loja": 1, "nome_unidade": "Unidade Centro", "capacidade_cozinha_hora": 45},
    {"id_loja": 2, "nome_unidade": "Unidade Ponta Verde", "capacidade_cozinha_hora": 60},
    {"id_loja": 3, "nome_unidade": "Unidade Benedito Bentes", "capacidade_cozinha_hora": 35},
    {"id_loja": 4, "nome_unidade": "Unidade Jatiúca", "capacidade_cozinha_hora": 55},])

#  DIM_PRODUTOS
dim_produtos = pd.DataFrame([
    {"id_produto": 1, "nome_produto": "Burger Duplo Cheddar", "categoria": "Principal", "preco_unitario": 34.90, "custo_unitario": 14.50},
    {"id_produto": 2, "nome_produto": "Burger Clássico Salad", "categoria": "Principal", "preco_unitario": 26.90, "custo_unitario": 10.80},
    {"id_produto": 3, "nome_produto": "Chicken Crispy Burger", "categoria": "Principal", "preco_unitario": 29.90, "custo_unitario": 11.20},
    {"id_produto": 4, "nome_produto": "Batata Rústica G", "categoria": "Acompanhamento", "preco_unitario": 15.90, "custo_unitario": 4.50},
    {"id_produto": 5, "nome_produto": "Onion Rings", "categoria": "Acompanhamento", "preco_unitario": 16.90, "custo_unitario": 5.20},
    {"id_produto": 6, "nome_produto": "Refrigerante 350ml", "categoria": "Bebida", "preco_unitario": 8.00, "custo_unitario": 2.40},
    {"id_produto": 7, "nome_produto": "Suco Natural 400ml", "categoria": "Bebida", "preco_unitario": 11.00, "custo_unitario": 3.80},
    {"id_produto": 8, "nome_produto": "Milkshake Chocolate", "categoria": "Sobremesa", "preco_unitario": 19.90, "custo_unitario": 6.50},])

#  DIM_CLIENTES (2.500 clientes)
n_clientes = 2500
bairros = ["Centro", "Ponta Verde", "Jatiúca", "Farol", "Benedito Bentes", "Antares", "Gruta"]
dim_clientes = pd.DataFrame({
    "id_cliente": range(1, n_clientes + 1),
    "bairro": np.random.choice(bairros, size=n_clientes),
    "data_cadastro": [
        (datetime(2025, 1, 1) + timedelta(days=int(x))).strftime("%Y-%m-%d")
        for x in np.random.randint(0, 365, size=n_clientes)
    ],
    "segmento": np.random.choice(
        ["Novo", "Recorrente", "VIP", "Em Risco"],
        size=n_clientes,
        p=[0.25, 0.45, 0.15, 0.15]
    )})

# FATO_PEDIDOS e FATO_ITENS_PEDIDO (12.000 pedidos nos ultimos 6 meses)
n_pedidos = 12000
data_inicio = datetime(2026, 6, 1)
pedidos = []
itens = []

for id_pedido in range(1, n_pedidos + 1):
    # simular data/hora com peso maior sexta/sabado e horario de jantar (19h-22h)
    dia_offset = int(np.random.randint(0, 180))
    data_base = data_inicio + timedelta(days=dia_offset)
    hora = int(np.random.choice(
        [11, 12, 13, 14, 18, 19, 20, 21, 22, 23],
        p=[0.04, 0.08, 0.06, 0.03, 0.08, 0.18, 0.22, 0.16, 0.10, 0.05]))
    minuto = int(np.random.randint(0, 60))
    dt_pedido = data_base.replace(hour=hora, minute=minuto, second=0)

    id_cliente = int(np.random.randint(1, n_clientes + 1))
    id_loja = int(np.random.choice([1, 2, 3, 4], p=[0.25, 0.30, 0.20, 0.25]))
    clima = str(np.random.choice(["Sol", "Nublado", "Chuva"], p=[0.55, 0.25, 0.20]))
    distancia_km = round(float(np.random.uniform(0.8, 8.5)), 2)

    # regras de cesta (criando padroes fortes para o apriori)
    principal = int(np.random.choice([1, 2, 3], p=[0.45, 0.30, 0.25]))
    produtos_escolhidos = [principal]

    if principal == 1:  # duplo cheddar puxa batata rústica e refri
        if np.random.rand() < 0.72:
            produtos_escolhidos.append(4)
        if np.random.rand() < 0.65:
            produtos_escolhidos.append(6)
        if np.random.rand() < 0.25:
            produtos_escolhidos.append(8)
    elif principal == 2:  # classico puxa suco ou onion rings
        if np.random.rand() < 0.55:
            produtos_escolhidos.append(5)
        if np.random.rand() < 0.50:
            produtos_escolhidos.append(7)
    else:  # chicken crispy puxa refri e milkshake
        if np.random.rand() < 0.60:
            produtos_escolhidos.append(6)
        if np.random.rand() < 0.35:
            produtos_escolhidos.append(4)
        if np.random.rand() < 0.30:
            produtos_escolhidos.append(8)

    valor_bruto = 0.0
    custo_total = 0.0
    for id_prod in produtos_escolhidos:
        qtd = 1 if np.random.rand() < 0.85 else 2
        row_p = dim_produtos.loc[dim_produtos["id_produto"] == id_prod].iloc[0]
        preco = float(row_p["preco_unitario"])
        custo = float(row_p["custo_unitario"])
        valor_bruto += preco * qtd
        custo_total += custo * qtd
        itens.append({
            "id_pedido": id_pedido,
            "id_produto": id_prod,
            "quantidade": qtd,
            "preco_praticado": preco})

    # cupom e desconto
    usou_cupom = int(np.random.rand() < 0.38)
    valor_desconto = round(valor_bruto * float(np.random.choice([0.10, 0.15, 0.20])), 2) if usou_cupom else 0.0
    valor_liquido = round(valor_bruto - valor_desconto, 2)
    margem_pedido = round(valor_liquido - custo_total, 2)

    # tempos operacionais (gargalo de pico e chuva)
    pico = 1 if hora in [19, 20, 21] else 0
    fim_semana = 1 if dt_pedido.weekday() in [4, 5, 6] else 0
    fator_loja = {1: 1.05, 2: 0.90, 3: 1.20, 4: 0.95}[id_loja]

    tempo_aceite = max(1, int(np.random.normal(3 + pico * 1.5, 1.2)))
    tempo_preparo = max(8, int(np.random.normal((14 + pico * 7 + fim_semana * 4 + len(produtos_escolhidos) * 1.5) * fator_loja, 4)))
    tempo_entrega = max(6, int(np.random.normal(10 + distancia_km * 2.1 + (8 if clima == "Chuva" else 0) + pico * 3, 4)))
    tempo_total = tempo_aceite + tempo_preparo + tempo_entrega
    sla_estourado = 1 if tempo_total > 45 else 0

    # avaliacao fortemente ligada ao SLA
    if sla_estourado == 1:
        nota = int(np.random.choice([1, 2, 3, 4, 5], p=[0.28, 0.27, 0.25, 0.15, 0.05]))
    else:
        nota = int(np.random.choice([1, 2, 3, 4, 5], p=[0.02, 0.03, 0.10, 0.30, 0.55]))

    pedidos.append({
        "id_pedido": id_pedido,
        "id_cliente": id_cliente,
        "id_loja": id_loja,
        "data_hora_pedido": dt_pedido.strftime("%Y-%m-%d %H:%M:%S"),
        "tempo_aceite_min": tempo_aceite,
        "tempo_preparo_min": tempo_preparo,
        "tempo_entrega_min": tempo_entrega,
        "tempo_total_min": tempo_total,
        "distancia_km": distancia_km,
        "clima": clima,
        "usou_cupom": usou_cupom,
        "valor_desconto": valor_desconto,
        "valor_bruto": round(valor_bruto, 2),
        "valor_liquido": valor_liquido,
        "margem_pedido": margem_pedido,
        "sla_estourado": sla_estourado,
        "nota_avaliacao": nota})

fato_pedidos = pd.DataFrame(pedidos)
fato_itens_pedido = pd.DataFrame(itens)

dim_lojas.to_csv("data/processed/dim_lojas.csv", index=False)
dim_produtos.to_csv("data/processed/dim_produtos.csv", index=False)
dim_clientes.to_csv("data/processed/dim_clientes.csv", index=False)
fato_pedidos.to_csv("data/processed/fato_pedidos.csv", index=False)
fato_itens_pedido.to_csv("data/processed/fato_itens_pedido.csv", index=False)


conn = sqlite3.connect("data/processed/foodtech.db")
dim_lojas.to_sql("dim_lojas", conn, if_exists="replace", index=False)
dim_produtos.to_sql("dim_produtos", conn, if_exists="replace", index=False)
dim_clientes.to_sql("dim_clientes", conn, if_exists="replace", index=False)
fato_pedidos.to_sql("fato_pedidos", conn, if_exists="replace", index=False)
fato_itens_pedido.to_sql("fato_itens_pedido", conn, if_exists="replace", index=False)
conn.close()

print(f"Base gerada com sucesso! {len(fato_pedidos)} pedidos e {len(fato_itens_pedido)} itens.")