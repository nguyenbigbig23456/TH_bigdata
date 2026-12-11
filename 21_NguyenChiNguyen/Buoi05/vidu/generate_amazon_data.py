import csv
import os
import random

# Sinh bộ dữ liệu Amazon Electronics Metadata mô phỏng sát thực tế (20.000 dòng, 4 cột)
# Có phân bố lớp mất cân bằng, thương hiệu hiếm (để test handleInvalid='keep'), ~3% giá trị khuyết và vài outlier giá
OUT_CSV = r"C:\TH_bigdata\21_NguyenChiNguyen\Buoi05\vidu\amazon_metadata.csv"

random.seed(42)

# (category, weight, price_mean, price_std, rank_mean, preferred_brands)
CATEGORIES = [
    ("Accessories & Supplies", 32, 18.5, 11.0, 25000, ["Anker", "Belkin", "AmazonBasics", "SanDisk", "UGREEN", "CableMatters", "Sony", "Samsung"]),
    ("Computers & Accessories", 22, 185.0, 140.0, 40000, ["Logitech", "Dell", "HP", "Lenovo", "ASUS", "SanDisk", "Samsung", "Apple", "TP-Link"]),
    ("Camera & Photo", 14, 240.0, 190.0, 55000, ["Canon", "Nikon", "Sony", "Fujifilm", "GoPro", "Manfrotto", "SanDisk"]),
    ("Headphones", 10, 79.0, 65.0, 32000, ["Sony", "Bose", "JBL", "Sennheiser", "Audio-Technica", "Apple", "Beats", "Anker"]),
    ("Home Audio", 7, 165.0, 120.0, 65000, ["Bose", "JBL", "Yamaha", "Sonos", "Sony", "PolkAudio", "Klipsch"]),
    ("Portable Audio & Video", 5, 58.0, 40.0, 75000, ["Sony", "JBL", "Apple", "SanDisk", "Philips", "Panasonic"]),
    ("Car Electronics", 4, 92.0, 60.0, 82000, ["Pioneer", "Kenwood", "JVC", "Alpine", "Garmin", "BossAudio"]),
    ("GPS & Navigation", 3, 145.0, 75.0, 90000, ["Garmin", "TomTom", "Magellan", "RandMcNally"]),
    ("Wearable Technology", 2, 175.0, 95.0, 48000, ["Fitbit", "Garmin", "Apple", "Samsung", "Fossil"]),
    ("eBook Readers", 1, 130.0, 45.0, 95000, ["Amazon", "Kobo", "BarnesNoble", "Sony"]),
]

RARE_BRANDS = [f"RareBrand_{i:02d}" for i in range(1, 26)]
ALL_BRANDS = sorted({b for c in CATEGORIES for b in c[5]})

weights = [c[1] for c in CATEGORIES]
N = 20000

with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["price", "salesRank", "brand", "categories"])
    for idx in range(N):
        cat_info = random.choices(CATEGORIES, weights=weights, k=1)[0]
        cat, _, p_mean, p_std, r_mean, pref_brands = cat_info

        # 80% chọn thương hiệu đặc trưng của danh mục, 19% chọn ngẫu nhiên, 1% thương hiệu cực hiếm
        rb = random.random()
        if rb < 0.80:
            brand = random.choice(pref_brands)
        elif rb < 0.99:
            brand = random.choice(ALL_BRANDS)
        else:
            brand = random.choice(RARE_BRANDS)

        price = max(1.99, round(random.gauss(p_mean, p_std), 2))
        sales_rank = max(1, int(abs(random.gauss(r_mean, r_mean * 0.55))))

        # Thêm vài giá trị bất thường (outlier) để BT02 nhận xét
        if idx in (100, 5000):
            price = 0.0
        elif idx in (250, 9000):
            price = 9999.99

        # Tạo ~3% giá trị khuyết (trống) ở price / salesRank / brand để BT01 và BT22 có số liệu thực
        rm = random.random()
        if rm < 0.014:
            price_str = ""
        else:
            price_str = f"{price:.2f}"

        if 0.014 <= rm < 0.025:
            rank_str = ""
        else:
            rank_str = str(sales_rank)

        if 0.025 <= rm < 0.030:
            brand = ""

        w.writerow([price_str, rank_str, brand, cat])

print(f"Da tao {OUT_CSV} ({N} dong) thanh cong!")
