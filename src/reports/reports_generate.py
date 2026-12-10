import os
import requests


def generate_report(
    access_token: str,
    data_inicial: str,
    data_final: str
) -> str:

    api_url = os.getenv("API_URL")

    if not api_url:
        raise ValueError("API_URL não configurada.")

    payload = {
        "resource": "generate_report",
        "period": {
            "start": data_inicial,
            "end": data_final
        },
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