def merge_transactions_products(
    transactions: dict,
    products: list
) -> list:
    merged_data = []

    for product_transaction in products:
        transaction_id = product_transaction["transaction_id"]

        transaction = transactions.get(transaction_id)

        if transaction is None:
            raise ValueError(
                f"Transação não encontrada: {transaction_id}"
            )

        user_data = transaction["user_data"]

        for product in product_transaction["products"]:
            merged_data.append({
                "transaction_id": transaction_id,
                "date": transaction["date"],
                "user_city": user_data["city"],
                "user_state": user_data["state"],
                "SKU": product["SKU"],
                "description": product["description"],
                "color": product["color"],
                "product_price": product["product_price"],
                "quantity": product["quantity"]
            })

    return merged_data