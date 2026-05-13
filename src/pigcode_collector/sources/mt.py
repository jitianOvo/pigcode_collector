from __future__ import annotations

import re

from ..base import BaseSource
from ..models import FeedSection, ResourceItem
from ..utils import absolute_url, fetch_soup, fill_current_year


class MTSource(BaseSource):
    source_id = "mt"
    source_name = "MT论坛"
    base_url = "https://bbs.binmt.cc/forum.php"
    site_url = "https://bbs.binmt.cc/"

    def fetch_sections(self) -> list[FeedSection]:
        soup = fetch_soup(self.base_url)
        items = [item for div in soup.select("div.threadline_7ree") if (item := self._parse_item(div))]

        return [
            self.build_section("new", "新鲜出炉", items[0:10]),
            self.build_section("follow", "最新关注", items[10:20]),
            self.build_section("essence", "精华采撷", items[20:30]),
            self.build_section("hot", "人气热门", items[30:40]),
        ]

    def _parse_item(self, div) -> ResourceItem | None:
        link = div.find("a")
        if not link:
            return None

        href = link.get("href")
        if not href:
            return None

        tips = link.get("tips", "")
        full_date = ""

        full_date_match = re.search(r"时间：(\d{4}-\d{2}-\d{2})", tips)
        month_day_match = re.search(r"(\d{2}-\d{2})", tips)

        if full_date_match:
            full_date = full_date_match.group(1)
        elif month_day_match:
            full_date = fill_current_year(month_day_match.group(1))

        return self.build_item(
            title=link.get("title") or link.get_text(strip=True),
            url=absolute_url(self.site_url, href),
            date=full_date,
        )
