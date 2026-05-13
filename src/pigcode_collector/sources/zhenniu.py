from __future__ import annotations

from ..base import BaseSource
from ..models import FeedSection, ResourceItem
from ..utils import absolute_url, fetch_soup, fill_current_year


class ZhenniuSource(BaseSource):
    source_id = "zhenniu"
    source_name = "真牛论坛"
    base_url = "https://www.zn526.cc/"

    def fetch_sections(self) -> list[FeedSection]:
        soup = fetch_soup(self.base_url)

        return [
            self.build_section("new", "最新", self._parse_tab(soup, "klp_tab01")),
            self.build_section("hot", "热门", self._parse_tab(soup, "klp_tab02")),
            self.build_section("essence", "推荐", self._parse_tab(soup, "klp_tab03")),
        ]

    def _parse_tab(self, soup, tab_id: str) -> list[ResourceItem]:
        tab = soup.find(id=tab_id)
        if not tab:
            return []

        result: list[ResourceItem] = []
        for item in tab.find_all("li"):
            date_node = item.find("em")
            link = item.find("a")

            if not date_node or not link:
                continue

            href = link.get("href")
            if not href:
                continue

            result.append(
                self.build_item(
                    title=link.get("title") or link.get_text(strip=True),
                    url=absolute_url(self.base_url, href),
                    date=fill_current_year(date_node.get_text(strip=True)),
                )
            )

        return result
