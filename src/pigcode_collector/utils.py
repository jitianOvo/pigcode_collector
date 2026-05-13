from __future__ import annotations

import re
from datetime import datetime, timedelta
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup


DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/136.0.0.0 Safari/537.36"
    )
}


def fetch_soup(
    url: str,
    *,
    timeout: int = 10,
    headers: dict[str, str] | None = None,
    encoding: str | None = None,
) -> BeautifulSoup:
    merged_headers = DEFAULT_HEADERS.copy()
    if headers:
        merged_headers.update(headers)

    response = requests.get(url, headers=merged_headers, timeout=timeout)
    response.raise_for_status()
    response.encoding = encoding or response.apparent_encoding
    return BeautifulSoup(response.text, "html.parser")


def absolute_url(base_url: str, href: str) -> str:
    return urljoin(base_url, href)


def fill_current_year(month_day: str) -> str:
    return f"{datetime.now().year}-{month_day}"


def parse_cn_relative_date(date_text: str) -> str:
    now = datetime.now()

    day_match = re.search(r"(\d+)天前", date_text)
    if day_match:
        return (now - timedelta(days=int(day_match.group(1)))).strftime("%Y-%m-%d")

    hour_match = re.search(r"(\d+)小时前", date_text)
    if hour_match:
        return (now - timedelta(hours=int(hour_match.group(1)))).strftime("%Y-%m-%d")

    minute_match = re.search(r"(\d+)分钟前", date_text)
    if minute_match:
        return (now - timedelta(minutes=int(minute_match.group(1)))).strftime("%Y-%m-%d")

    if "昨天" in date_text:
        return (now - timedelta(days=1)).strftime("%Y-%m-%d")

    full_match = re.search(r"(\d{4}-\d{1,2}-\d{1,2})", date_text)
    if full_match:
        return full_match.group(1)

    return ""
