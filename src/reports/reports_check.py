import os
import time
import requests


def check_report(
    access_token: str,
    process_id: str,
    interval: int = 10,
    max_attempts: int = 40
) -> dict:

    api_url = os.getenv("API_URL")

    if not api_url:
        raise ValueError("API_URL não configurada.")

    payload = {
        "resource": "check_report",
        "process_id": process_id,
        "access_token": access_token
    }

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }

    for attempt in range(1, max_attempts + 1):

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
                f"Falha ao consultar relatório {process_id}: erro HTTP."
            ) from exc

        except requests.exceptions.Timeout as exc:
            raise RuntimeError(
                f"Falha ao consultar relatório {process_id}: timeout."
            ) from exc

        except requests.exceptions.ConnectionError as exc:
            raise RuntimeError(
                f"Falha ao consultar relatório {process_id}: "
                "não foi possível conectar à API."
            ) from exc

        try:
            result = response.json()
        except ValueError as exc:
            raise ValueError(
                "Falha ao consultar relatório: resposta não é um JSON válido."
            ) from exc

        if not isinstance(result, dict):
            raise ValueError(
                "Falha ao consultar relatório: formato de resposta inválido."
            )

        if "ready" not in result:
            raise ValueError(
                "Falha ao consultar relatório: campo 'ready' ausente."
            )

        if result.get("ready") is True:
            print("Relatório pronto para extração!")
            return result

        print(
            f"Relatório em processamento... "
            f"Tentativa {attempt}/{max_attempts}"
        )

        if attempt < max_attempts:
            time.sleep(interval)

    raise TimeoutError(
        f"Relatório {process_id} não ficou pronto "
        f"após {max_attempts} tentativas."
    )