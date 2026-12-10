from unittest.mock import patch, Mock

from src.clients.auth_client import get_access_token


@patch("src.clients.auth_client.requests.post")
def test_get_access_token(mock_post):

    mock_response = Mock()

    mock_response.status_code = 200
    mock_response.json.return_value = {
        "access_token": "fake_token_123",
        "token_type": "Bearer",
        "expires_in": 3600
    }

    mock_response.raise_for_status.return_value = None
    mock_post.return_value = mock_response

    token = get_access_token()

    mock_post.assert_called_once()
    mock_response.raise_for_status.assert_called_once()

    assert token["access_token"] == "fake_token_123"
    assert token["token_type"] == "Bearer"
    assert token["expires_in"] == 3600