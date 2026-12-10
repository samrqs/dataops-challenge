from unittest.mock import patch, Mock

import pytest

from src.reports.reports_get_data import get_report_data


@pytest.mark.parametrize(
    "report_type, expected_data",
    [
        (
            "transactions",
            {
                "transaction_123": {
                    "date": "2026-12-10",
                    "user_data": {
                        "email": "teste@example.com",
                        "name": "Usuario Teste"
                    }
                }
            }
        ),
        (
            "products",
            [
                {
                    "transaction_id": "transaction_123",
                    "products": [
                        {
                            "description": "Produto A",
                            "SKU": "SKU001",
                            "quantity": 2
                        }
                    ]
                }
            ]
        ),
        (
            "media_performance",
            [
                {
                    "date": "2026-12-10",
                    "platform": "Platform A",
                    "campaign_name": "Campaign A",
                    "clicks": "100",
                    "impressions": "1000",
                    "cost": "50.00"
                }
            ]
        )
    ]
)
@patch("src.reports.reports_get_data.requests.post")
@patch("src.reports.reports_get_data.os.getenv")
def test_get_report_data(
    mock_getenv,
    mock_post,
    report_type,
    expected_data
):

    mock_getenv.return_value = "https://api.exemplo.com"

    mock_response = Mock()
    mock_response.json.return_value = expected_data
    mock_post.return_value = mock_response

    result = get_report_data(
        access_token="fake_token",
        process_id="process_123",
        report_type=report_type
    )

    assert result == expected_data

    _, kwargs = mock_post.call_args

    assert kwargs["json"]["resource"] == "get_data"
    assert kwargs["json"]["report_type"] == report_type
    assert kwargs["json"]["process_id"] == "process_123"

    assert kwargs["headers"]["Authorization"] == "Bearer fake_token"


def test_invalid_report_type():

    with pytest.raises(ValueError):
        get_report_data(
            access_token="fake_token",
            process_id="process_123",
            report_type="invalid_report"
        )