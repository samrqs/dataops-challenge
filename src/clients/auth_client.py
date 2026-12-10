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

    response = requests.post(
        token_url,
        json=data,
        timeout=30
    )

    response.raise_for_status()

    token_data = response.json()

    return {
        "access_token": token_data["access_token"],
        "token_type": token_data["token_type"],
        "expires_in": token_data["expires_in"]
    }