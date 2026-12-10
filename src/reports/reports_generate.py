import os
import requests

from datetime import date, timedelta

def generate_report(access_token: str) -> str:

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

    try:
        response = requests.post(
            api_url,
            json=payload,
            headers=headers,
            timeout=30
        )

        response.raise_for_status()

    except requests.exceptions.HTTPError as exc:
        raise RuntimeError(
            "Falha ao gerar relatório: erro HTTP."
        ) from exc

    except requests.exceptions.Timeout as exc:
        raise RuntimeError(
            "Falha ao gerar relatório: tempo limite excedido."
        ) from exc

    except requests.exceptions.ConnectionError as exc:
        raise RuntimeError(
            "Falha ao gerar relatório: não foi possível conectar à API."
        ) from exc

    try:
        result = response.json()
    except ValueError as exc:
        raise ValueError(
            "Falha ao gerar relatório: resposta não é um JSON válido."
        ) from exc

    if not isinstance(result, dict):
        raise ValueError(
            "Falha ao gerar relatório: formato de resposta inválido."
        )

    process_id = result.get("process_id")

    if not process_id:
        raise ValueError(
            "Falha ao gerar relatório: campo process_id ausente na resposta."
        )

    return process_id