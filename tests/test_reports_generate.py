from unittest.mock import patch, Mock
from datetime import date, timedelta

from src.reports.reports_generate import generate_report


@patch("src.reports.reports_generate.requests.post")
@patch("src.reports.reports_generate.os.getenv")
@patch("src.reports.reports_generate.date")
def test_generate_report(mock_date, mock_getenv, mock_post):

    mock_getenv.return_value = "https://api.exemplo.com"

    hoje = date(2026, 12, 10)
    mock_date.today.return_value = hoje

    mock_response = Mock()
    mock_response.json.return_value = {
        "process_id": "process_123"
    }
    mock_response.raise_for_status.return_value = None

    mock_post.return_value = mock_response

    process_id = generate_report(
        access_token="fake_token"
    )

    assert process_id == "process_123"

    mock_post.assert_called_once()

    args, kwargs = mock_post.call_args

    data_inicial = hoje - timedelta(days=60)

    assert kwargs["json"] == {
        "resource": "generate_report",
        "period": {
            "start": data_inicial.strftime("%Y-%m-%d"),
            "end": hoje.strftime("%Y-%m-%d")
        },
        "access_token": "fake_token"
    }

    assert kwargs["headers"]["Authorization"] == "Bearer fake_token"
    assert kwargs["headers"]["Content-Type"] == "application/json"
    assert kwargs["timeout"] == 30