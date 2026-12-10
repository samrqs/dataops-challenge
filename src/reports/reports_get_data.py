import os
import requests


REPORT_TYPES = [
    "transactions",
    "products",
    "media_performance"
]


def get_report_data(
    access_token: str,
    process_id: str,
    report_type: str
):

    if report_type not in REPORT_TYPES:
        raise ValueError(
            f"Tipo de relatório inválido: {report_type}"
        )

    api_url = os.getenv("API_URL")

    if not api_url:
        raise ValueError("API_URL não configurada.")

    payload = {
        "resource": "get_data",
        "report_type": report_type,
        "process_id": process_id,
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
            timeout=60
        )

        response.raise_for_status()

    except requests.exceptions.HTTPError as exc:
        raise RuntimeError(
            f"Falha ao recuperar relatório {report_type}: erro HTTP."
        ) from exc

    except requests.exceptions.Timeout as exc:
        raise RuntimeError(
            f"Falha ao recuperar relatório {report_type}: timeout."
        ) from exc

    except requests.exceptions.ConnectionError as exc:
        raise RuntimeError(
            f"Falha ao recuperar relatório {report_type}: "
            "não foi possível conectar à API."
        ) from exc

    try:
        result = response.json()
    except ValueError as exc:
        raise ValueError(
            f"Falha ao recuperar relatório {report_type}: "
            "resposta não é um JSON válido."
        ) from exc

    if not isinstance(result, (dict, list)):
        raise ValueError(
            f"Falha ao recuperar relatório {report_type}: "
            "formato de resposta inválido."
        )

    return result


def get_all_reports_data(
    access_token: str,
    process_id: str
) -> dict:

    reports_data = {}

    for report_type in REPORT_TYPES:

        print(f"Recuperando relatório: {report_type}")

        data = get_report_data(
            access_token=access_token,
            process_id=process_id,
            report_type=report_type
        )

        reports_data[report_type] = data

        print(f"Relatório {report_type} recuperado!")

    return reports_data