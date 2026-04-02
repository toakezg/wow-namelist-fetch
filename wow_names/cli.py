from __future__ import annotations

import argparse
import logging

from wow_names.constants import CATEGORIES, DEFAULT_OUTPUT_DIR, FORMATS
from wow_names.models import ExportOptions, FetchOptions
from wow_names.pipeline import run_category
from wow_names.sources.base import BaseSource, SourceError
from wow_names.sources.blizzard_source import BlizzardSource
from wow_names.sources.csv_source import CsvSource
from wow_names.sources.wowhead_source import WowheadSource


LOGGER = logging.getLogger(__name__)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Fetch World of Warcraft database names.")
    parser.add_argument("--log-level", default="INFO", choices=("DEBUG", "INFO", "WARNING", "ERROR"))

    subparsers = parser.add_subparsers(dest="command", required=True)

    fetch_parser = subparsers.add_parser("fetch", help="Fetch one category")
    fetch_parser.add_argument("--category", required=True, choices=CATEGORIES)
    _add_common_fetch_args(fetch_parser)

    fetch_all_parser = subparsers.add_parser("fetch-all", help="Fetch all categories")
    _add_common_fetch_args(fetch_all_parser)

    return parser


def _add_common_fetch_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--source", default="wowhead", choices=("wowhead", "blizzard", "csv"))
    parser.add_argument("--format", dest="output_format", default="txt", choices=FORMATS)
    parser.add_argument("--output-dir", default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--limit", type=int, default=None, help="Limit records before dedupe/export for quick tests")
    parser.add_argument("--raw-cache", dest="raw_cache_dir", default=None, help="Directory for raw HTML/JSON debug dumps")
    parser.add_argument("--resume", action="store_true", help="Skip categories whose output file already exists")


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    logging.basicConfig(level=getattr(logging, args.log_level), format="%(levelname)s %(message)s")

    source = build_source(args.source)
    categories = [args.category] if args.command == "fetch" else list(CATEGORIES)
    failures: list[tuple[str, str]] = []

    for category in categories:
        fetch_options = FetchOptions(category=category, limit=args.limit, raw_cache_dir=args.raw_cache_dir)
        export_options = ExportOptions(
            output_dir=args.output_dir,
            output_format=args.output_format,
            resume=args.resume,
        )
        try:
            target, count = run_category(source, fetch_options, export_options)
            LOGGER.info("Finished %s -> %s (%s names)", category, target, count)
        except SourceError as exc:
            LOGGER.error("Failed %s: %s", category, exc)
            failures.append((category, str(exc)))
        except Exception as exc:  # pragma: no cover - defensive CLI boundary
            LOGGER.exception("Unexpected failure for %s", category)
            failures.append((category, str(exc)))

    if failures:
        LOGGER.error("Completed with %s failure(s):", len(failures))
        for category, reason in failures:
            LOGGER.error("  %s: %s", category, reason)
        return 1
    return 0


def build_source(name: str) -> BaseSource:
    if name == "wowhead":
        return WowheadSource()
    if name == "blizzard":
        return BlizzardSource()
    if name == "csv":
        return CsvSource()
    raise ValueError(f"Unknown source: {name}")
