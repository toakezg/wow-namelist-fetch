from __future__ import annotations

import csv
from pathlib import Path

from wow_names.models import FetchOptions
from wow_names.sources.base import BaseSource, SourceError
from wow_names.utils import normalize_name


class CsvSource(BaseSource):
    name = "csv"

    def __init__(self, base_dir: str = "data") -> None:
        self.base_dir = Path(base_dir)

    def fetch(self, options: FetchOptions) -> list[dict]:
        path = self.base_dir / f"{options.category}.csv"
        if not path.exists():
            raise SourceError(f"CSV file not found: {path}")

        records: list[dict] = []
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            for row in reader:
                records.append({"id": row.get("id"), "name": normalize_name(row.get("name"))})
        if options.limit is not None:
            records = records[: options.limit]
        return records
