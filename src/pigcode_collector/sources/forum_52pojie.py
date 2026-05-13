from __future__ import annotations

import re

from bs4 import BeautifulSoup

from ..base import BaseSource
from ..models import FeedSection, ResourceItem
from ..utils import absolute_url, fetch_soup


class Forum52Source(BaseSource):
    source_id = "52pojie"
    source_name = "吾爱破解"
    base_url = "https://www.52pojie.cn/index.php"
    site_url = "https://www.52pojie.cn/"

    def fetch_sections(self) -> list[FeedSection]:
        soup = fetch_soup(self.base_url)
        sections = [self._parse_section(str(td)) for td in soup.select("td[valign='top']")[:4]]

        return [
            self.build_section("new", "新鲜出炉", sections[0]),
            self.build_section("tech", "技术分享", sections[1]),
            self.build_section("hot", "人气热门", sections[2]),
            self.build_section("essence", "精华采撷", sections[3]),
        ]

    def _parse_section(self, td_html: str) -> list[ResourceItem]:
        soup = BeautifulSoup(td_html, "html.parser")
        result: list[ResourceItem] = []

        for link in soup.select("div.threadline_7ree a"):
            tips = link.get("tips", "")
            date_match = re.search(r"时间：(\d{4}-\d{2}-\d{2})", tips)

            result.append(
                self.build_item(
                    title=link.get_text(strip=True),
                    url=absolute_url(self.site_url, link.get("href", "").strip()),
                    date=date_match.group(1) if date_match else "",
                )
            )

        return result
