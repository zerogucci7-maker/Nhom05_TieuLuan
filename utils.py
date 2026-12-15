import requests
import json
import time
from pathlib import Path


def lay_luot_xem_wikimedia(bai_viet, bat_dau, ket_thuc,
                           user_agent, tep_json):
    """
    Thu thập lượt xem bài viết từ Wikimedia API
    và lưu dữ liệu JSON gốc.

    Người phụ trách: Diễm My
    AI hỗ trợ: ChatGPT
    """

    tep_json = Path(tep_json)

    # Sử dụng dữ liệu đã lưu nếu có
    if tep_json.exists():
        with open(tep_json, encoding="utf-8") as f:
            return json.load(f)["items"]

    url = (
        "https://wikimedia.org/api/rest_v1/metrics/"
        "pageviews/per-article/en.wikipedia.org/"
        f"all-access/user/{bai_viet}/daily/"
        f"{bat_dau}/{ket_thuc}"
    )

    headers = {"User-Agent": user_agent}

    try:
        response = requests.get(
            url, headers=headers, timeout=30
        )
        response.raise_for_status()

        data = response.json()

        if not data.get("items"):
            raise ValueError("Khong co du lieu")

        # Lưu phản hồi JSON gốc
        tep_json.write_bytes(response.content)

        return data["items"]

    except requests.exceptions.RequestException as loi:
        print("Loi thu thap:", loi)
        raise

    finally:
        time.sleep(1)