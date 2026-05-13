from __future__ import annotations

from abc import ABC, abstractmethod

from .models import FeedSection, ResourceItem, SourceResult


class BaseSource(ABC):
    source_id: str = ""
    source_name: str = ""

    def fetch(self) -> SourceResult:
        return SourceResult(
            source_id=self.source_id,
            source_name=self.source_name,
            sections=self.fetch_sections(),
        )

    @abstractmethod
    def fetch_sections(self) -> list[FeedSection]:
        raise NotImplementedError

    @staticmethod
    def build_item(title: str, url: str, date: str = "") -> ResourceItem:
        return ResourceItem(title=title, url=url, date=date)

    @staticmethod
    def build_section(key: str, name: str, items: list[ResourceItem]) -> FeedSection:
        return FeedSection(key=key, name=name, items=items)
