# prepare_amazon.py – Chuyển metadata Amazon (JSON lines nén .json.gz) sang CSV phẳng
# Cách dùng: python3 prepare_amazon.py meta_Electronics.json.gz amazon_metadata.csv
import ast
import csv
import gzip
import json
import re
import sys

def parse(line):
    try:
        return json.loads(line)
    except json.JSONDecodeError:
        return ast.literal_eval(line)

def to_number(x):
    if x is None or x == "":
        return None
    m = re.search(r"\d+(\.\d+)?", str(x).replace(",", ""))
    return float(m.group()) if m else None

def main():
    src, dst = sys.argv[1], sys.argv[2]
    kept = total = 0
    with gzip.open(src, "rt", encoding="utf-8") as f, open(dst, "w", newline="", encoding="utf-8") as g:
        w = csv.writer(g)
        w.writerow(["price", "salesRank", "brand", "categories"])
        for line in f:
            total += 1
            d = parse(line)
            price = to_number(d.get("price"))
            rank = d.get("salesRank") or d.get("rank")
            if isinstance(rank, dict):
                rank = next(iter(rank.values()), None)
            elif isinstance(rank, list):
                rank = rank[0] if rank else None
            rank = to_number(rank)
            cats = d.get("categories") or d.get("category") or []
            if cats and isinstance(cats[0], list):
                cats = cats[0]
            cat = cats[1] if len(cats) > 1 else (cats[0] if cats else None)
            brand = (d.get("brand") or "").strip() or None
            if None not in (price, rank, brand, cat):
                w.writerow([price, int(rank), brand, cat])
                kept += 1
    print(f"Đã ghi {kept}/{total} bản ghi vào {dst}")

if __name__ == "__main__":
    main()
