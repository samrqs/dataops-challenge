from unittest.mock import patch, Mock

import pytest

from src.reports.reports_check import check_report


@patch("src.reports.reports_check.requests.post")
@patch("src.reports.reports_check.os.getenv")
def test_check_report_ready(mock_getenv, mock_post):

    mock_getenv.return_value = "https://api.exemplo.com"

    mock_response = Mock()
    mock_response.json.return_value = {
        "created_at": "2026-12-10T09:00:00",
        "ready": True
    }

    mock_post.return_value = mock_response

    result = check_report(
        access_token="fake_token",
        process_id="process_123"
    )

    assert result["ready"] is True
    mock_post.assert_called_once()


@patch("src.reports.reports_check.time.sleep")
@patch("src.reports.reports_check.requests.post")
@patch("src.reports.reports_check.os.getenv")
def test_check_report_becomes_ready(
    mock_getenv,
    mock_post,
    mock_sleep
):

    mock_getenv.return_value = "https://api.exemplo.com"

    response_processing = Mock()
    response_processing.json.return_value = {
        "created_at": "2026-12-10T09:00:00",
        "ready": False
    }

    response_ready = Mock()
    response_ready.json.return_value = {
        "created_at": "2026-12-10T09:00:00",
        "ready": True
    }

    mock_post.side_effect = [
        response_processing,
        response_ready
    ]

    result = check_report(
        access_token="fake_token",
        process_id="process_123",
        interval=1,
        max_attempts=3
    )

    assert result["ready"] is True
    assert mock_post.call_count == 2
    mock_sleep.assert_called_once_with(1)


@patch("src.reports.reports_check.time.sleep")
@patch("src.reports.reports_check.requests.post")
@patch("src.reports.reports_check.os.getenv")
def test_check_report_timeout(
    mock_getenv,
    mock_post,
    mock_sleep
):

    mock_getenv.return_value = "https://api.exemplo.com"

    mock_response = Mock()
    mock_response.json.return_value = {
        "created_at": "2026-12-10T09:00:00",
        "ready": False
    }

    mock_post.return_value = mock_response

    with pytest.raises(TimeoutError):
        check_report(
            access_token="fake_token",
            process_id="process_123",
            interval=1,
            max_attempts=3
        )

    assert mock_post.call_count == 3
    assert mock_sleep.call_count == 2
