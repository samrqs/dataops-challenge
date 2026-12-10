from datetime import datetime


def merge_transactions_products(
    transactions: dict,
    products: list
) -> list:
    """
    Consolida os dados das transações com seus respectivos produtos.

    Busca cada transação pelo transaction_id, organiza os dados
    do cliente e associa cada produto à sua transação.
    Também padroniza a data para dd/mm/aaaa.

    Args:
        transactions: Dicionário com os dados das transações.
        products: Lista de transações contendo seus produtos.

    Returns:
        Lista de registros consolidados.

    Raises:
        ValueError: Quando uma transação referenciada não é encontrada.
    """
    merged_data = []

    for product_transaction in products:
        transaction_id = product_transaction["transaction_id"]

        transaction = transactions.get(transaction_id)

        if transaction is None:
            raise ValueError(
                f"Transação não encontrada: {transaction_id}"
            )

        user_data = transaction["user_data"]

        formatted_date = format_transaction_date(
            transaction["date"]
        )

        for product in product_transaction["products"]:
            merged_data.append({
                "transaction_id": transaction_id,
                "date": formatted_date,
                "user_city": user_data["city"],
                "user_state": user_data["state"],
                "SKU": product["SKU"],
                "description": product["description"],
                "color": product["color"],
                "product_price": product["product_price"],
                "quantity": product["quantity"]
            })

    return merged_data


def format_transaction_date(date_string: str) -> str:
    """
    Padroniza a data da transação para o formato dd/mm/aaaa.

    Aceita datas no formato original da API (YYYY-MM-DD HH:MM:SS)
    ou já formatadas (DD/MM/YYYY).

    Args:
        date_string: Data recebida da API ou já formatada.

    Returns:
        Data no formato DD/MM/YYYY.

    Raises:
        ValueError: Quando a data não corresponde a nenhum formato aceito.
    """
    formatos = [
        "%Y-%m-%d %H:%M:%S",
        "%d/%m/%Y"
    ]

    for formato in formatos:
        try:
            date_obj = datetime.strptime(date_string, formato)
            return date_obj.strftime("%d/%m/%Y")
        except ValueError:
            continue

    raise ValueError(
        f"Formato de data não reconhecido: {date_string}"
    )