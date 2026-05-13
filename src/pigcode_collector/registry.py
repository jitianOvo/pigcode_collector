from __future__ import annotations

from .base import BaseSource
from .sources import Forum52Source, JR40Source, KanxueSource, MTSource, ZhenniuSource


SOURCE_REGISTRY: dict[str, type[BaseSource]] = {
    MTSource.source_id: MTSource,
    Forum52Source.source_id: Forum52Source,
    KanxueSource.source_id: KanxueSource,
    ZhenniuSource.source_id: ZhenniuSource,
    JR40Source.source_id: JR40Source,
}


def get_source(source_id: str) -> BaseSource:
    try:
        return SOURCE_REGISTRY[source_id]()
    except KeyError as exc:
        raise KeyError(f"未知站点: {source_id}") from exc


def iter_sources() -> list[BaseSource]:
    return [source_cls() for source_cls in SOURCE_REGISTRY.values()]
