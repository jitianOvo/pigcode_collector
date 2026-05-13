import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import re
from datetime import datetime


BASE_URL = "https://bbs.binmt.cc/forum.php"
SITE = "https://bbs.binmt.cc/"


# =========================
# 请求
# =========================
def fetch_mt():
    r = requests.get(BASE_URL, timeout=10)
    r.encoding = r.apparent_encoding
    return BeautifulSoup(r.text, "html.parser")


# =========================
# 提取单条
# =========================
def parse_item(div):
    a = div.find("a")
    if not a:
        return None

    title = a.get("title") or a.get_text(strip=True)
    href = a.get("href")
    tips = a.get("tips", "")

    if not href:
        return None

    url = urljoin(SITE, href)

    # 时间提取
    date = ""

    m1 = re.search(r"时间：(\d{4}-\d{2}-\d{2})", tips)
    m2 = re.search(r"(\d{2}-\d{2})", tips)

    if m1:
        date = m1.group(1)
    elif m2:
        date = f"{datetime.now().year}-{m2.group(1)}"

    return {
        "title": title,
        "url": url,
        "date": date
    }


# =========================
# 核心：全量抓取
# =========================
def get_all_mt():
    soup = fetch_mt()

    items = soup.select("div.threadline_7ree")

    result = []

    for i in items:
        data = parse_item(i)
        if data:
            result.append(data)

    return result


# =========================
# 分区切片（关键修复点）
# =========================
def split_sections(data):
    """
    MT结构固定：
    0-9   新鲜出炉
    10-19 最新关注
    20-29 精华采撷
    30-39 人气热门
    """
    return [
        data[0:10],
        data[10:20],
        data[20:30],
        data[30:40]
    ]


# =========================
# 四个函数
# =========================
def get_mt_new():
    return split_sections(get_all_mt())[0]


def get_mt_follow():
    return split_sections(get_all_mt())[1]


def get_mt_essence():
    return split_sections(get_all_mt())[2]


def get_mt_hot():
    return split_sections(get_all_mt())[3]


# =========================
# 测试
# =========================
if __name__ == "__main__":
    print(get_mt_new())
    print(get_mt_follow())
    print(get_mt_essence())
    print(get_mt_hot())