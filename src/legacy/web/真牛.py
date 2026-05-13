import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from datetime import datetime


BASE_URL = "https://www.zn526.cc/"


def _parse_tab(tab_id):
    """
    通用解析函数
    """
    response = requests.get(BASE_URL, timeout=10)
    response.encoding = response.apparent_encoding

    soup = BeautifulSoup(response.text, "html.parser")

    result = []
    year = datetime.now().year

    tab = soup.find(id=tab_id)
    if not tab:
        return []

    for li in tab.find_all("li"):

        em = li.find("em")
        a = li.find("a")

        if not (em and a):
            continue

        date_text = em.get_text(strip=True)  # 05-08
        title = a.get("title") or a.get_text(strip=True)
        href = a.get("href")

        if not href:
            continue

        full_url = urljoin(BASE_URL, href)

        # 年份补全
        full_date = f"{year}-{date_text}"

        result.append({
            "title": title,
            "url": full_url,
            "date": full_date
        })

    return result


# ========== 三个对外函数 ==========

def get_zn_week_new():
    """最新"""
    return _parse_tab("klp_tab01")


def get_zn_week_hot():
    """热门"""
    return _parse_tab("klp_tab02")


def get_zn_week_essence():
    """推荐（你说的第三列）"""
    return _parse_tab("klp_tab03")


# 测试
if __name__ == "__main__":
    print("NEW:", get_zn_week_new())
    print("HOT:", get_zn_week_hot())
    print("ESS:", get_zn_week_essence())