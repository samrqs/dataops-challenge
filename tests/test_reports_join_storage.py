import csv

from src.reports import reports_storage


def test_save_transactions_products(tmp_path, monkeypatch):
    monkeypatch.setattr(
        reports_storage,
        "DATA_PROCESSED_DIR",
        tmp_path / "data" / "processed"
    )

    data = [
        {
            "transaction_id": "123",
            "date": "01/09/2024",
            "user_city": "New Josephstad",
            "user_state": "New Jersey",
            "SKU": "abc123",
            "description": "Product A",
            "color": "gray",
            "product_price": 93.64,
            "quantity": 1
        }
    ]

    result = reports_storage.save_transactions_products(data)

    output_file = (
        tmp_path /
        "data" /
        "processed" /
        "transactions_products.csv"
    )

    assert output_file.exists()
    assert result == str(output_file.resolve())

    with output_file.open(
        encoding="utf-8",
        newline=""
    ) as file:
        saved_data = list(csv.DictReader(file))

    assert len(saved_data) == 1
    assert saved_data[0]["transaction_id"] == "123"
    assert saved_data[0]["SKU"] == "abc123"