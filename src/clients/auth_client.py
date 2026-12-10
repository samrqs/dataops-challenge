import os
import requests
from dotenv import load_dotenv

load_dotenv()


def get_access_token():

    token_url = os.getenv("API_URL")

    if not token_url:
        raise ValueError("API_URL não configurada.")

    data = {
        "resource": "get_access_token",
        "credentials": {
            "grant_type": "client_credentials",
            "client_id": os.getenv("CLIENT_ID"),
            "client_secret": os.getenv("CLIENT_SECRET"),
            "jwt_key": os.getenv("JWT_KEY")
        }
    }

    try:
        response = requests.post(
            token_url,
            json=data,
            timeout=30
        )

        response.raise_for_status()

    except requests.exceptions.HTTPError as exc:
        raise RuntimeError(
            "Falha na autenticação: erro HTTP ao solicitar token."
        ) from exc

    except requests.exceptions.Timeout as exc:
        raise RuntimeError(
            "Falha na autenticação: tempo limite excedido."
        ) from exc

    except requests.exceptions.ConnectionError as exc:
        raise RuntimeError(
            "Falha na autenticação: não foi possível conectar à API."
        ) from exc

    try:
        token_data = response.json()
        
        if not isinstance(token_data, dict):
            raise ValueError(
                "Falha na autenticação: formato de resposta inválido."
            )
        
    except ValueError as exc:
        raise ValueError(
            "Falha na autenticação: resposta da API não é um JSON válido."
        ) from exc

    required_fields = ["access_token", "token_type", "expires_in"]

    missing_fields = [
        field for field in required_fields
        if field not in token_data
    ]

    if missing_fields:
        raise ValueError(
            f"Falha na autenticação: campos ausentes na resposta: {missing_fields}"
        )

    return {
        "access_token": token_data.get("access_token"),
        "token_type": token_data.get("token_type"),
        "expires_in": token_data.get("expires_in")
    }