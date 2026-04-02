from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Iterable


LOGGER = logging.getLogger(__name__)


def normalize_name(value: str | None) -> str:
    if value is None:
        return ""
    return " ".join(value.split()).strip()


def dedupe_records(records: Iterable[dict]) -> list[dict]:
    deduped: dict[str, dict] = {}
    for record in records:
        name = normalize_name(record.get("name"))
        if not name:
            continue
        key = name.casefold()
        if key not in deduped:
            deduped[key] = {"id": record.get("id"), "name": name}
    return sorted(deduped.values(), key=lambda item: item["name"].casefold())


def ensure_directory(path: str | Path) -> Path:
    directory = Path(path)
    directory.mkdir(parents=True, exist_ok=True)
    return directory


def dump_raw_cache(raw_cache_dir: str | None, source: str, category: str, suffix: str, content: str) -> None:
    if not raw_cache_dir:
        return
    directory = ensure_directory(raw_cache_dir)
    target = directory / f"{source}_{category}.{suffix}"
    LOGGER.info("Saving raw response to %s", target)
    target.write_text(content, encoding="utf-8")


def write_txt(path: Path, records: list[dict]) -> None:
    lines = [record["name"] for record in records]
    path.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")


def write_json(path: Path, records: list[dict]) -> None:
    path.write_text(json.dumps(records, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
