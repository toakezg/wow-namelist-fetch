from __future__ import annotations

from abc import ABC, abstractmethod

from wow_names.models import FetchOptions


class SourceError(RuntimeError):
    """Raised when a source cannot fetch or parse a category."""


class BaseSource(ABC):
    name: str

    @abstractmethod
    def fetch(self, options: FetchOptions) -> list[dict]:
        raise NotImplementedError
