from __future__ import annotations

from ..base import BaseSource
from ..models import FeedSection, ResourceItem
from ..utils import absolute_url, fetch_soup


class JR40Source(BaseSource):
    source_id = "jr40"
    source_name = "酒入论坛"
    base_url = "https://www.jr40.xyz/forum.php"
    site_url = "https://www.jr40.xyz/"

    def fetch_sections(self) -> list[FeedSection]:
        soup = fetch_soup(self.base_url)

        return [
            self.build_section("new", "最新贴", self._get_block(soup, "最新贴")),
            self.build_section("reply", "新回复", self._get_block(soup, "新回复")),
            self.build_section("essence", "精华帖", self._get_block(soup, "精华帖")),
        ]

    def _get_block(self, soup, block_title: str) -> list[ResourceItem]:
        for block in soup.find_all("div", class_="block"):
            title_node = block.find("span", class_="titletext")
            if not title_node or title_node.get_text(strip=True) != block_title:
                continue

            content = block.find("ul")
            if not content:
                return []

            result: list[ResourceItem] = []
            for item in content.find_all("li"):
                link = item.find("a")
                date_node = item.find("span")

                if not link:
                    continue

                result.append(
                    self.build_item(
                        title=link.get("title") or link.get_text(strip=True),
                        url=absolute_url(self.site_url, link.get("href", "").strip()),
                        date=date_node.get_text(strip=True) if date_node else "",
                    )
                )

            return result

        return []
