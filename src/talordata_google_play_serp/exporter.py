import csv
import json

from pathlib import Path

from talordata_google_play_serp.models import PlayItem


CSV_FIELDS = ["title", "link", "author", "rating", "price", "thumbnail", "product_id"]


def write_items_json(path: Path, items: list[PlayItem]) -> None:
    data = [item.model_dump(mode="json") for item in items]
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def write_items_csv(path: Path, items: list[PlayItem]) -> None:
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=CSV_FIELDS)
        writer.writeheader()
        for item in items:
            row = item.model_dump(mode="json")
            writer.writerow({field: row.get(field) for field in CSV_FIELDS})
