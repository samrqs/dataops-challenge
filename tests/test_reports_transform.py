import pytest

from src.reports.reports_transform import (
    merge_transactions_products
)


def test_merge_transactions_products():

    transactions = {
        "123": {
            "date": "01/09/2024",
            "user_data": {
                "city": "New Josephstad",
                "state": "New Jersey"
            }
        }
    }

    products = [
        {
            "transaction_id": "123",
            "products": [
                {
                    "description": "Product A",
                    "SKU": "abc123",
                    "product_price": 93.64,
                    "color": "gray",
                    "quantity": 1
                },
                {
                    "description": "Product B",
                    "SKU": "def456",
                    "product_price": 50.00,
                    "color": "black",
                    "quantity": 2
                }
            ]
        }
    ]

    result = merge_transactions_products(
        transactions,
        products
    )

    assert len(result) == 2

    assert result[0] == {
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

    assert result[1]["SKU"] == "def456"
    assert result[1]["quantity"] == 2


def test_merge_transactions_products_missing_transaction():

    transactions = {}

    products = [
        {
            "transaction_id": "999",
            "products": [
                {
                    "description": "Product A",
                    "SKU": "abc123",
                    "product_price": 93.64,
                    "color": "gray",
                    "quantity": 1
                }
            ]
        }
    ]

    with pytest.raises(ValueError, match="Transação não encontrada"):
        merge_transactions_products(transactions, products)