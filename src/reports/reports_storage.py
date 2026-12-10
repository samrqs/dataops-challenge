import json
from pathlib import Path
import csv

import csv
from pathlib import Path


def save_media_performance(data: list) -> str:
    output_dir = Path("data/processed")
    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = output_dir / "media_performance.csv"

    fieldnames = [
        "date",
        "platform",
        "campaign_name",
        "clicks",
        "impressions",
        "cost"
    ]

    with output_file.open(
        "w",
        encoding="utf-8",
        newline=""
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(data)

    return str(output_file.resolve())

def save_transactions_products(data: list) -> str:
    output_dir = Path("data/processed")
    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = output_dir / "transactions_products.csv"

    fieldnames = [
        "transaction_id",
        "date",
        "user_city",
        "user_state",
        "SKU",
        "description",
        "color",
        "product_price",
        "quantity"
    ]

    with output_file.open(
        "w",
        encoding="utf-8",
        newline=""
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(data)

    return str(output_file.resolve())