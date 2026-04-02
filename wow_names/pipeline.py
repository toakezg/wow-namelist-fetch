from __future__ import annotations

import logging
from pathlib import Path

from wow_names.constants import DEFAULT_OUTPUT_DIR
from wow_names.models import ExportOptions, FetchOptions
from wow_names.sources.base import BaseSource
from wow_names.utils import dedupe_records, ensure_directory, write_json, write_txt


LOGGER = logging.getLogger(__name__)


def output_path(category: str, output_format: str, output_dir: str = DEFAULT_OUTPUT_DIR) -> Path:
    extension = "txt" if output_format == "txt" else "json"
    return Path(output_dir) / f"{category}.{extension}"


def run_category(source: BaseSource, fetch_options: FetchOptions, export_options: ExportOptions) -> tuple[Path, int]:
    target = output_path(fetch_options.category, export_options.output_format, export_options.output_dir)
    if export_options.resume and target.exists():
        LOGGER.info("Skipping %s because %s already exists", fetch_options.category, target)
        return target, 0

    ensure_directory(target.parent)
    raw_records = source.fetch(fetch_options)
    records = dedupe_records(raw_records)
    LOGGER.info("Keeping %s unique names for %s", len(records), fetch_options.category)

    if export_options.output_format == "txt":
        write_txt(target, records)
    else:
        write_json(target, records)

    LOGGER.info("Wrote %s", target)
    return target, len(records)
