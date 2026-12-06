"""Gera um data/sales.csv de exemplo (com sujeira proposital) para testar o projeto."""
import random
from pathlib import Path

import pandas as pd

random.seed(42)
cats = {"Eletronicos": (150, 3000), "Moda": (40, 400), "Casa": (60, 900), "Esportes": (50, 700)}
cidades = ["São Paulo", "Rio de Janeiro", "Belo Horizonte", "Curitiba", "Recife"]
status = ["concluido"] * 7 + ["Concluído", "COMPLETED", "cancelado", "Cancelled", "pendente"]

rows = []
for i in range(1, 801):
    cat = random.choice(list(cats))
    lo, hi = cats[cat]
    rows.append({
        "order_id": i,
        "order_date": pd.Timestamp("2025-01-01") + pd.Timedelta(days=random.randint(0, 364)),
        "customer_id": random.randint(1, 250),
        "city": random.choice(cidades),
        "category": f" {cat.lower()} ",
        "product": f"{cat}-{random.randint(1, 20)}",
        "quantity": random.randint(1, 5),
        "unit_price": round(random.uniform(lo, hi), 2),
        "status": random.choice(status),
    })
df = pd.DataFrame(rows)
df = pd.concat([df, df.sample(20, random_state=1)])  # duplicados
out = Path(__file__).resolve().parent.parent / "data" / "sales.csv"
df.to_csv(out, index=False)
print(f"{len(df)} linhas salvas em {out}")
