"""Camada 2 - Métricas: uma função por pergunta de negócio.

Todas consideram apenas pedidos concluídos (exceto a taxa de cancelamento,
que precisa olhar todos os pedidos). O filtro de categoria é opcional.
"""
import pandas as pd

CONCLUIDO = "concluido"
CANCELADO = "cancelado"


def _filtrar(df: pd.DataFrame, categoria: str | None = None) -> pd.DataFrame:
    if categoria and categoria.lower() != "todas":
        df = df[df["category"].str.lower() == categoria.strip().lower()]
    return df


def _concluidos(df: pd.DataFrame, categoria: str | None = None) -> pd.DataFrame:
    df = _filtrar(df, categoria)
    return df[df["status"] == CONCLUIDO]


def receita_total(df, categoria=None) -> float:
    return float(_concluidos(df, categoria)["revenue"].sum())


def total_pedidos(df, categoria=None) -> int:
    return int(_concluidos(df, categoria)["order_id"].nunique())


def ticket_medio(df, categoria=None) -> float:
    pedidos = total_pedidos(df, categoria)
    return receita_total(df, categoria) / pedidos if pedidos else 0.0


def clientes_unicos(df, categoria=None) -> int:
    return int(_concluidos(df, categoria)["customer_id"].nunique())


def taxa_cancelamento(df, categoria=None) -> float:
    """Percentual (0-100) de pedidos cancelados sobre todos os pedidos."""
    base = _filtrar(df, categoria)
    total = base["order_id"].nunique()
    if not total:
        return 0.0
    cancelados = base[base["status"] == CANCELADO]["order_id"].nunique()
    return cancelados / total * 100


def receita_media_por_cliente(df, categoria=None) -> float:
    clientes = clientes_unicos(df, categoria)
    return receita_total(df, categoria) / clientes if clientes else 0.0


def receita_por_mes(df, categoria=None) -> pd.DataFrame:
    """Receita mensal (colunas: mes, receita) para o gráfico do painel."""
    base = _concluidos(df, categoria)
    mensal = (
        base.groupby(base["order_date"].dt.to_period("M"))["revenue"]
        .sum()
        .reset_index()
    )
    mensal["mes"] = mensal["order_date"].dt.strftime("%Y-%m")
    return mensal.rename(columns={"revenue": "receita"})[["mes", "receita"]]


def listar_categorias(df) -> list[str]:
    return sorted(df["category"].dropna().unique().tolist())
