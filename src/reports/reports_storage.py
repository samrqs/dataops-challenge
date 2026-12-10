import json
from pathlib import Path


def save_media_performance(data: list) -> str:
    output_dir = Path("data/raw")
    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = output_dir / "media_performance.json"

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)

    print(f"Relatório armazenado em: {output_file.resolve()}")

    return str(output_file.resolve())