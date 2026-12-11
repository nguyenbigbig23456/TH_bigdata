import os

BASE = r"C:\TH_bigdata\21_NguyenChiNguyen\Buoi04"

SCHEMA = """dataset_raw = LOAD '$INPUT' USING PigStorage(',') AS (
    Year:chararray, Month:chararray, DayofMonth:chararray, DayOfWeek:chararray,
    DepTime:chararray, CRSDepTime:chararray, ArrTime:chararray, CRSArrTime:chararray,
    UniqueCarrier:chararray, FlightNum:chararray, TailNum:chararray,
    ActualElapsedTime:chararray, CRSElapsedTime:chararray, AirTime:chararray,
    ArrDelay:int, DepDelay:int, Origin:chararray, Dest:chararray, Distance:chararray,
    TaxiIn:chararray, TaxiOut:chararray, Cancelled:chararray, CancellationCode:chararray,
    Diverted:chararray, CarrierDelay:chararray, WeatherDelay:int, NASDelay:chararray,
    SecurityDelay:chararray, LateAircraftDelay:chararray
);
dataset = FILTER dataset_raw BY Year != 'Year';
valid = FILTER dataset BY (ArrDelay IS NOT NULL) AND (DepDelay IS NOT NULL);
"""

DEFAULT_PARAM = "%default INPUT '/dataexpo/{1987,1988,1989,1990,1991,1992,1993,1994,1995,1996}.csv'\n\n"

FILES = {
    # ==================== THƯ MỤC VÍ DỤ (Mục 4, 5, 6) ====================
    r"vidu\generate_dataexpo.py": """import os
import csv
import random

# Sinh bộ dữ liệu mẫu Data Expo 2009 chuẩn 29 cột cho 10 năm (1987-1996)
# Mỗi năm 20.000 dòng -> 200.000 dòng (đủ lớn để chạy phân tán nhanh trên Docker)
OUT_DIR = os.path.expanduser("~/Desktop")
os.makedirs(OUT_DIR, exist_ok=True)

HEADER = [
    "Year", "Month", "DayofMonth", "DayOfWeek", "DepTime", "CRSDepTime",
    "ArrTime", "CRSArrTime", "UniqueCarrier", "FlightNum", "TailNum",
    "ActualElapsedTime", "CRSElapsedTime", "AirTime", "ArrDelay", "DepDelay",
    "Origin", "Dest", "Distance", "TaxiIn", "TaxiOut", "Cancelled",
    "CancellationCode", "Diverted", "CarrierDelay", "WeatherDelay",
    "NASDelay", "SecurityDelay", "LateAircraftDelay"
]

CARRIERS = ["AA", "UA", "DL", "WN", "US", "NW", "CO", "TW", "HP", "AS", "PA", "EA"]
AIRPORTS = ["ORD", "ATL", "DFW", "LAX", "DEN", "SFO", "PHX", "LAS", "EWR", "BOS", "MIA", "SEA", "JFK", "MSP"]
CANCEL_CODES = ["A", "B", "C", "D"]
MONTH_DAYS = {1:31, 2:28, 3:31, 4:30, 5:31, 6:30, 7:31, 8:31, 9:30, 10:31, 11:30, 12:31}

random.seed(42)
ROWS_PER_YEAR = 20000

for year in range(1987, 1997):
    path = os.path.join(OUT_DIR, f"{year}.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(HEADER)
        for i in range(ROWS_PER_YEAR):
            month = random.randint(1, 12)
            day = random.randint(1, MONTH_DAYS[month])
            dow = random.randint(1, 7)
            carrier = random.choice(CARRIERS)
            origin = random.choice(AIRPORTS)
            dest = random.choice([a for a in AIRPORTS if a != origin])
            crs_h = random.randint(5, 22)
            crs_m = random.choice([0, 15, 30, 45])
            crs_dep = f"{crs_h:02d}{crs_m:02d}"
            dist = random.randint(150, 2600)

            # ~2.2% bị hủy, ~0.4% chuyển hướng
            r = random.random()
            if r < 0.022:
                cancelled = "1"
                diverted = "0"
                # Data Expo thực tế chỉ có CancellationCode ở vài năm (ở đây giả lập từ 1994-1996)
                ccode = random.choice(CANCEL_CODES) if year >= 1994 else "NA"
                arr_d, dep_d, dep_t, arr_t = "NA", "NA", "NA", "NA"
            elif r < 0.026:
                cancelled = "0"
                diverted = "1"
                ccode = "NA"
                dep_d = str(random.randint(-5, 60))
                arr_d = "NA"
                dep_t = crs_dep
                arr_t = "NA"
            else:
                cancelled = "0"
                diverted = "0"
                ccode = "NA"
                # Mùa đông (1, 12) và hè (6, 7) trễ nhiều hơn; tháng 9, 10 ít trễ hơn
                bias = 8 if month in (1, 12, 7) else (-2 if month in (9, 10) else 2)
                if crs_h >= 17:
                    bias += 6
                dep_val = int(random.gauss(bias, 22))
                arr_val = dep_val + int(random.gauss(0, 10))
                # Thêm vài chuyến trễ rất nặng để BT09 rõ ràng
                if random.random() < 0.0005:
                    arr_val = random.randint(300, 950)
                    dep_val = arr_val - random.randint(0, 30)
                dep_d = str(dep_val)
                arr_d = str(arr_val)
                dep_t = crs_dep
                arr_t = f"{(crs_h + 2) % 24:02d}{crs_m:02d}"

            w.writerow([
                year, month, day, dow, dep_t, crs_dep, arr_t, f"{(crs_h + 2) % 24:02d}{crs_m:02d}",
                carrier, random.randint(100, 9999), f"N{random.randint(100,999)}{carrier}",
                "120", "115", "95", arr_d, dep_d, origin, dest, dist,
                "5", "12", cancelled, ccode, diverted, "NA", "NA", "NA", "NA", "NA"
            ])
    print(f"Da tao {path} ({ROWS_PER_YEAR} dong)")
print("Hoan tat sinh 10 tep CSV (1987-1996)!")
""",

    r"vidu\carriers.csv": """Code,Description
AA,American Airlines Inc.
UA,United Air Lines Inc.
DL,Delta Air Lines Inc.
WN,Southwest Airlines Co.
US,US Airways Inc.
NW,Northwest Airlines Inc.
CO,Continental Air Lines Inc.
TW,Trans World Airways LLC
HP,America West Airlines Inc.
AS,Alaska Airlines Inc.
PA,Pan American World Airways
EA,Eastern Air Lines Inc.
""",

    r"vidu\buoi04_vidu.pig": DEFAULT_PARAM + SCHEMA + """
-- ===== BÀI 1 (Mục 5): Tổng thời gian trễ dương theo tháng =====
records = FOREACH dataset GENERATE (int)Month AS Month, ArrDelay, DepDelay;
grpd = GROUP records BY Month;
month_delay = FOREACH grpd {
    arr_pos = FILTER records BY ArrDelay > 0;
    dep_pos = FILTER records BY DepDelay > 0;
    GENERATE group AS Month,
             SUM(arr_pos.ArrDelay) AS ArrDelay,
             SUM(dep_pos.DepDelay) AS DepDelay;
};
month_sorted = ORDER month_delay BY Month ASC;
rmf /user/hadoopuser/bai1_month_delay;
STORE month_sorted INTO '/user/hadoopuser/bai1_month_delay' USING PigStorage(',');

-- ===== BÀI 2 (Mục 5): Tháng có tổng thời gian trễ lớn nhất (dùng valid) =====
rec = FOREACH valid GENERATE (int)Month AS Month, ArrDelay, DepDelay;
grp = GROUP rec BY Month;
totals = FOREACH grp {
    arr_pos = FILTER rec BY ArrDelay > 0;
    dep_pos = FILTER rec BY DepDelay > 0;
    GENERATE group AS Month,
             SUM(arr_pos.ArrDelay) AS SumArr,
             SUM(dep_pos.DepDelay) AS SumDep;
};
big_arr = ORDER totals BY SumArr DESC;
big_dep = ORDER totals BY SumDep DESC;
rmf /user/hadoopuser/bai2_max_arr;
rmf /user/hadoopuser/bai2_max_dep;
STORE big_arr INTO '/user/hadoopuser/bai2_max_arr' USING PigStorage(',');
STORE big_dep INTO '/user/hadoopuser/bai2_max_dep' USING PigStorage(',');

-- ===== BÀI 3 (Mục 5): 5 hãng bay có ArrDelay trung bình thấp nhất =====
car_raw = FOREACH valid GENERATE UniqueCarrier AS Carrier, ArrDelay;
car_grp = GROUP car_raw BY Carrier;
car_avg = FOREACH car_grp GENERATE group AS Carrier,
    ROUND_TO(AVG(car_raw.ArrDelay), 2) AS AvgArr,
    COUNT_STAR(car_raw) AS NFlights;
car_sorted = ORDER car_avg BY AvgArr ASC;
car_best5 = LIMIT car_sorted 5;
rmf /user/hadoopuser/bai3_best5_carrier;
STORE car_best5 INTO '/user/hadoopuser/bai3_best5_carrier' USING PigStorage(',');

-- ===== BÀI 4 (Mục 5): 10 sân bay xuất phát có tổng ArrDelay cao nhất =====
late = FILTER dataset BY ArrDelay IS NOT NULL AND ArrDelay > 0
       AND Origin IS NOT NULL AND Origin != '';
org_grp = GROUP late BY Origin;
org_tot = FOREACH org_grp GENERATE group AS Origin,
    SUM(late.ArrDelay) AS TotArrDelay,
    COUNT_STAR(late) AS NLate;
org_sorted = ORDER org_tot BY TotArrDelay DESC;
org_top10 = LIMIT org_sorted 10;
rmf /user/hadoopuser/bai4_top10_origin;
STORE org_top10 INTO '/user/hadoopuser/bai4_top10_origin' USING PigStorage(',');

-- ===== BÀI 5 (Mục 5): Tỷ lệ chuyến bay bị trễ theo tháng (bỏ chuyến hủy) =====
flights = FILTER dataset BY Cancelled != '1';
mo_raw = FOREACH flights GENERATE (int)Month AS M,
    (((ArrDelay IS NOT NULL AND ArrDelay > 0) OR
      (DepDelay IS NOT NULL AND DepDelay > 0)) ? 1 : 0) AS IsDelay;
mo_grp = GROUP mo_raw BY M;
mo_rate = FOREACH mo_grp GENERATE group AS Month,
    COUNT_STAR(mo_raw) AS NFlights,
    ROUND_TO(100.0 * SUM(mo_raw.IsDelay) / COUNT_STAR(mo_raw), 2) AS DelayPct;
mo_rate_sorted = ORDER mo_rate BY Month ASC;
rmf /user/hadoopuser/bai5_month_delay_rate;
STORE mo_rate_sorted INTO '/user/hadoopuser/bai5_month_delay_rate' USING PigStorage(',');
""",

    r"vidu\dem_theo_nam.pig": """-- Mục 6.1: Kịch bản có tham số YEAR
-- Chạy: pig -x mapreduce -param YEAR=1990 dem_theo_nam.pig
data = LOAD '/dataexpo/$YEAR.csv' USING PigStorage(',');
rows = FILTER data BY $0 != 'Year';
g = GROUP rows ALL;
n = FOREACH g GENERATE '$YEAR' AS year, COUNT_STAR(rows) AS n_flights;
DUMP n;
""",

    r"vidu\bai6_visualize.py": """import glob
import os
import pandas as pd
import matplotlib.pyplot as plt

# Bài 6 (Mục 5): Đọc kết quả Pig đã tải về và vẽ biểu đồ cho Bài 1, 3, 4, 5
def read_pig_dir(folder, cols):
    files = glob.glob(os.path.join(folder, "part*"))
    if not files:
        print(f"Khong tim thay file part* trong {folder}")
        return None
    df = pd.concat([pd.read_csv(f, header=None) for f in files], ignore_index=True)
    df.columns = cols
    return df

# 1. Biểu đồ đường: Tổng thời gian trễ theo tháng (Bài 1)
df1 = read_pig_dir("bai1_month_delay", ["Month", "ArrDelay", "DepDelay"])
if df1 is not None:
    df1 = df1.sort_values("Month")
    df1["ArrDelay"] = df1["ArrDelay"].astype(float) / 60.0
    df1["DepDelay"] = df1["DepDelay"].astype(float) / 60.0
    ax = df1.plot(x="Month", y=["ArrDelay", "DepDelay"], style="-o", figsize=(10, 4), xticks=range(1, 13))
    ax.set_title("Tổng thời gian trễ theo tháng (1987–1996)")
    ax.set_xlabel("Tháng")
    ax.set_ylabel("Tổng thời gian trễ (giờ)")
    ax.legend(["Trễ đến", "Trễ khởi hành"])
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig("chart_bai1_month_delay.png", dpi=150)
    plt.close()

# 2. Biểu đồ cột: Top 5 hãng có ArrDelay trung bình thấp nhất (Bài 3)
df3 = read_pig_dir("bai3_best5_carrier", ["Carrier", "AvgArr", "NFlights"])
if df3 is not None:
    ax = df3.plot(kind="bar", x="Carrier", y="AvgArr", figsize=(8, 4), legend=False, color="#2563EB")
    ax.set_title("Top 5 hãng hàng không có độ trễ đến trung bình thấp nhất")
    ax.set_xlabel("Mã hãng hàng không")
    ax.set_ylabel("Độ trễ trung bình (phút)")
    plt.xticks(rotation=0)
    plt.grid(axis="y", linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig("chart_bai3_best5_carrier.png", dpi=150)
    plt.close()

# 3. Biểu đồ cột ngang: Top 10 sân bay xuất phát tổng ArrDelay cao nhất (Bài 4)
df4 = read_pig_dir("bai4_top10_origin", ["Origin", "TotArrDelay", "NLate"])
if df4 is not None:
    df4["TotArrHours"] = df4["TotArrDelay"].astype(float) / 60.0
    df4 = df4.sort_values("TotArrHours", ascending=True)
    ax = df4.plot(kind="barh", x="Origin", y="TotArrHours", figsize=(9, 5), legend=False, color="#EA580C")
    ax.set_title("Top 10 sân bay xuất phát có tổng thời gian trễ đến cao nhất")
    ax.set_xlabel("Tổng thời gian trễ đến (giờ)")
    ax.set_ylabel("Sân bay xuất phát")
    plt.grid(axis="x", linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig("chart_bai4_top10_origin.png", dpi=150)
    plt.close()

# 4. Biểu đồ đường: Tỷ lệ chuyến bay bị trễ theo tháng (Bài 5)
df5 = read_pig_dir("bai5_month_delay_rate", ["Month", "NFlights", "DelayPct"])
if df5 is not None:
    df5 = df5.sort_values("Month")
    ax = df5.plot(x="Month", y="DelayPct", style="-s", figsize=(10, 4), xticks=range(1, 13), legend=False, color="#16A34A")
    ax.set_title("Tỷ lệ chuyến bay bị trễ theo tháng (1987–1996)")
    ax.set_xlabel("Tháng")
    ax.set_ylabel("Tỷ lệ chuyến trễ (%)")
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig("chart_bai5_month_delay_rate.png", dpi=150)
    plt.close()

print("Da ve xong cac bieu do Bai 6!")
""",

    # ==================== PHẦN I.A: BÀI TẬP CƠ BẢN (BT01 - BT10) ====================
    r"BT01\bt01_describe.pig": """-- Bài tập 1: Xem lược đồ và 10 bản ghi đầu tiên của 1987.csv (chế độ local)
%default INPUT '/home/hadoopuser/Desktop/1987.csv'
""" + SCHEMA + """
DESCRIBE dataset_raw;
sample_raw = LIMIT dataset_raw 10;
DUMP sample_raw;
sample_clean = LIMIT dataset 5;
DUMP sample_clean;
""",

    r"BT02\bt02_year_count.pig": DEFAULT_PARAM + SCHEMA + """
-- Bài tập 2: Số chuyến bay theo năm (1987-1996)
g_yr = GROUP dataset BY (int)Year;
yr_cnt = FOREACH g_yr GENERATE group AS Year, COUNT_STAR(dataset) AS NFlights;
yr_sorted = ORDER yr_cnt BY Year ASC;
rmf /user/hadoopuser/q_year_count;
STORE yr_sorted INTO '/user/hadoopuser/q_year_count' USING PigStorage(',');
DUMP yr_sorted;
""",

    r"BT03\bt03_cancelled_month.pig": DEFAULT_PARAM + SCHEMA + """
-- Bài tập 3: Số chuyến bị hủy (Cancelled == '1') theo tháng
canc = FILTER dataset BY Cancelled == '1';
g_mo = GROUP canc BY (int)Month;
mo_canc = FOREACH g_mo GENERATE group AS Month, COUNT_STAR(canc) AS NCancelled;
mo_sorted = ORDER mo_canc BY Month ASC;
DUMP mo_sorted;
""",

    r"BT04\bt04_top10_carrier.pig": DEFAULT_PARAM + SCHEMA + """
-- Bài tập 4: 10 hãng hàng không có nhiều chuyến bay nhất
g_car = GROUP dataset BY UniqueCarrier;
car_cnt = FOREACH g_car GENERATE group AS Carrier, COUNT_STAR(dataset) AS NFlights;
car_ord = ORDER car_cnt BY NFlights DESC;
top10_car = LIMIT car_ord 10;
DUMP top10_car;
""",

    r"BT05\bt05_top10_routes.pig": DEFAULT_PARAM + SCHEMA + """
-- Bài tập 5: 10 tuyến bay (Origin, Dest) có nhiều chuyến nhất
g_rt = GROUP dataset BY (Origin, Dest);
rt_cnt = FOREACH g_rt GENERATE FLATTEN(group) AS (Origin, Dest), COUNT_STAR(dataset) AS NFlights;
rt_ord = ORDER rt_cnt BY NFlights DESC;
top10_rt = LIMIT rt_ord 10;
DUMP top10_rt;
""",

    r"BT06\bt06_delay_dow.pig": DEFAULT_PARAM + SCHEMA + """
-- Bài tập 6: Độ trễ đến trung bình (ArrDelay) theo ngày trong tuần (DayOfWeek: 1=T2..7=CN)
arr_ok = FILTER dataset BY ArrDelay IS NOT NULL;
g_dow = GROUP arr_ok BY (int)DayOfWeek;
dow_avg = FOREACH g_dow GENERATE group AS DayOfWeek,
    ROUND_TO(AVG(arr_ok.ArrDelay), 2) AS AvgArrDelay,
    COUNT_STAR(arr_ok) AS NFlights;
dow_sorted = ORDER dow_avg BY DayOfWeek ASC;
DUMP dow_sorted;
""",

    r"BT07\bt07_top5_distance.pig": DEFAULT_PARAM + SCHEMA + """
-- Bài tập 7: Tổng quãng đường bay (Distance ép kiểu int) theo hãng, lấy Top 5
dist_ok = FOREACH dataset GENERATE UniqueCarrier AS Carrier, (int)Distance AS Dist;
dist_clean = FILTER dist_ok BY Dist IS NOT NULL AND Dist > 0;
g_car = GROUP dist_clean BY Carrier;
car_dist = FOREACH g_car GENERATE group AS Carrier, SUM(dist_clean.Dist) AS TotalDistance;
car_ord = ORDER car_dist BY TotalDistance DESC;
top5_dist = LIMIT car_ord 5;
DUMP top5_dist;
""",

    r"BT08\bt08_diverted_year.pig": DEFAULT_PARAM + SCHEMA + """
-- Bài tập 8: Số chuyến bay bị chuyển hướng (Diverted == '1') theo từng năm
div = FILTER dataset BY Diverted == '1';
g_yr = GROUP div BY (int)Year;
yr_div = FOREACH g_yr GENERATE group AS Year, COUNT_STAR(div) AS NDiverted;
yr_sorted = ORDER yr_div BY Year ASC;
DUMP yr_sorted;
""",

    r"BT09\bt09_top5_delay_flights.pig": DEFAULT_PARAM + SCHEMA + """
-- Bài tập 9: 5 chuyến bay có ArrDelay lớn nhất
arr_ok = FILTER dataset BY ArrDelay IS NOT NULL;
proj = FOREACH arr_ok GENERATE Year, Month, DayofMonth, UniqueCarrier, Origin, Dest, ArrDelay;
ord = ORDER proj BY ArrDelay DESC;
top5 = LIMIT ord 5;
DUMP top5;
""",

    r"BT10\bt10_store_explain.pig": DEFAULT_PARAM + SCHEMA + """
-- Bài tập 10: Lưu kết quả Bài tập 4 lên HDFS và xem EXPLAIN
g_car = GROUP dataset BY UniqueCarrier;
car_cnt = FOREACH g_car GENERATE group AS Carrier, COUNT_STAR(dataset) AS NFlights;
car_ord = ORDER car_cnt BY NFlights DESC;
top10_car = LIMIT car_ord 10;
EXPLAIN top10_car;
rmf /user/hadoopuser/bt10_top10_carrier;
STORE top10_car INTO '/user/hadoopuser/bt10_top10_carrier' USING PigStorage(',');
""",

    # ==================== PHẦN I.B: BÀI TẬP NÂNG CAO (BT11 - BT15) ====================
    r"BT11\bt11_cancel_rate_carrier.pig": DEFAULT_PARAM + SCHEMA + """
-- Bài tập 11: Tỷ lệ hủy chuyến theo hãng (chỉ xét hãng >= 10.000 chuyến)
g_car = GROUP dataset BY UniqueCarrier;
stats = FOREACH g_car {
    canc = FILTER dataset BY Cancelled == '1';
    GENERATE group AS Carrier,
             COUNT_STAR(dataset) AS TotalFlights,
             COUNT_STAR(canc) AS CancelledFlights,
             ROUND_TO(100.0 * COUNT_STAR(canc) / COUNT_STAR(dataset), 2) AS CancelRatePct;
};
big_car = FILTER stats BY TotalFlights >= 10000;
ord = ORDER big_car BY CancelRatePct DESC;
DUMP ord;
""",

    r"BT12\bt12_cancel_reason.pig": DEFAULT_PARAM + SCHEMA + """
-- Bài tập 12: Kiểm tra năm có CancellationCode và phân bố nguyên nhân (A, B, C, D)
has_code = FILTER dataset BY CancellationCode IS NOT NULL
           AND CancellationCode != '' AND CancellationCode != 'NA';

g_yr = GROUP has_code BY (int)Year;
yr_cnt = FOREACH g_yr GENERATE group AS Year, COUNT_STAR(has_code) AS NWithCode;
yr_ord = ORDER yr_cnt BY Year ASC;
DUMP yr_ord;

g_yr_code = GROUP has_code BY ((int)Year, CancellationCode);
dist = FOREACH g_yr_code GENERATE FLATTEN(group) AS (Year, ReasonCode), COUNT_STAR(has_code) AS NFlights;
dist_ord = ORDER dist BY Year ASC, ReasonCode ASC;
DUMP dist_ord;
""",

    r"BT13\bt13_join_carriers.pig": DEFAULT_PARAM + "%default CARRIERS '/dataexpo/carriers.csv'\n\n" + SCHEMA + """
-- Bài tập 13: Ghép Top 5 hãng trễ thấp nhất với danh mục carriers.csv bằng JOIN
car_raw = FOREACH valid GENERATE UniqueCarrier AS Carrier, ArrDelay;
car_grp = GROUP car_raw BY Carrier;
car_avg = FOREACH car_grp GENERATE group AS Carrier,
    ROUND_TO(AVG(car_raw.ArrDelay), 2) AS AvgArr,
    COUNT_STAR(car_raw) AS NFlights;
car_sorted = ORDER car_avg BY AvgArr ASC;
car_best5 = LIMIT car_sorted 5;

carriers_raw = LOAD '$CARRIERS' USING PigStorage(',') AS (Code:chararray, Description:chararray);
carriers = FILTER carriers_raw BY Code != 'Code';

joined = JOIN car_best5 BY Carrier, carriers BY Code;
res = FOREACH joined GENERATE car_best5::Carrier AS Code,
    carriers::Description AS CarrierName,
    car_best5::AvgArr AS AvgArrDelay,
    car_best5::NFlights AS NFlights;
res_ord = ORDER res BY AvgArrDelay ASC;
DUMP res_ord;
""",

    r"BT14\bt14_delay_levels.pig": DEFAULT_PARAM + SCHEMA + """
-- Bài tập 14: Phân loại mức độ trễ (DungGio / TreNhe / TreNang) theo từng hãng
arr_ok = FILTER dataset BY ArrDelay IS NOT NULL;
leveled = FOREACH arr_ok GENERATE UniqueCarrier AS Carrier,
    (ArrDelay <= 0 ? 'DungGio' : (ArrDelay <= 15 ? 'TreNhe' : 'TreNang')) AS Level;

g_car = GROUP leveled BY Carrier;
res = FOREACH g_car {
    dg = FILTER leveled BY Level == 'DungGio';
    tn = FILTER leveled BY Level == 'TreNhe';
    tng = FILTER leveled BY Level == 'TreNang';
    GENERATE group AS Carrier,
             COUNT_STAR(leveled) AS Total,
             COUNT_STAR(dg) AS NDungGio,
             ROUND_TO(100.0 * COUNT_STAR(dg) / COUNT_STAR(leveled), 2) AS PctDungGio,
             COUNT_STAR(tn) AS NTreNhe,
             ROUND_TO(100.0 * COUNT_STAR(tn) / COUNT_STAR(leveled), 2) AS PctTreNhe,
             COUNT_STAR(tng) AS NTreNang,
             ROUND_TO(100.0 * COUNT_STAR(tng) / COUNT_STAR(leveled), 2) AS PctTreNang;
};
res_ord = ORDER res BY Carrier ASC;
rmf /user/hadoopuser/bt14_delay_levels;
STORE res_ord INTO '/user/hadoopuser/bt14_delay_levels' USING PigStorage(',');
DUMP res_ord;
""",

    r"BT15\bt15_benchmark.sh": """#!/usr/bin/env bash
# Bài tập 15: Đánh giá hiệu năng Pig (local 1 năm, mapreduce 1 năm, mapreduce 10 năm, default_parallel 4)
echo "=== (a) pig -x local tren du lieu 1 nam (1987.csv) ==="
t1=$(date +%s.%N)
pig -x local -param INPUT=/home/hadoopuser/Desktop/1987.csv ~/buoi04_pig/bt15_query.pig >/dev/null 2>&1
t2=$(date +%s.%N)
python3 -c "print(f'--> (a) local 1 nam: {float($t2)-float($t1):.2f} giay')"

echo "=== (b) pig -x mapreduce tren du lieu 1 nam ==="
t1=$(date +%s.%N)
pig -x mapreduce -param INPUT=/dataexpo/1987.csv ~/buoi04_pig/bt15_query.pig >/dev/null 2>&1
t2=$(date +%s.%N)
python3 -c "print(f'--> (b) mapreduce 1 nam: {float($t2)-float($t1):.2f} giay')"

echo "=== (c) pig -x mapreduce tren du lieu 10 nam (mac dinh) ==="
t1=$(date +%s.%N)
pig -x mapreduce ~/buoi04_pig/bt15_query.pig >/dev/null 2>&1
t2=$(date +%s.%N)
python3 -c "print(f'--> (c) mapreduce 10 nam (mac dinh): {float($t2)-float($t1):.2f} giay')"

echo "=== (d) pig -x mapreduce tren du lieu 10 nam (SET default_parallel 4) ==="
t1=$(date +%s.%N)
pig -x mapreduce -param PARALLEL=4 ~/buoi04_pig/bt15_query_p4.pig >/dev/null 2>&1
t2=$(date +%s.%N)
python3 -c "print(f'--> (d) mapreduce 10 nam (default_parallel 4): {float($t2)-float($t1):.2f} giay')"
""",

    r"BT15\bt15_query.pig": DEFAULT_PARAM + SCHEMA + """
car_raw = FOREACH valid GENERATE UniqueCarrier AS Carrier, ArrDelay;
car_grp = GROUP car_raw BY Carrier;
car_avg = FOREACH car_grp GENERATE group AS Carrier, ROUND_TO(AVG(car_raw.ArrDelay), 2) AS AvgArr, COUNT_STAR(car_raw) AS NFlights;
car_sorted = ORDER car_avg BY AvgArr ASC;
car_best5 = LIMIT car_sorted 5;
DUMP car_best5;
""",

    r"BT15\bt15_query_p4.pig": "SET default_parallel 4;\n" + DEFAULT_PARAM + SCHEMA + """
car_raw = FOREACH valid GENERATE UniqueCarrier AS Carrier, ArrDelay;
car_grp = GROUP car_raw BY Carrier;
car_avg = FOREACH car_grp GENERATE group AS Carrier, ROUND_TO(AVG(car_raw.ArrDelay), 2) AS AvgArr, COUNT_STAR(car_raw) AS NFlights;
car_sorted = ORDER car_avg BY AvgArr ASC;
car_best5 = LIMIT car_sorted 5;
DUMP car_best5;
""",

    # ==================== PHẦN II: BÀI TẬP VỀ NHÀ (BT16 - BT25) ====================
    r"BT16\bt16_delay_year.pig": DEFAULT_PARAM + SCHEMA + """
-- Bài tập 16: Tổng thời gian trễ đến (ArrDelay > 0) theo năm (1987-1996)
pos = FILTER dataset BY ArrDelay IS NOT NULL AND ArrDelay > 0;
g_yr = GROUP pos BY (int)Year;
yr_del = FOREACH g_yr GENERATE group AS Year, SUM(pos.ArrDelay) AS TotalArrDelayMin;
yr_ord = ORDER yr_del BY Year ASC;
rmf /user/hadoopuser/bt16_delay_year;
STORE yr_ord INTO '/user/hadoopuser/bt16_delay_year' USING PigStorage(',');
DUMP yr_ord;
""",

    r"BT17\bt17_cancel_rate_month.pig": DEFAULT_PARAM + SCHEMA + """
-- Bài tập 17: Tỷ lệ hủy chuyến theo 12 tháng
g_mo = GROUP dataset BY (int)Month;
mo_canc = FOREACH g_mo {
    c = FILTER dataset BY Cancelled == '1';
    GENERATE group AS Month,
             COUNT_STAR(dataset) AS TotalFlights,
             COUNT_STAR(c) AS CancelledFlights,
             ROUND_TO(100.0 * COUNT_STAR(c) / COUNT_STAR(dataset), 2) AS CancelRatePct;
};
mo_ord = ORDER mo_canc BY Month ASC;
rmf /user/hadoopuser/bt17_cancel_rate_month;
STORE mo_ord INTO '/user/hadoopuser/bt17_cancel_rate_month' USING PigStorage(',');
DUMP mo_ord;
""",

    r"BT18\bt18_top10_dest.pig": DEFAULT_PARAM + SCHEMA + """
-- Bài tập 18: 10 sân bay đến (Dest) có nhiều chuyến hạ cánh nhất
g_dst = GROUP dataset BY Dest;
dst_cnt = FOREACH g_dst GENERATE group AS Dest, COUNT_STAR(dataset) AS NFlights;
dst_ord = ORDER dst_cnt BY NFlights DESC;
top10_dst = LIMIT dst_ord 10;
rmf /user/hadoopuser/bt18_top10_dest;
STORE top10_dst INTO '/user/hadoopuser/bt18_top10_dest' USING PigStorage(',');
DUMP top10_dst;
""",

    r"BT19\bt19_delay_by_hour.pig": DEFAULT_PARAM + SCHEMA + """
-- Bài tập 19: Độ trễ khởi hành trung bình (DepDelay) theo giờ dự kiến (0-23)
dep_ok = FILTER dataset BY DepDelay IS NOT NULL AND CRSDepTime IS NOT NULL AND CRSDepTime != 'NA';
with_hr = FOREACH dep_ok GENERATE ((int)CRSDepTime / 100) AS Hour, DepDelay;
valid_hr = FILTER with_hr BY Hour >= 0 AND Hour <= 23;
g_hr = GROUP valid_hr BY Hour;
hr_avg = FOREACH g_hr GENERATE group AS Hour,
    ROUND_TO(AVG(valid_hr.DepDelay), 2) AS AvgDepDelay,
    COUNT_STAR(valid_hr) AS NFlights;
hr_ord = ORDER hr_avg BY Hour ASC;
rmf /user/hadoopuser/bt19_delay_by_hour;
STORE hr_ord INTO '/user/hadoopuser/bt19_delay_by_hour' USING PigStorage(',');
DUMP hr_ord;
""",

    r"BT20\bt20_pig_vs_sql.txt": """BÀI TẬP 20: ĐỐI CHIẾU PIG LATIN VÀ SQL (5 TRUY VẤN)
1. Lọc chuyến bay bị hủy:
   - Pig: canc = FILTER dataset BY Cancelled == '1';
   - SQL: SELECT * FROM flights WHERE Cancelled = '1';
2. Đếm số chuyến bay theo hãng:
   - Pig: g = GROUP dataset BY UniqueCarrier; res = FOREACH g GENERATE group, COUNT_STAR(dataset);
   - SQL: SELECT UniqueCarrier, COUNT(*) FROM flights GROUP BY UniqueCarrier;
3. Tính độ trễ trung bình theo ngày trong tuần:
   - Pig: g = GROUP valid BY DayOfWeek; res = FOREACH g GENERATE group, AVG(valid.ArrDelay);
   - SQL: SELECT DayOfWeek, AVG(ArrDelay) FROM flights WHERE ArrDelay IS NOT NULL GROUP BY DayOfWeek;
4. Top 10 sân bay đến đông nhất:
   - Pig: ord = ORDER dst_cnt BY NFlights DESC; top10 = LIMIT ord 10;
   - SQL: SELECT Dest, COUNT(*) AS n FROM flights GROUP BY Dest ORDER BY n DESC LIMIT 10;
5. Ghép bảng hãng bay với danh mục carriers:
   - Pig: j = JOIN car_best5 BY Carrier, carriers BY Code;
   - SQL: SELECT * FROM car_best5 JOIN carriers ON car_best5.Carrier = carriers.Code;
""",

    r"BT21\bt21_worst_origin_per_carrier.pig": DEFAULT_PARAM + SCHEMA + """
-- Bài tập 21: Sân bay xuất phát (Origin) có ArrDelay trung bình cao nhất của mỗi hãng
arr_ok = FILTER dataset BY ArrDelay IS NOT NULL;
g_co = GROUP arr_ok BY (UniqueCarrier, Origin);
co_avg = FOREACH g_co GENERATE FLATTEN(group) AS (Carrier, Origin),
    ROUND_TO(AVG(arr_ok.ArrDelay), 2) AS AvgArrDelay,
    COUNT_STAR(arr_ok) AS NFlights;

g_car = GROUP co_avg BY Carrier;
worst = FOREACH g_car {
    sorted = ORDER co_avg BY AvgArrDelay DESC;
    top1 = LIMIT sorted 1;
    GENERATE FLATTEN(top1);
};
worst_ord = ORDER worst BY AvgArrDelay DESC;
DUMP worst_ord;
""",

    r"BT22\bt22_late15_trend.pig": DEFAULT_PARAM + SCHEMA + """
-- Bài tập 22: Tỷ lệ chuyến bay có ArrDelay > 15 phút theo năm (1987-1996)
-- Quy ước: Loại chuyến hủy (Cancelled == '1') và bản ghi thiếu ArrDelay (IS NULL) khỏi mẫu số
analyzed = FILTER dataset BY Cancelled != '1' AND ArrDelay IS NOT NULL;
flagged = FOREACH analyzed GENERATE (int)Year AS Year, (ArrDelay > 15 ? 1 : 0) AS IsLate15;
g_yr = GROUP flagged BY Year;
trend = FOREACH g_yr GENERATE group AS Year,
    COUNT_STAR(flagged) AS AnalyzedFlights,
    SUM(flagged.IsLate15) AS Late15Flights,
    ROUND_TO(100.0 * SUM(flagged.IsLate15) / COUNT_STAR(flagged), 2) AS Late15Pct;
trend_ord = ORDER trend BY Year ASC;
rmf /user/hadoopuser/bt22_late15_trend;
STORE trend_ord INTO '/user/hadoopuser/bt22_late15_trend' USING PigStorage(',');
DUMP trend_ord;
""",

    r"BT23\bt23_data_quality.pig": DEFAULT_PARAM + SCHEMA + """
-- Bài tập 23: Đánh giá chất lượng dữ liệu (tỷ lệ thiếu ArrDelay hoặc DepDelay theo năm)
-- và so sánh 2 cách xử lý (loại bỏ null vs thay null bằng 0) cho ArrDelay trung bình
q = FOREACH dataset GENERATE (int)Year AS Year,
    ((ArrDelay IS NULL OR DepDelay IS NULL) ? 1 : 0) AS IsMissing,
    ArrDelay,
    (ArrDelay IS NULL ? 0 : ArrDelay) AS ArrDelayZero;
g_yr = GROUP q BY Year;
report = FOREACH g_yr GENERATE group AS Year,
    COUNT_STAR(q) AS TotalRows,
    SUM(q.IsMissing) AS MissingRows,
    ROUND_TO(100.0 * SUM(q.IsMissing) / COUNT_STAR(q), 2) AS MissingPct,
    ROUND_TO(AVG(q.ArrDelay), 2) AS AvgDropNull,
    ROUND_TO(AVG(q.ArrDelayZero), 2) AS AvgFillZero;
report_ord = ORDER report BY Year ASC;
DUMP report_ord;
""",

    r"BT24\bt24_daily_flights.pig": DEFAULT_PARAM + SCHEMA + """
-- Bài tập 24: Tạo trường ngày yyyy-mm-dd, tìm Top 10 ngày đông nhất và 10 ngày ít nhất
with_date = FOREACH dataset GENERATE
    CONCAT(CONCAT(Year, '-'),
           CONCAT(((int)Month < 10 ? CONCAT('0', Month) : Month),
                  CONCAT('-', ((int)DayofMonth < 10 ? CONCAT('0', DayofMonth) : DayofMonth)))) AS FlightDate;
g_day = GROUP with_date BY FlightDate;
day_cnt = FOREACH g_day GENERATE group AS FlightDate, COUNT_STAR(with_date) AS NFlights;

top10_busiest = LIMIT (ORDER day_cnt BY NFlights DESC) 10;
top10_quietest = LIMIT (ORDER day_cnt BY NFlights ASC) 10;
DUMP top10_busiest;
DUMP top10_quietest;
""",

    r"BT25\bt25_pyspark_compare.py": """import time
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

# Bài tập 25: Viết lại Bài 3 (5 hãng có ArrDelay trung bình thấp nhất) bằng PySpark DataFrame
spark = SparkSession.builder.appName("BT25_ComparePigVsSpark").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

t0 = time.time()
df = spark.read.csv(
    "hdfs:///dataexpo/{1987,1988,1989,1990,1991,1992,1993,1994,1995,1996}.csv",
    header=True,
    nullValue="NA"
)
valid = df.select(
    F.col("UniqueCarrier").alias("Carrier"),
    F.col("ArrDelay").cast("int").alias("ArrDelay"),
    F.col("DepDelay").cast("int").alias("DepDelay")
).filter(F.col("ArrDelay").isNotNull() & F.col("DepDelay").isNotNull())

best5 = (
    valid.groupBy("Carrier")
         .agg(
             F.round(F.avg("ArrDelay"), 2).alias("AvgArr"),
             F.count("*").alias("NFlights")
         )
         .orderBy(F.asc("AvgArr"))
         .limit(5)
)
best5.show()
print(f"--> Thời gian chạy PySpark DataFrame: {time.time() - t0:.2f} giây")
spark.stop()
"""
}

for rel, content in FILES.items():
    full = os.path.join(BASE, rel)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    print(f"OK ({len(content):>4} bytes): {rel}")
