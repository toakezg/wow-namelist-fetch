from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class FetchOptions:
    category: str
    limit: int | None = None
    raw_cache_dir: str | None = None


@dataclass(slots=True)
class ExportOptions:
    output_dir: str
    output_format: str
    resume: bool = False
