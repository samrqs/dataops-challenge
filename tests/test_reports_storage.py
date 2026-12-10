import csv

from src.reports import reports_storage


def test_save_media_performance(tmp_path, monkeypatch):
    monkeypatch.setattr(
        reports_storage,
        "DATA_PROCESSED_DIR",
        tmp_path / "data" / "processed"
    )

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

    result = reports_storage.save_media_performance(data)

    output_file = tmp_path / "data" / "processed" / "media_performance.csv"

    assert output_file.exists()
    assert result == str(output_file.resolve())

    with output_file.open(
        encoding="utf-8",
        newline=""
    ) as file:
        saved_data = list(csv.DictReader(file))

    assert len(saved_data) == 1
    assert saved_data[0]["date"] == "2026-12-10"
    assert saved_data[0]["platform"] == "Platform A"
    assert saved_data[0]["campaign_name"] == "Campaign A"
    assert saved_data[0]["clicks"] == "100"
    assert saved_data[0]["impressions"] == "1000"
    assert saved_data[0]["cost"] == "50.00"