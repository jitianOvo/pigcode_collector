import re
import requests
from bs4 import BeautifulSoup

BASE_URL = "https://www.52pojie.cn/"


def _parse_52_section(td_html):
    """
    解析一个板块
    """

    soup = BeautifulSoup(td_html, "html.parser")

    result = []

    items = soup.select("div.threadline_7ree a")

    for item in items:

        title = item.get_text(strip=True)

        href = item.get("href", "").strip()

        if not href.startswith("http"):
            href = BASE_URL + href

        tips = item.get("tips", "")

        # 提取时间
        date_match = re.search(r'时间：(\d{4}-\d{2}-\d{2})', tips)

        date = date_match.group(1) if date_match else ""

        result.append({
            "title": title,
            "url": href,
            "date": date
        })

    return result


def _get_all_52_sections():

    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0.0.0 Safari/537.36 Edg/148.0.0.0"}

    r = requests.get("https://www.52pojie.cn/index.php", headers=headers)

    html = r.text

    soup = BeautifulSoup(html, "html.parser")

    # 5个td结构
    tds = soup.select("td[valign='top']")

    sections = []

    for td in tds[:4]:  # 第五个不要
        sections.append(_parse_52_section(str(td)))

    return sections


def get_52_new():
    """
    新鲜出炉
    """
    return _get_all_52_sections()[0]


def get_52_tech():
    """
    技术分享
    """
    return _get_all_52_sections()[1]


def get_52_hot():
    """
    人气热门
    """
    return _get_all_52_sections()[2]


def get_52_essence():
    """
    精华采撷
    """
    return _get_all_52_sections()[3]


# 测试
if __name__ == "__main__":

    print("====== 新鲜出炉 ======")
    print(get_52_new())

    print("\n====== 技术分享 ======")
    print(get_52_tech())

    print("\n====== 人气热门 ======")
    print(get_52_hot())

    print("\n====== 精华采撷 ======")
    print(get_52_essence())