from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime


@dataclass(slots=True)
class ResourceItem:
    title: str
    url: str
    date: str = ""

    def to_dict(self) -> dict[str, str]:
        return asdict(self)


@dataclass(slots=True)
class FeedSection:
    key: str
    name: str
    items: list[ResourceItem] = field(default_factory=list)

    def to_dict(self) -> dict[str, object]:
        return {
            "key": self.key,
            "name": self.name,
            "items": [item.to_dict() for item in self.items],
        }


@dataclass(slots=True)
class SourceResult:
    source_id: str
    source_name: str
    success: bool = True
    error: str = ""
    fetched_at: str = field(
        default_factory=lambda: datetime.now().astimezone().isoformat(timespec="seconds")
    )
    sections: list[FeedSection] = field(default_factory=list)

    @property
    def item_count(self) -> int:
        return sum(len(section.items) for section in self.sections)

    @property
    def section_count(self) -> int:
        return len(self.sections)

    def to_dict(self) -> dict[str, object]:
        return {
            "source_id": self.source_id,
            "source_name": self.source_name,
            "success": self.success,
            "error": self.error,
            "fetched_at": self.fetched_at,
            "item_count": self.item_count,
            "section_count": self.section_count,
            "sections": [section.to_dict() for section in self.sections],
        }
