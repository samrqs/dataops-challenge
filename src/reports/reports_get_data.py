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

    response = requests.post(
        api_url,
        json=payload,
        headers=headers,
        timeout=60
    )

    response.raise_for_status()

    return response.json()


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