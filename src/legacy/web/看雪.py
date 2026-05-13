import asyncio
import aiohttp
import re

from bs4 import BeautifulSoup
from datetime import datetime, timedelta

BASE_URL = "https://bbs.kanxue.com/"

headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0.0.0 Safari/537.36 Edg/148.0.0.0"}



# 时间解析

def parse_date(date_text):

    now = datetime.now()

    if "天前" in date_text:

        days = int(re.search(r'(\d+)天前', date_text).group(1))

        return (now - timedelta(days=days)).strftime("%Y-%m-%d")

    elif "小时前" in date_text:

        hours = int(re.search(r'(\d+)小时前', date_text).group(1))

        return (now - timedelta(hours=hours)).strftime("%Y-%m-%d")

    elif "分钟前" in date_text:

        mins = int(re.search(r'(\d+)分钟前', date_text).group(1))

        return (now - timedelta(minutes=mins)).strftime("%Y-%m-%d")

    elif "昨天" in date_text:

        return (now - timedelta(days=1)).strftime("%Y-%m-%d")

    else:

        m = re.search(r'(\d{4}-\d{1,2}-\d{1,2})', date_text)

        if m:
            return m.group(1)

    return "未知"


# 获取帖子日期

async def fetch_post_date(session, item):

    try:

        async with session.get(
            item["url"],
            timeout=10
        ) as resp:

            html = await resp.text()

        soup = BeautifulSoup(html, "html.parser")

        date_node = soup.select_one(".date")

        if not date_node:
            item["date"] = "未知"
            return item

        date_text = date_node.get_text(strip=True)

        item["date"] = parse_date(date_text)

        return item

    except Exception as e:

        item["date"] = "错误"

        return item


# 获取首页全部帖子

async def get_all_posts():

    async with aiohttp.ClientSession(
        headers=headers
    ) as session:

        async with session.get(BASE_URL) as resp:

            html = await resp.text()

        soup = BeautifulSoup(html, "html.parser")

        posts = soup.select(
            "a.bbs_home_page_list_title"
        )

        result = []

        for post in posts:

            title = post.get_text(strip=True)

            href = post.get("href")

            result.append({
                "title": title,
                "url": BASE_URL + href
            })

        # 并发获取日期
        tasks = [
            fetch_post_date(session, item)
            for item in result
        ]

        return await asyncio.gather(*tasks)

def get_kx_week_new():
    """
    新帖
    """
    result = asyncio.run(get_all_posts())
    return result[:10]



def get_kx_week_hot():
    """
    热门
    """
    result = asyncio.run(get_all_posts())
    return result[10:20]


def get_kx_week_essence():
    """
    精华
    """
    result = asyncio.run(get_all_posts())
    return result[20:30]


if __name__ == "__main__":

    print("====== 新帖 ======")
    print(get_kx_week_new())

    print("\n====== 热门 ======")
    print(get_kx_week_hot())


    print("\n====== 精华 ======")
    print(get_kx_week_essence())

