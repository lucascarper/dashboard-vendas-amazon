import math
from decimal import Decimal
from pathlib import Path

import numpy as np
import pandas as pd
from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import transaction

from motor.models import Sale

DEFAULT_PATH = settings.BASE_DIR / "data" / "raw" / "Amazon Sale Report.csv"

# Mapeia coluna do CSV -> campo do model. Colunas fora deste dict
# (index, promotion-ids, Unnamed: 22) são descartadas por serem
# ruído/sem valor analítico para o dashboard.
COLUMN_MAP = {
    "Order ID": "order_id",
    "Date": "date",
    "Status": "status",
    "Fulfilment": "fulfilment",
    "Sales Channel ": "sales_channel",
    "ship-service-level": "ship_service_level",
    "Style": "style",
    "SKU": "sku",
    "Category": "category",
    "Size": "size",
    "ASIN": "asin",
    "Courier Status": "courier_status",
    "Qty": "qty",
    "currency": "currency",
    "Amount": "amount",
    "ship-city": "ship_city",
    "ship-state": "ship_state",
    "ship-postal-code": "ship_postal_code",
    "ship-country": "ship_country",
    "B2B": "b2b",
    "fulfilled-by": "fulfilled_by",
}

TEXT_FIELDS = [
    "order_id", "status", "fulfilment", "sales_channel", "ship_service_level",
    "style", "sku", "category", "size", "asin", "courier_status", "currency",
    "ship_city", "ship_state", "ship_country", "fulfilled_by",
]


def clean_text(value):
    """NaN -> None; string -> strip. Usado nos campos textuais (obrigatórios e opcionais)."""
    if pd.isna(value):
        return None
    value = str(value).strip()
    return value or None


def to_native(value):
    """Converte escalares numpy para tipos Python nativos e normaliza NaN residual para None.

    O dtype "str" do pandas 3.x reintroduz float('nan') como marcador de nulo ao
    reatribuir uma Series (mesmo quando a função aplicada já retornou None), então
    esse é o ponto único onde garantimos que nenhum "nan" flutuante vaze pro banco.
    """
    if isinstance(value, np.generic):
        value = value.item()
    if isinstance(value, float) and math.isnan(value):
        return None
    return value


class Command(BaseCommand):
    help = "Lê, limpa e carrega o Amazon Sale Report.csv na tabela Sale."

    def add_arguments(self, parser):
        parser.add_argument("--path", default=str(DEFAULT_PATH))
        parser.add_argument("--batch-size", type=int, default=2000)

    def handle(self, *args, **options):
        path = Path(options["path"])
        batch_size = options["batch_size"]

        self.stdout.write(f"Lendo {path}...")
        df = pd.read_csv(path, encoding="latin-1", low_memory=False)
        raw_count = len(df)

        df = df[list(COLUMN_MAP.keys())].rename(columns=COLUMN_MAP)

        before_dedup = len(df)
        df = df.drop_duplicates()
        dedup_removed = before_dedup - len(df)

        for field in TEXT_FIELDS:
            df[field] = df[field].apply(clean_text)

        df["date"] = pd.to_datetime(df["date"], format="%m-%d-%y").dt.date

        df["ship_postal_code"] = df["ship_postal_code"].apply(
            lambda v: None if pd.isna(v) else str(int(float(v)))
        )

        amount_nulls = df["amount"].isna().sum()
        df["amount"] = df["amount"].apply(
            lambda v: None if pd.isna(v) else Decimal(str(round(float(v), 2)))
        )

        df["qty"] = df["qty"].fillna(0).astype(int)
        df["b2b"] = df["b2b"].astype(bool)

        records = df.to_dict("records")
        objs = [Sale(**{k: to_native(v) for k, v in record.items()}) for record in records]

        self.stdout.write("Recarregando tabela Sale...")
        with transaction.atomic():
            Sale.objects.all().delete()
            Sale.objects.bulk_create(objs, batch_size=batch_size)

        self.stdout.write(self.style.SUCCESS(
            f"Linhas lidas: {raw_count} | duplicadas removidas: {dedup_removed} | "
            f"sem valor (Amount nulo, ex: pedidos cancelados): {amount_nulls} | "
            f"registros carregados: {len(objs)}"
        ))
