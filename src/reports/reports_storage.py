import csv

from src.config import DATA_PROCESSED_DIR


def save_media_performance(data: list) -> str:
    DATA_PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    file_path = DATA_PROCESSED_DIR / "media_performance.csv"

    fieldnames = [
        "date",
        "platform",
        "campaign_name",
        "clicks",
        "impressions",
        "cost"
    ]

    with file_path.open(
        "w",
        encoding="utf-8",
        newline=""
    ) as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)

    return str(file_path.resolve())


def save_transactions_products(data: list) -> str:
    DATA_PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    output_file = DATA_PROCESSED_DIR / "transactions_products.csv"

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
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)

    return str(output_file.resolve())