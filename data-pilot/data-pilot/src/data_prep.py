"""Camada 1 - Dado: leitura, limpeza e gravação do CSV limpo."""
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_PATH = BASE_DIR / "data" / "sales.csv"
CLEAN_PATH = BASE_DIR / "data" / "sales_clean.csv"

# Variações de escrita encontradas no dado bruto -> valor padronizado
STATUS_MAP = {
    "concluido": "concluido", "concluído": "concluido", "completed": "concluido",
    "complete": "concluido", "entregue": "concluido",
    "cancelado": "cancelado", "cancelled": "cancelado", "canceled": "cancelado",
    "pendente": "pendente", "pending": "pendente",
}


def clean_sales(df: pd.DataFrame) -> pd.DataFrame:
    """Converte datas, padroniza status, remove duplicados e cria a receita."""
    df = df.copy()
    df.columns = [c.strip().lower() for c in df.columns]

    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
    df = df.dropna(subset=["order_date"])

    status = df["status"].astype(str).str.strip().str.lower()
    df["status"] = status.map(STATUS_MAP).fillna(status)

    for col in ("category", "city"):
        df[col] = df[col].astype(str).str.strip().str.title()

    df = df.drop_duplicates()
    df["revenue"] = df["quantity"] * df["unit_price"]
    return df.reset_index(drop=True)


def save_clean(df: pd.DataFrame, path: Path = CLEAN_PATH) -> None:
    """Salva com ';' como separador e vírgula como decimal."""
    df.to_csv(path, sep=";", decimal=",", index=False)


def load_clean(path: Path = CLEAN_PATH) -> pd.DataFrame:
    """Lê o arquivo limpo do mesmo jeito que foi salvo."""
    return pd.read_csv(path, sep=";", decimal=",", parse_dates=["order_date"])


def prepare(raw_path: Path = RAW_PATH, clean_path: Path = CLEAN_PATH) -> pd.DataFrame:
    raw = pd.read_csv(raw_path)
    clean = clean_sales(raw)
    save_clean(clean, clean_path)
    return clean


if __name__ == "__main__":
    out = prepare()
    print(f"Arquivo limpo salvo em {CLEAN_PATH} ({len(out)} linhas)")
