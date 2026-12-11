import os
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
