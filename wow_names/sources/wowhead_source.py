from __future__ import annotations

import json
import logging
import re
import time

import requests
from bs4 import BeautifulSoup
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from wow_names.models import FetchOptions
from wow_names.sources.base import BaseSource, SourceError
from wow_names.sources.selectors import WOWHEAD_CATEGORY_CONFIG
from wow_names.utils import dump_raw_cache, normalize_name


LOGGER = logging.getLogger(__name__)


class WowheadSource(BaseSource):
    name = "wowhead"

    def __init__(self, request_delay: float = 1.0, timeout: float = 30.0) -> None:
        self.request_delay = request_delay
        self.timeout = timeout
        self.session = self._build_session()

    def fetch(self, options: FetchOptions) -> list[dict]:
        config = WOWHEAD_CATEGORY_CONFIG.get(options.category)
        if not config:
            raise SourceError(f"Unsupported category: {options.category}")
        if config["mode"] == "unsupported":
            raise SourceError(config["reason"])

        url = config["url"]
        LOGGER.info("Fetching %s from %s", options.category, url)
        response = self.session.get(url, timeout=self.timeout)
        response.raise_for_status()
        dump_raw_cache(
            raw_cache_dir=options.raw_cache_dir,
            source=self.name,
            category=options.category,
            suffix=config["cache_suffix"],
            content=response.text,
        )

        records = self._parse_records(response.text, config)
        if options.limit is not None:
            records = records[: options.limit]

        time.sleep(self.request_delay)
        LOGGER.info("Parsed %s raw records for %s", len(records), options.category)
        return records

    def _build_session(self) -> requests.Session:
        session = requests.Session()
        retry = Retry(
            total=3,
            backoff_factor=1.0,
            status_forcelist=(429, 500, 502, 503, 504),
            allowed_methods=("GET",),
        )
        adapter = HTTPAdapter(max_retries=retry)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        session.headers.update(
            {
                "User-Agent": "wowhead-name-fetch/0.1 (+https://example.invalid/contact; educational scraper)",
                "Accept-Language": "en-US,en;q=0.9",
            }
        )
        return session

    def _parse_records(self, html: str, config: dict) -> list[dict]:
        soup = BeautifulSoup(html, "html.parser")

        if config["mode"] == "embedded_variable":
            return self._parse_embedded_variable(soup, config["variable_name"])
        if config["mode"] == "inline_listview_data":
            return self._parse_inline_listview_data(soup, config["listview_id"])
        raise SourceError(f"Unsupported parse mode: {config['mode']}")

    def _parse_embedded_variable(self, soup: BeautifulSoup, variable_name: str) -> list[dict]:
        pattern = re.compile(rf"var\s+{re.escape(variable_name)}\s*=\s*(\[[\s\S]*?\]);")
        for script in soup.find_all("script"):
            script_text = script.string or script.get_text()
            if not script_text or variable_name not in script_text:
                continue
            match = pattern.search(script_text)
            if not match:
                continue
            payload = self._load_javascript_array(match.group(1))
            return self._normalize_records(payload)
        raise SourceError(f"Could not find embedded variable {variable_name!r} in Wowhead HTML")

    def _parse_inline_listview_data(self, soup: BeautifulSoup, listview_id: str) -> list[dict]:
        # This assumes the page contains an inline `new Listview({... data:[...] })` block.
        # If Wowhead switches to deferred JS fetching, this parser is likely to break first.
        for script in soup.find_all("script"):
            script_text = script.string or script.get_text()
            if not script_text or listview_id not in script_text or "new Listview" not in script_text:
                continue
            if not self._script_mentions_listview_id(script_text, listview_id):
                continue
            payload = self._load_javascript_array(self._extract_data_array(script_text))
            return self._normalize_records(payload)
        raise SourceError(f"Could not find inline listview data for {listview_id!r} in Wowhead HTML")

    def _normalize_records(self, payload: list[dict]) -> list[dict]:
        records: list[dict] = []
        for item in payload:
            records.append(
                {
                    "id": item.get("id"),
                    "name": normalize_name(item.get("name") or item.get("displayName")),
                }
            )
        return records

    def _script_mentions_listview_id(self, script_text: str, listview_id: str) -> bool:
        patterns = (
            rf'"id"\s*:\s*"{re.escape(listview_id)}"',
            rf"'id'\s*:\s*'{re.escape(listview_id)}'",
            rf"\bid\s*:\s*'{re.escape(listview_id)}'",
            rf'\bid\s*:\s*"{re.escape(listview_id)}"',
        )
        return any(re.search(pattern, script_text) for pattern in patterns)

    def _extract_data_array(self, script_text: str) -> str:
        data_match = re.search(r'["'']?data["'']?\s*:\s*\[', script_text)
        if not data_match:
            raise SourceError("Could not find listview data array in inline Wowhead script")

        start = script_text.find("[", data_match.start())
        depth = 0
        in_string = False
        escape = False
        quote_char = ""

        for index in range(start, len(script_text)):
            char = script_text[index]

            if in_string:
                if escape:
                    escape = False
                elif char == "\\":
                    escape = True
                elif char == quote_char:
                    in_string = False
                continue

            if char in ("'", '"'):
                in_string = True
                quote_char = char
                continue

            if char == "[":
                depth += 1
            elif char == "]":
                depth -= 1
                if depth == 0:
                    return script_text[start : index + 1]

        raise SourceError("Could not determine the end of the inline Wowhead data array")

    def _load_javascript_array(self, value: str) -> list[dict]:
        normalized = re.sub(r'([\[{,]\s*)([A-Za-z_][A-Za-z0-9_]*)(\s*:)', r'\1"\2"\3', value)
        return json.loads(normalized)

