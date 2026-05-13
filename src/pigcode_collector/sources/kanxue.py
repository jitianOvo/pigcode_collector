from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor

from ..base import BaseSource
from ..models import FeedSection, ResourceItem
from ..utils import absolute_url, fetch_soup, parse_cn_relative_date


class KanxueSource(BaseSource):
    source_id = "kanxue"
    source_name = "看雪论坛"
    base_url = "https://bbs.kanxue.com/"

    def fetch_sections(self) -> list[FeedSection]:
        items = self._fetch_all_posts()

        return [
            self.build_section("new", "新帖", items[0:10]),
            self.build_section("hot", "热门", items[10:20]),
            self.build_section("essence", "精华", items[20:30]),
        ]

    def _fetch_all_posts(self) -> list[ResourceItem]:
        soup = fetch_soup(self.base_url)
        items = [
            self.build_item(
                title=post.get_text(strip=True),
                url=absolute_url(self.base_url, post.get("href", "")),
            )
            for post in soup.select("a.bbs_home_page_list_title")
        ]

        if not items:
            return []

        with ThreadPoolExecutor(max_workers=8) as executor:
            dates = list(executor.map(self._fetch_post_date, [item.url for item in items]))

        for item, date_value in zip(items, dates):
            item.date = date_value

        return items

    def _fetch_post_date(self, url: str) -> str:
        try:
            soup = fetch_soup(url)
        except Exception:
            return ""

        date_node = soup.select_one(".date")
        if not date_node:
            return ""

        return parse_cn_relative_date(date_node.get_text(strip=True))
