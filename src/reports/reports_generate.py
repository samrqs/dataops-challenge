import os
import requests

from datetime import date, timedelta


def generate_report(
    access_token: str
) -> str:

    api_url = os.getenv("API_URL")

    if not api_url:
        raise ValueError("API_URL não configurada.")

    hoje = date.today()
    data_inicial = hoje - timedelta(days=60)

    period = {
        "start": data_inicial.strftime("%Y-%m-%d"),
        "end": hoje.strftime("%Y-%m-%d")
    }
    payload = {
        "resource": "generate_report",
        "period": period,
        "access_token": access_token
    }

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }

    response = requests.post(
        api_url,
        json=payload,
        headers=headers,
        timeout=30
    )

    response.raise_for_status()

    result = response.json()

    return result["process_id"]