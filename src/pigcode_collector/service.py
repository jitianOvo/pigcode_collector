from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from datetime import datetime, timedelta
from threading import Lock

from .models import SourceResult
from .registry import SOURCE_REGISTRY, get_source, iter_sources


CACHE_TTL = timedelta(minutes=10)


@dataclass(slots=True)
class CacheEntry:
    result: SourceResult
    expires_at: datetime


_cache: dict[str, CacheEntry] = {}
_cache_lock = Lock()


def list_sources() -> list[dict[str, str]]:
    return [
        {"source_id": source.source_id, "source_name": source.source_name}
        for source in iter_sources()
    ]


def fetch_source(source_id: str, force_refresh: bool = False) -> SourceResult:
    if source_id not in SOURCE_REGISTRY:
        raise KeyError(f"Unknown source: {source_id}")

    if not force_refresh:
        cached = _get_cached(source_id)
        if cached is not None:
            return cached

    result = _safe_fetch(source_id)
    _store_cached(result)
    return result


def fetch_all_sources(force_refresh: bool = False) -> list[SourceResult]:
    sources = iter_sources()
    ordered_ids = [source.source_id for source in sources]
    result_map: dict[str, SourceResult] = {}
    pending_ids: list[str] = []

    if not force_refresh:
        for source_id in ordered_ids:
            cached = _get_cached(source_id)
            if cached is None:
                pending_ids.append(source_id)
            else:
                result_map[source_id] = cached
    else:
        pending_ids = ordered_ids[:]

    if pending_ids:
        with ThreadPoolExecutor(max_workers=min(5, len(pending_ids))) as executor:
            future_map = {
                executor.submit(_safe_fetch, source_id): source_id for source_id in pending_ids
            }
            for future in as_completed(future_map):
                result = future.result()
                result_map[result.source_id] = result
                _store_cached(result)

    return [result_map[source_id] for source_id in ordered_ids]


def summarize_results(results: list[SourceResult]) -> dict[str, int]:
    return {
        "source_count": len(results),
        "success_count": sum(1 for result in results if result.success),
        "failed_count": sum(1 for result in results if not result.success),
        "section_count": sum(result.section_count for result in results),
        "item_count": sum(result.item_count for result in results),
    }


def build_dashboard_payload(
    *,
    selected_source: str = "all",
    force_refresh: bool = False,
) -> dict[str, object]:
    if selected_source == "all":
        results = fetch_all_sources(force_refresh=force_refresh)
    else:
        results = [fetch_source(selected_source, force_refresh=force_refresh)]

    result_map = {result.source_id: result for result in results}
    sources = []

    for meta in list_sources():
        current = result_map.get(meta["source_id"])
        sources.append(
            {
                **meta,
                "loaded": current is not None,
                "success": current.success if current else None,
                "item_count": current.item_count if current else 0,
                "section_count": current.section_count if current else 0,
                "fetched_at": current.fetched_at if current else "",
            }
        )

    return {
        "selected_source": selected_source,
        "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "summary": summarize_results(results),
        "sources": sources,
        "results": [result.to_dict() for result in results],
    }


def _safe_fetch(source_id: str) -> SourceResult:
    source = get_source(source_id)
    try:
        return source.fetch()
    except Exception as exc:
        return SourceResult(
            source_id=source.source_id,
            source_name=source.source_name,
            success=False,
            error=str(exc),
            sections=[],
        )


def _get_cached(source_id: str) -> SourceResult | None:
    now = datetime.now()
    with _cache_lock:
        entry = _cache.get(source_id)
        if entry is None:
            return None
        if entry.expires_at <= now:
            _cache.pop(source_id, None)
            return None
        return entry.result


def _store_cached(result: SourceResult) -> None:
    with _cache_lock:
        _cache[result.source_id] = CacheEntry(
            result=result,
            expires_at=datetime.now() + CACHE_TTL,
        )
