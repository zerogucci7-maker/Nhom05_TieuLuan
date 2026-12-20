import requests
import json
import time
import hashlib
import numpy as np
import pandas as pd
from pathlib import Path


def lay_luot_xem_wikimedia(bai_viet, bat_dau, ket_thuc,
                          user_agent, tep_json):
    """
    Thu thập lượt xem bài viết từ Wikimedia API
    và lưu dữ liệu JSON gốc.

    Người phụ trách: Diễm My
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


def lam_sach_su_kien(df_tho, nguong_gia_toi_da=500.0,
                     salt="nhom05_ctcsdl_2026"):
    """
    Làm sạch dữ liệu sự kiện Cosmetics Shop (kiểu dữ liệu, trùng lặp,
    giá không hợp lệ/ngoại lai, giá trị thiếu), ẩn danh hóa user_id
    và user_session bằng SHA-256, trả về (df_sach, nhat_ky_df).

    Người phụ trách: Thanh Phương
    """
    nhat_ky = []
    df = df_tho.copy()

    def ghi_log(buoc, truoc, sau, ghi_chu):
        nhat_ky.append({
            "Buoc_xu_ly": buoc,
            "So_dong_truoc": int(truoc),
            "So_dong_sau": int(sau),
            "Chenh_lech": int(sau - truoc),
            "Ghi_chu": ghi_chu,
        })

    ghi_log(
        "0. Du lieu tho ban dau",
        len(df), len(df),
        "Gop du lieu thang 01-02/2020"
    )

    # 1. Chuẩn hóa kiểu dữ liệu & xóa thiếu trường khóa
    n0 = len(df)
    df["event_time"] = pd.to_datetime(
        df["event_time"], utc=True, errors="coerce"
    )
    df["price"] = pd.to_numeric(df["price"], errors="coerce")

    df = df.dropna(subset=[
        "event_time", "event_type", "product_id",
        "user_id", "price"
    ])

    ghi_log(
        "1. Chuan hoa kieu & xoa thieu khoa",
        n0, len(df),
        "Ep kieu event_time (UTC), price"
    )

    # 2. Xóa bản ghi trùng lặp
    n0 = len(df)
    df = df.drop_duplicates()

    ghi_log(
        "2. Xoa ban ghi trung lap",
        n0, len(df),
        "Loai bo dong trung y het"
    )

    # 3. Lọc giá <= 0 và ngoại lai vượt ngưỡng
    n0 = len(df)

    df = df[
        (df["price"] > 0)
        & (df["price"] <= nguong_gia_toi_da)
    ].copy()

    ghi_log(
        "3. Loc gia & ngoai lai",
        n0, len(df),
        f"Giu 0 < price <= {nguong_gia_toi_da}"
    )

    # 4. Điền thiếu thuộc tính phân loại
    n0 = len(df)

    thieu_cat = int(df["category_code"].isna().sum())
    thieu_brand = int(df["brand"].isna().sum())

    df["category_code"] = (
        df["category_code"]
        .fillna("unknown")
        .astype(str)
        .str.strip()
        .str.lower()
    )

    df["brand"] = (
        df["brand"]
        .fillna("unknown")
        .astype(str)
        .str.strip()
        .str.lower()
    )

    df["event_type"] = (
        df["event_type"]
        .astype(str)
        .str.strip()
        .str.lower()
    )

    ghi_log(
        "4. Dien thieu phan loai",
        n0, len(df),
        f"Dien 'unknown' (cat: {thieu_cat:,}, brand: {thieu_brand:,})"
    )

    # 5. Ẩn danh hóa user_id và user_session bằng SHA-256
    # Giữ nguyên NaN
    n0 = len(df)

    for col in ["user_id", "user_session"]:
        uniq = df[col].dropna().unique()

        mapping = {
            v: hashlib.sha256(
                f"{salt}_{v}".encode("utf-8")
            ).hexdigest()[:16]
            for v in uniq
        }

        df[col] = df[col].map(mapping)

    ghi_log(
        "5. An danh hoa dinh danh",
        n0, len(df),
        "Bam SHA-256 user_id & user_session"
    )

    return df, pd.DataFrame(nhat_ky)


def tao_bang_phien(df_sach, moc_su_kien=2):
    """
    Tổng hợp dữ liệu theo phiên truy cập (user_session), đồng thời tách
    biến hành vi ban đầu (trong moc_su_kien đầu tiên) và nhãn mua hàng
    sau mốc (mua_sau_moc) để tránh rò rỉ dữ liệu cho mô hình phân lớp.

    Người phụ trách: Thanh Phương
    """
    df_p = (
        df_sach.dropna(subset=["user_session"])
        .sort_values(["user_session", "event_time"])
        .copy()
    )

    thu_tu = df_p.groupby("user_session").cumcount() + 1
    truoc_moc = thu_tu <= moc_su_kien

    df_p["view_dau"] = (
        (df_p["event_type"] == "view") & truoc_moc
    ).astype("uint8")

    df_p["cart_dau"] = (
        (df_p["event_type"] == "cart") & truoc_moc
    ).astype("uint8")

    df_p["remove_dau"] = (
        (df_p["event_type"] == "remove_from_cart") & truoc_moc
    ).astype("uint8")

    df_p["gia_dau"] = np.where(
        truoc_moc, df_p["price"], np.nan
    )

    df_p["mua_sau"] = (
        (df_p["event_type"] == "purchase") & (~truoc_moc)
    ).astype("uint8")

    bang_phien = (
        df_p.groupby("user_session", as_index=False)
        .agg(
            user_id=("user_id", "first"),
            ngay_utc=("ngay_utc", "first"),
            gio_bat_dau=("gio_trong_ngay", "first"),
            la_cuoi_tuan=("la_cuoi_tuan", "first"),
            danh_muc_chinh_dau=("danh_muc_chinh", "first"),
            thoi_diem_dau=("event_time", "min"),
            thoi_diem_cuoi=("event_time", "max"),
            tong_su_kien=("event_type", "count"),
            so_view=("is_view", "sum"),
            so_cart=("is_cart", "sum"),
            so_remove=("is_remove", "sum"),
            so_purchase=("is_purchase", "sum"),
            so_san_pham_duy_nhat=("product_id", "nunique"),
            gia_trung_binh_phien=("price", "mean"),
            doanh_thu_phien=("doanh_thu", "sum"),
            view_truoc_moc=("view_dau", "sum"),
            cart_truoc_moc=("cart_dau", "sum"),
            remove_truoc_moc=("remove_dau", "sum"),
            gia_tb_truoc_moc=("gia_dau", "mean"),
            tong_mua_sau_moc=("mua_sau", "sum"),
        )
    )

    bang_phien["thoi_luong_giay"] = (
        bang_phien["thoi_diem_cuoi"]
        - bang_phien["thoi_diem_dau"]
    ).dt.total_seconds().clip(lower=0)

    bang_phien["co_mua_hang"] = (
        bang_phien["so_purchase"] > 0
    ).astype("uint8")

    bang_phien["mua_sau_moc"] = (
        bang_phien["tong_mua_sau_moc"] > 0
    ).astype("uint8")

    return bang_phien.drop(columns=[
        "thoi_diem_dau",
        "thoi_diem_cuoi",
        "tong_mua_sau_moc"
    ])


def danh_gia_phan_lop(model, X_test, y_test):
    """
    Danh gia mo hinh phan lop tren tap Test.

    Nguoi phu trach: Diem My
    """
    from sklearn.metrics import (
        accuracy_score,
        precision_score,
        recall_score,
        f1_score,
        roc_auc_score,
        average_precision_score
    )

    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]

    return {
        "Accuracy": accuracy_score(y_test, y_pred),
        "Precision": precision_score(y_test, y_pred, zero_division=0),
        "Recall": recall_score(y_test, y_pred, zero_division=0),
        "F1-score": f1_score(y_test, y_pred, zero_division=0),
        "ROC-AUC": roc_auc_score(y_test, y_prob),
        "AP": average_precision_score(y_test, y_prob)
    }
"""
    Hàm dùng trong EDA và dashboard
    Nguoi phu trach: Dang Khoi
    AI ho tro: ChatGPT
    """
def canvas(title):
    """Tạo và trả về trục Matplotlib với tiêu đề và định dạng chung của EDA."""
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(10, 4.6), layout="constrained")
    ax.set_title(title, loc="left", pad=18, weight="bold", fontsize=15, color="#183655")
    ax.grid(axis="y", color="#DFE7ED", lw=0.8)
    ax.set_axisbelow(True)
    return ax


def pct(x):
    """Định dạng tỷ lệ dạng thập phân thành chuỗi phần trăm, ví dụ 0.9202 thành 92,02%."""
    return f"{x:.2%}".replace(".", ",")


def loc_phien_du_dieu_kien(df):
    """Trả về bản sao các phiên có đủ hai sự kiện xem, thêm hoặc xóa giỏ trước mốc Q2.

    Mỗi dòng là một phiên. Loại phiên thiếu số đếm ở bất kỳ hành vi nào.
    """
    cot = ["view_truoc_moc", "cart_truoc_moc", "remove_truoc_moc"]
    tong = df[cot].sum(axis=1, skipna=False)
    return df.loc[tong.eq(2)].copy()


def phan_nhom_tan_suat(so_phien):
    """Phân nhóm Series số phiên cho Q3, trả về Series phân loại có thứ tự.

    Các nhóm gồm 1, 2–3, 4–9 và từ 10 phiên. Số phiên thiếu hoặc không dương
    không được gán nhóm.
    """
    import pandas as pd

    labels = ["1 phiên", "2–3 phiên", "4–9 phiên", "Từ 10 phiên"]
    return pd.cut(so_phien, bins=[0, 1, 3, 9, float("inf")], labels=labels)
