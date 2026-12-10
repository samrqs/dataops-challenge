
from unittest.mock import patch, Mock

from src.reports.reports_generate import generate_report


@patch("src.reports.reports_generate.requests.post")
@patch("src.reports.reports_generate.os.getenv")
def test_generate_report(mock_getenv, mock_post):

    mock_getenv.return_value = "https://api.exemplo.com"

    mock_response = Mock()
    mock_response.json.return_value = {
        "process_id": "process_123"
    }
    mock_response.raise_for_status.return_value = None

    mock_post.return_value = mock_response

    process_id = generate_report(
        access_token="fake_token",
        data_inicial="2026-11-10",
        data_final="2026-12-10"
    )

    assert process_id == "process_123"

    mock_post.assert_called_once()

    args, kwargs = mock_post.call_args

    assert kwargs["json"] == {
        "resource": "generate_report",
        "period": {
            "start": "2026-11-10",
            "end": "2026-12-10"
        },
        "access_token": "fake_token"
    }

    assert kwargs["headers"]["Authorization"] == "Bearer fake_token"
    assert kwargs["headers"]["Content-Type"] == "application/json"