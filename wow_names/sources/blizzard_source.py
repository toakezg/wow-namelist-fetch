from __future__ import annotations

from wow_names.models import FetchOptions
from wow_names.sources.base import BaseSource, SourceError


class BlizzardSource(BaseSource):
    name = "blizzard"

    def fetch(self, options: FetchOptions) -> list[dict]:
        raise SourceError(
            "Blizzard source is a stub in this first pass. Add OAuth credentials and category endpoints to enable it."
        )
