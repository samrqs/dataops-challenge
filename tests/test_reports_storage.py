import json

from src.reports.reports_storage import save_media_performance


def test_save_media_performance(tmp_path, monkeypatch):

    monkeypatch.chdir(tmp_path)

    data = [
        {
            "date": "2026-12-10",
            "platform": "Platform A",
            "campaign_name": "Campaign A",
            "clicks": "100",
            "impressions": "1000",
            "cost": "50.00"
        }
    ]

    result = save_media_performance(data)

    output_file = tmp_path / "data/raw/media_performance.json"

    assert output_file.exists()
    assert result == str(output_file)

    with output_file.open(encoding="utf-8") as file:
        saved_data = json.load(file)

    assert saved_data == data