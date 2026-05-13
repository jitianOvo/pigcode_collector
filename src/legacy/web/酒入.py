import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin


BASE_URL = "https://www.jr40.xyz/forum.php"
HOST = "https://www.jr40.xyz/"


headers = {
    "User-Agent": "Mozilla/5.0"
}


def _get_jr40_block(block_title):
    """
    通用解析函数
    返回:
    [
        {
            "title": "",
            "url": "",
            "date": ""
        }
    ]
    """

    html = requests.get(BASE_URL, headers=headers, timeout=10).text
    soup = BeautifulSoup(html, "html.parser")

    result = []

    # 找所有 block
    blocks = soup.find_all("div", class_="block")

    for block in blocks:

        title_span = block.find("span", class_="titletext")

        if not title_span:
            continue

        current_title = title_span.get_text(strip=True)

        if current_title != block_title:
            continue

        ul = block.find("ul")

        if not ul:
            continue

        lis = ul.find_all("li")

        for li in lis:

            a = li.find("a")

            span = li.find("span")

            if not a:
                continue

            title = a.get("title") or a.get_text(strip=True)

            href = a.get("href", "").strip()

            url = urljoin(HOST, href)

            date = span.get_text(strip=True) if span else ""

            result.append({
                "title": title,
                "url": url,
                "date": date
            })

        break

    return result


def get_jr40_new():
    """
    最新贴
    """
    return _get_jr40_block("最新贴")


def get_jr40_reply():
    """
    新回复
    """
    return _get_jr40_block("新回复")


def get_jr40_essence():
    """
    精华帖
    """
    return _get_jr40_block("精华帖")



# 测试
if __name__ == "__main__":

    print("====== 最新贴 ======")
    print(get_jr40_new())

    print("\n===== 新回复 =====")
    print(get_jr40_reply())

    print("\n===== 精华帖 =====")
    print(get_jr40_essence())