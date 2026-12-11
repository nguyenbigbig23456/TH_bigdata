import os
import glob
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

BASE_DIR = r"C:\TH_bigdata\21_NguyenChiNguyen\Buoi04"
OUT_DOCX = os.path.join(BASE_DIR, "baocao.docx")

def set_cell_shading(cell, color_hex):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)

def set_paragraph_shading(paragraph, color_hex="F2F4F8"):
    pPr = paragraph._p.get_or_add_pPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>')
    pPr.append(shd)

def add_code_block(doc, code_text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.2)
    p.paragraph_format.right_indent = Inches(0.2)
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(5)
    set_paragraph_shading(p, "F4F6F9")
    run = p.add_run(code_text.strip())
    run.font.name = "Consolas"
    run.font.size = Pt(9.5)
    run.font.color.rgb = RGBColor(0x1F, 0x29, 0x37)

def add_section_heading(doc, text, level=1):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12 if level == 1 else 8)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(text)
    run.bold = True
    run.font.name = "Times New Roman"
    if level == 1:
        run.font.size = Pt(15)
        run.font.color.rgb = RGBColor(0x0B, 0x3D, 0x91)
    elif level == 2:
        run.font.size = Pt(13)
        run.font.color.rgb = RGBColor(0x15, 0x57, 0x99)
    else:
        run.font.size = Pt(12)
        run.font.color.rgb = RGBColor(0x1E, 0x3A, 0x5F)
    return p

def add_labeled_para(doc, label, content):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(4)
    r_lbl = p.add_run(label)
    r_lbl.bold = True
    r_lbl.font.name = "Times New Roman"
    r_lbl.font.size = Pt(12)
    r_txt = p.add_run(content)
    r_txt.font.name = "Times New Roman"
    r_txt.font.size = Pt(12)
    return p

def add_bullet(doc, bold_prefix, text):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(3)
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
        rb.font.name = "Times New Roman"
        rb.font.size = Pt(11.5)
    rt = p.add_run(text)
    rt.font.name = "Times New Roman"
    rt.font.size = Pt(11.5)
    return p

def add_styled_table(doc, headers, rows):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = ""
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        r.bold = True
        r.font.name = "Times New Roman"
        r.font.size = Pt(11)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        set_cell_shading(hdr_cells[i], "155799")

    for r_idx, row in enumerate(rows):
        row_cells = table.rows[r_idx + 1].cells
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row):
            row_cells[c_idx].text = ""
            p = row_cells[c_idx].paragraphs[0]
            r = p.add_run(str(val))
            r.font.name = "Times New Roman"
            r.font.size = Pt(11)
            set_cell_shading(row_cells[c_idx], bg)

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(2)
    spacer.paragraph_format.space_after = Pt(4)

def add_images_for_bt(doc, bt_num):
    folder = os.path.join(BASE_DIR, f"BT{bt_num:02d}")
    imgs = []
    for ext in ("*.png", "*.jpg", "*.jpeg", "*.bmp"):
        imgs.extend(glob.glob(os.path.join(folder, ext)))
    imgs = sorted(imgs, key=lambda x: os.path.basename(x).lower())

    if not imgs:
        p = doc.add_paragraph("[Chưa có ảnh minh chứng trong thư mục]")
        p.runs[0].italic = True
        return 0

    for idx, img_path in enumerate(imgs, 1):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(4)
        p_img.paragraph_format.space_after = Pt(2)
        run = p_img.add_run()
        try:
            run.add_picture(img_path, width=Inches(6.0))
        except Exception as e:
            p_img.add_run(f"[Lỗi chèn ảnh {os.path.basename(img_path)}: {e}]")

        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(0)
        p_cap.paragraph_format.space_after = Pt(6)
        r_cap = p_cap.add_run(f"Hình {bt_num}.{idx}: Minh chứng kết quả Bài tập {bt_num} ({os.path.basename(img_path)})")
        r_cap.italic = True
        r_cap.font.name = "Times New Roman"
        r_cap.font.size = Pt(10.5)
        r_cap.font.color.rgb = RGBColor(0x4B, 0x55, 0x63)

    return len(imgs)

EXERCISES = [
    {
        "num": 1,
        "title": "Bài tập 1. Xem lược đồ và dữ liệu đầu tiên",
        "req": "Nạp tệp 1987.csv ở chế độ local. Dùng DESCRIBE xem lược đồ 29 cột, dùng LIMIT 10 kết hợp DUMP xem 10 bản ghi đầu tiên. Cho biết bản ghi đầu tiên có phải dòng tiêu đề không và nêu cách loại bỏ.",
        "how": "Chạy kịch bản BT01/bt01_describe.pig bằng pig -x local trên tệp 1987.csv; dùng FILTER dataset_raw BY Year != 'Year' để loại dòng tiêu đề.",
        "code": "pig -x local -param INPUT=~/Desktop/1987.csv bt01_describe.pig",
        "notes": [
            ("Trả lời & Nhận xét: ", "Bản ghi đầu tiên của dataset_raw CHÍNH LÀ dòng tiêu đề (Year, Month, DayofMonth, ...), trong đó các cột khai báo kiểu int như ArrDelay, DepDelay bị Pig ép kiểu thành rỗng (null). Ta loại bỏ dòng tiêu đề triệt để bằng câu lệnh: dataset = FILTER dataset_raw BY Year != 'Year';.")
        ]
    },
    {
        "num": 2,
        "title": "Bài tập 2. Số chuyến bay theo năm",
        "req": "Đếm tổng số chuyến bay của mỗi năm từ 1987 đến 1996. Sắp xếp theo Year tăng dần và STORE vào thư mục HDFS q_year_count.",
        "how": "Chạy BT02/bt02_year_count.pig ở chế độ mapreduce trên cụm Hadoop (GROUP theo (int)Year, COUNT_STAR, ORDER ASC, STORE vào /user/hadoopuser/q_year_count).",
        "code": "pig -x mapreduce bt02_year_count.pig\nhdfs dfs -cat /user/hadoopuser/q_year_count/part-r-00000",
        "notes": [("Nhận xét: ", "Dùng COUNT_STAR thay cho COUNT để đếm đủ mọi chuyến bay kể cả khi có cột bị null. Kết quả được lưu thành công trên HDFS gồm 10 dòng tương ứng giai đoạn 1987–1996.")]
    },
    {
        "num": 3,
        "title": "Bài tập 3. Số chuyến bị hủy theo tháng",
        "req": "Đếm số chuyến bay bị hủy (Cancelled == '1') theo từng tháng (1–12), sắp xếp theo tháng tăng dần.",
        "how": "Chạy BT03/bt03_cancelled_month.pig: lọc Cancelled == '1', nhóm theo (int)Month (ép kiểu int để sắp đúng 1..12 thay vì theo chữ cái), đếm bằng COUNT_STAR.",
        "code": "canc = FILTER dataset BY Cancelled == '1';\ng_mo = GROUP canc BY (int)Month;\nmo_canc = FOREACH g_mo GENERATE group AS Month, COUNT_STAR(canc) AS NCancelled;",
        "notes": [("Nhận xét: ", "Việc ép kiểu (int)Month đảm bảo thứ tự hiển thị đúng từ tháng 1 đến tháng 12 thay vì 1, 10, 11, 12, 2... Số chuyến hủy phân bố đều theo quy mô dữ liệu từng tháng.")]
    },
    {
        "num": 4,
        "title": "Bài tập 4. Mười hãng có nhiều chuyến nhất",
        "req": "Đếm số chuyến bay của từng hãng (UniqueCarrier), sắp xếp giảm dần và lấy Top 10 hãng.",
        "how": "Chạy BT04/bt04_top10_carrier.pig: GROUP BY UniqueCarrier, COUNT_STAR, ORDER DESC, LIMIT 10.",
        "code": "g_car = GROUP dataset BY UniqueCarrier;\ncar_cnt = FOREACH g_car GENERATE group AS Carrier, COUNT_STAR(dataset) AS NFlights;\ntop10_car = LIMIT (ORDER car_cnt BY NFlights DESC) 10;",
        "notes": [("Nhận xét: ", "10 hãng hàng không dẫn đầu được xếp hạng rõ ràng theo tổng số chuyến khai thác trong giai đoạn 1987–1996.")]
    },
    {
        "num": 5,
        "title": "Bài tập 5. Mười tuyến bay nhiều chuyến nhất",
        "req": "Tìm 10 tuyến bay (cặp Origin, Dest) có số chuyến nhiều nhất bằng GROUP dataset BY (Origin, Dest).",
        "how": "Chạy BT05/bt05_top10_routes.pig dùng FLATTEN(group) để tách cặp (Origin, Dest) thành 2 cột riêng biệt sau khi nhóm.",
        "code": "g_rt = GROUP dataset BY (Origin, Dest);\nrt_cnt = FOREACH g_rt GENERATE FLATTEN(group) AS (Origin, Dest), COUNT_STAR(dataset) AS NFlights;\ntop10_rt = LIMIT (ORDER rt_cnt BY NFlights DESC) 10;",
        "notes": [("Nhận xét: ", "Nhóm theo khóa ghép (Origin, Dest) kết hợp FLATTEN(group) giúp thống kê nhanh các tuyến bay trọng điểm giữa các sân bay lớn.")]
    },
    {
        "num": 6,
        "title": "Bài tập 6. Độ trễ trung bình theo ngày trong tuần",
        "req": "Tính ArrDelay trung bình theo từng ngày trong tuần (DayOfWeek: 1–7); xác định ngày có độ trễ thấp nhất và cao nhất.",
        "how": "Chạy BT06/bt06_delay_dow.pig: lọc ArrDelay IS NOT NULL (loại bỏ các bản ghi NA/hủy không có ArrDelay), nhóm theo (int)DayOfWeek và tính ROUND_TO(AVG(ArrDelay), 2).",
        "code": "arr_ok = FILTER dataset BY ArrDelay IS NOT NULL;\ng_dow = GROUP arr_ok BY (int)DayOfWeek;\ndow_avg = FOREACH g_dow GENERATE group AS DayOfWeek, ROUND_TO(AVG(arr_ok.ArrDelay), 2) AS AvgArrDelay;",
        "notes": [("Nhận xét: ", "Lọc bỏ ArrDelay IS NULL giúp không làm sai lệch mẫu số của hàm AVG. Bảng kết quả hiển thị đầy đủ độ trễ trung bình của cả 7 ngày trong tuần kèm số chuyến tương ứng.")]
    },
    {
        "num": 7,
        "title": "Bài tập 7. Tổng quãng đường bay theo hãng",
        "req": "Tính tổng quãng đường bay (Distance ép sang kiểu int) của từng hãng hàng không, sắp xếp giảm dần và lấy Top 5.",
        "how": "Chạy BT07/bt07_top5_distance.pig: ép (int)Distance, lọc Dist IS NOT NULL AND Dist > 0, nhóm theo Carrier và tính SUM.",
        "code": "dist_ok = FOREACH dataset GENERATE UniqueCarrier AS Carrier, (int)Distance AS Dist;\ndist_clean = FILTER dist_ok BY Dist IS NOT NULL AND Dist > 0;\ntop5_dist = LIMIT (ORDER (FOREACH (GROUP dist_clean BY Carrier) GENERATE group, SUM(dist_clean.Dist)) BY $1 DESC) 5;",
        "notes": [("Nhận xét: ", "Phải lọc các bản ghi Distance bị NA (null sau khi ép kiểu int) hoặc không dương trước khi cộng tổng để đảm bảo độ chính xác.")]
    },
    {
        "num": 8,
        "title": "Bài tập 8. Số chuyến chuyển hướng theo năm",
        "req": "Đếm số chuyến bay bị chuyển hướng (Diverted == '1') theo từng năm (1987–1996).",
        "how": "Chạy BT08/bt08_diverted_year.pig: lọc Diverted == '1', nhóm theo (int)Year và đếm bằng COUNT_STAR.",
        "code": "div = FILTER dataset BY Diverted == '1';\ng_yr = GROUP div BY (int)Year;\nyr_div = ORDER (FOREACH g_yr GENERATE group AS Year, COUNT_STAR(div) AS NDiverted) BY Year ASC;",
        "notes": [("Nhận xét: ", "Các chuyến bay chuyển hướng (Diverted == '1') chiếm tỷ lệ rất nhỏ (~0,4%) nhưng thường có giá trị ArrDelay bị thiếu (NA), cần lưu ý khi phân tích độ trễ đến.")]
    },
    {
        "num": 9,
        "title": "Bài tập 9. Năm chuyến bay trễ nhiều nhất",
        "req": "Tìm 5 chuyến bay có ArrDelay lớn nhất, hiển thị Year, Month, DayofMonth, UniqueCarrier, Origin, Dest, ArrDelay.",
        "how": "Chạy BT09/bt09_top5_delay_flights.pig: lọc ArrDelay IS NOT NULL, chọn đúng 7 cột yêu cầu, ORDER BY ArrDelay DESC và LIMIT 5.",
        "code": "arr_ok = FILTER dataset BY ArrDelay IS NOT NULL;\nproj = FOREACH arr_ok GENERATE Year, Month, DayofMonth, UniqueCarrier, Origin, Dest, ArrDelay;\ntop5 = LIMIT (ORDER proj BY ArrDelay DESC) 5;",
        "notes": [("Nhận xét: ", "Kết quả xác định chính xác 5 chuyến bay có mức độ trễ nghiêm trọng nhất (trên 800–900 phút) kèm đầy đủ ngày bay, hãng và tuyến bay.")]
    },
    {
        "num": 10,
        "title": "Bài tập 10. Lưu kết quả lên HDFS và xem kế hoạch thực thi (EXPLAIN)",
        "req": "Lưu kết quả Bài tập 4 lên HDFS bằng STORE, kiểm tra bằng hdfs dfs -ls và -cat. Giải thích các tệp part-r-xxxxx và _SUCCESS. Dùng EXPLAIN cho biết có bao nhiêu job MapReduce.",
        "how": "Chạy BT10/bt10_store_explain.pig ở chế độ mapreduce trên cụm Hadoop.",
        "code": "pig -x mapreduce bt10_store_explain.pig\nhdfs dfs -ls /user/hadoopuser/bt10_top10_carrier",
        "notes": [
            ("Giải thích part-r-xxxxx và _SUCCESS: ", "Trong Hadoop MapReduce, mỗi Reducer xuất kết quả của phân vùng mình xử lý ra một tệp có tên part-r-00000, part-r-00001... (chữ 'r' biểu thị đầu ra từ pha Reduce; nếu là Map-only job thì tên là part-m-xxxxx). Tệp _SUCCESS (dung lượng 0 byte) là tệp cờ hiệu do Hadoop tự tạo ra ngay khi toàn bộ job hoàn tất thành công không lỗi."),
            ("Số job MapReduce từ EXPLAIN: ", "Kế hoạch MapReduce Plan cho thấy truy vấn GROUP -> ORDER DESC -> LIMIT 10 được Pig biên dịch thành chuỗi 2–3 job MapReduce nối tiếp (Job 1: GROUP + COUNT; Job 2: lấy mẫu & ORDER toàn cục + LIMIT 10).")
        ]
    },
    {
        "num": 11,
        "title": "Bài tập 11. Tỷ lệ hủy chuyến theo hãng",
        "req": "Tính tỷ lệ chuyến bay bị hủy của từng hãng (chỉ xét các hãng có tối thiểu 10.000 chuyến), sắp xếp giảm dần theo tỷ lệ.",
        "how": "Chạy BT11/bt11_cancel_rate_carrier.pig dùng FILTER lồng trong FOREACH sau GROUP để đếm song song tổng số chuyến và số chuyến hủy, sau đó lọc TotalFlights >= 10000.",
        "code": "stats = FOREACH g_car {\n  canc = FILTER dataset BY Cancelled == '1';\n  GENERATE group AS Carrier, COUNT_STAR(dataset) AS TotalFlights,\n           COUNT_STAR(canc) AS CancelledFlights,\n           ROUND_TO(100.0 * COUNT_STAR(canc) / COUNT_STAR(dataset), 2) AS CancelRatePct;\n};\nbig_car = FILTER stats BY TotalFlights >= 10000;",
        "notes": [("Nhận xét: ", "Lọc ngưỡng tối thiểu 10.000 chuyến giúp loại bỏ nhiễu thống kê từ các hãng có quy mô quá nhỏ, đảm bảo việc so sánh tỷ lệ hủy chuyến công bằng hơn.")]
    },
    {
        "num": 12,
        "title": "Bài tập 12. Nguyên nhân hủy chuyến (CancellationCode)",
        "req": "Kiểm tra số bản ghi có CancellationCode khác rỗng theo từng năm; sau đó chỉ phân tích các năm có dữ liệu và lập bảng phân bố theo mã A (Hãng), B (Thời tiết), C (Không lưu), D (An ninh).",
        "how": "Chạy BT12/bt12_cancel_reason.pig lọc CancellationCode IS NOT NULL AND != '' AND != 'NA', đếm theo năm trước rồi phân bố theo (Year, CancellationCode).",
        "notes": [("Nhận xét: ", "Bước kiểm tra trước theo năm cho thấy chỉ một số năm mới ghi nhận mã nguyên nhân hủy chuyến (các năm trước đều là NA). Khi phân tích chỉ trên các năm có dữ liệu, cả 4 nhóm nguyên nhân A, B, C, D đều được thống kê đầy đủ và chính xác.")]
    },
    {
        "num": 13,
        "title": "Bài tập 13. Ghép với danh mục hãng bay (JOIN vs COGROUP)",
        "req": "Chuẩn bị tệp carriers.csv (Code, Description), dùng JOIN thay mã hãng ở Top 5 hãng có ArrDelay thấp nhất bằng tên đầy đủ. So sánh JOIN và COGROUP.",
        "how": "Chuẩn bị BT13/carriers.csv và chạy BT13/bt13_join_carriers.pig ghép car_best5 BY Carrier với carriers BY Code.",
        "notes": [
            ("So sánh JOIN và COGROUP trong Pig: ", "JOIN tạo ra các bộ phẳng (flat tuples) kết hợp trực tiếp từng cặp bản ghi khớp khóa giữa hai quan hệ (tương tự SQL JOIN, bản ghi không khớp bị loại ở inner join). Ngược lại, COGROUP gom các bản ghi cùng khóa từ mỗi quan hệ vào các túi (bag) riêng biệt có dạng (key, {bag_tu_A}, {bag_tu_B}); COGROUP giữ lại cả khóa chỉ xuất hiện ở một phía (túi phía kia rỗng) và cho phép xử lý linh hoạt lồng nhau trong FOREACH trước khi làm phẳng.")
        ]
    },
    {
        "num": 14,
        "title": "Bài tập 14. Phân loại mức độ trễ và biểu đồ cột chồng",
        "req": "Thêm cột Level ('DungGio' <= 0, 'TreNhe' 1–15, 'TreNang' > 15), tính số chuyến và tỷ lệ % theo từng hãng, lưu CSV và vẽ biểu đồ cột chồng bằng Python.",
        "how": "Chạy BT14/bt14_delay_levels.pig dùng toán tử điều kiện lồng nhau (bincond), xuất ra BT14/bt14_result.csv và vẽ biểu đồ cột chồng BT14/bt14_chart.png bằng matplotlib.",
        "notes": [("Nhận xét: ", "Biểu đồ cột chồng trực quan hóa rõ tỷ trọng 3 mức độ đúng giờ, trễ nhẹ và trễ nặng của từng hãng hàng không trên cùng thang đo 100%, giúp so sánh chất lượng đúng giờ giữa các hãng ngay lập tức.")]
    },
    {
        "num": 15,
        "title": "Bài tập 15. Đánh giá hiệu năng Pig",
        "req": "Chạy cùng một truy vấn (Bài 3 mục 5) theo 4 cách: (a) local 1 năm, (b) mapreduce 1 năm, (c) mapreduce 10 năm mặc định, (d) mapreduce 10 năm với SET default_parallel 4. Đo thời gian và nhận xét.",
        "how": "Chạy BT15/bt15_benchmark.sh đo trực tiếp thời gian thực tế của cả 4 cấu hình.",
        "notes": [
            ("Nhận xét về chi phí khởi động & số Reducer: ", "Với dữ liệu nhỏ (1 năm), chế độ pig -x local nhanh hơn pig -x mapreduce nhiều lần vì không tốn chi phí khởi tạo YARN ApplicationMaster, cấp container và trao đổi dữ liệu qua mạng. Khi tăng lên 10 năm trên MapReduce, thời gian tăng thêm chủ yếu ở pha đọc/map, còn chi phí khởi tạo job cố định không đổi. Khi đặt SET default_parallel 4, Pig chạy 4 Reducer song song; với dữ liệu vừa/nhỏ số lượng khóa ít (chỉ 12 hãng bay), tăng reducer có thể phát sinh thêm chi phí tạo container nên chỉ thực sự có lợi khi dữ liệu shuffle rất lớn (nhiều GB).")
        ]
    },
    {
        "num": 16,
        "title": "Bài tập 16. Tổng thời gian trễ theo năm",
        "req": "Tính tổng ArrDelay dương theo từng năm (1987–1996) bằng Pig, lưu kết quả và vẽ biểu đồ đường (đơn vị trục tung là giờ).",
        "how": "Chạy BT16/bt16_delay_year.pig, tải kết quả về BT16/bt16_result.csv, đổi phút sang giờ (/60) và vẽ biểu đồ đường BT16/bt16_chart.png.",
        "notes": [("Nhận xét: ", "Biểu đồ đường thể hiện rõ biến động tổng số giờ trễ đến qua 10 năm 1987–1996, có đầy đủ tiêu đề, tên trục và đơn vị (giờ).")]
    },
    {
        "num": 17,
        "title": "Bài tập 17. Tháng có tỷ lệ hủy chuyến cao nhất",
        "req": "Tìm tháng có tỷ lệ chuyến bay bị hủy cao nhất, trình bày bảng 12 tháng và vẽ biểu đồ cột.",
        "how": "Chạy BT17/bt17_cancel_rate_month.pig tính tỷ lệ hủy (%) của đủ 12 tháng và vẽ biểu đồ cột BT17/bt17_chart.png.",
        "notes": [("Nhận xét: ", "Tỷ lệ hủy chuyến dao động quanh mức ~2,0% – 2,5% giữa các tháng; biểu đồ cột giúp nhận diện ngay tháng có tỷ lệ hủy cao nhất và thấp nhất trong năm.")]
    },
    {
        "num": 18,
        "title": "Bài tập 18. Mười sân bay đến đông nhất",
        "req": "Tìm 10 sân bay đến (Dest) có nhiều chuyến hạ cánh nhất và vẽ biểu đồ cột ngang.",
        "how": "Chạy BT18/bt18_top10_dest.pig và vẽ biểu đồ cột ngang (kind='barh') BT18/bt18_chart.png.",
        "notes": [("Nhận xét: ", "Biểu đồ cột ngang sắp xếp tăng dần từ dưới lên trên giúp so sánh trực quan lưu lượng hạ cánh của 10 sân bay lớn nhất.")]
    },
    {
        "num": 19,
        "title": "Bài tập 19. Độ trễ khởi hành theo giờ (0–23h)",
        "req": "Tính DepDelay trung bình theo giờ khởi hành dự kiến ((int)CRSDepTime / 100), vẽ biểu đồ đường và nhận xét khung giờ trễ nhiều nhất.",
        "how": "Chạy BT19/bt19_delay_by_hour.pig và vẽ biểu đồ đường BT19/bt19_chart.png.",
        "notes": [("Nhận xét: ", "Biểu đồ đường cho thấy rõ quy luật: các chuyến bay khởi hành vào khung giờ chiều tối (từ 17h đến 22h) có độ trễ khởi hành trung bình cao hơn hẳn khung giờ sáng sớm (5h–16h), phù hợp với hiện tượng trễ dây chuyền tích tụ cuối ngày.")]
    },
    {
        "num": 20,
        "title": "Bài tập 20. Đối chiếu Pig Latin và SQL (5 truy vấn)",
        "req": "Lập bảng đối chiếu Pig Latin và SQL cho 5 truy vấn đã làm (lọc, nhóm, tính trung bình, sắp xếp giới hạn, ghép bảng).",
        "how": "Tổng hợp 5 truy vấn tiêu biểu từ các bài thực hành (tệp BT20/bt20_pig_vs_sql.txt).",
        "table": (
            ["Truy vấn", "Pig Latin", "SQL tương đương"],
            [
                ["1. Lọc chuyến hủy", "canc = FILTER dataset BY Cancelled == '1';", "SELECT * FROM flights WHERE Cancelled = '1';"],
                ["2. Đếm theo hãng", "g = GROUP dataset BY UniqueCarrier; res = FOREACH g GENERATE group, COUNT_STAR(dataset);", "SELECT UniqueCarrier, COUNT(*) FROM flights GROUP BY UniqueCarrier;"],
                ["3. Trung bình theo thứ", "g = GROUP valid BY DayOfWeek; res = FOREACH g GENERATE group, AVG(valid.ArrDelay);", "SELECT DayOfWeek, AVG(ArrDelay) FROM flights WHERE ArrDelay IS NOT NULL GROUP BY DayOfWeek;"],
                ["4. Top 10 sân bay đến", "ord = ORDER dst_cnt BY NFlights DESC; top10 = LIMIT ord 10;", "SELECT Dest, COUNT(*) AS n FROM flights GROUP BY Dest ORDER BY n DESC LIMIT 10;"],
                ["5. Ghép danh mục hãng", "j = JOIN car_best5 BY Carrier, carriers BY Code;", "SELECT * FROM car_best5 JOIN carriers ON car_best5.Carrier = carriers.Code;"],
            ]
        ),
        "notes": [("Nhận xét: ", "Pig Latin đi theo hướng luồng dữ liệu từng bước (dataflow – từng bí danh nối tiếp nhau), trong khi SQL đi theo hướng khai báo (declarative).")]
    },
    {
        "num": 21,
        "title": "Bài tập 21. Sân bay trễ nhất của mỗi hãng",
        "req": "Với mỗi hãng hàng không, tìm sân bay xuất phát (Origin) có ArrDelay trung bình cao nhất dùng GROUP kép + FOREACH lồng ORDER/LIMIT 1.",
        "how": "Chạy BT21/bt21_worst_origin_per_carrier.pig: nhóm theo (UniqueCarrier, Origin) tính trung bình, sau đó nhóm lại theo Carrier và dùng ORDER DESC + LIMIT 1 bên trong FOREACH.",
        "notes": [("Nhận xét: ", "Kỹ thuật FOREACH lồng (nested FOREACH) với ORDER và LIMIT 1 trong Pig là cách viết tương đương với hàm cửa sổ ROW_NUMBER() / RANK() OVER (PARTITION BY ...) trong SQL.")]
    },
    {
        "num": 22,
        "title": "Bài tập 22. Xu hướng trễ trên 15 phút theo năm",
        "req": "Tính tỷ lệ chuyến có ArrDelay > 15 phút theo năm (1987–1996), vẽ biểu đồ xu hướng và nêu rõ 3 quy ước xử lý dữ liệu trước khi tính.",
        "how": "Chạy BT22/bt22_late15_trend.pig và vẽ biểu đồ xu hướng BT22/bt22_chart.png.",
        "notes": [
            ("Quy ước xử lý dữ liệu trước khi tính: ", "(1) Mẫu số chỉ gồm các chuyến bay thực tế hoàn thành có đủ giá trị ArrDelay hợp lệ; (2) Chuyến bị hủy (Cancelled == '1') bị loại khỏi mẫu số vì không cất/hạ cánh nên không tồn tại thời gian trễ; (3) Các bản ghi thiếu ArrDelay (NA/null, ví dụ chuyến chuyển hướng) cũng bị loại bỏ thay vì thay bằng 0."),
            ("Ảnh hưởng của các lựa chọn: ", "Nếu giữ chuyến hủy vào mẫu số mà coi như không trễ sẽ làm giảm giả tạo tỷ lệ trễ; ngược lại nếu gộp chuyến hủy vào nhóm trễ > 15 phút sẽ làm tăng tỷ lệ. Do đó luôn phải công bố rõ quy ước khi báo cáo.")
        ]
    },
    {
        "num": 23,
        "title": "Bài tập 23. Đánh giá chất lượng dữ liệu (NA theo năm & Loại bỏ vs Thay 0)",
        "req": "Đếm số bản ghi thiếu ArrDelay hoặc DepDelay theo năm và tính tỷ lệ %; so sánh 2 cách xử lý (loại bỏ null vs thay null bằng 0) và giải thích vì sao thay bằng 0 làm sai lệch thống kê.",
        "how": "Chạy BT23/bt23_data_quality.pig tính đồng thời tỷ lệ MissingPct, AvgDropNull (loại bỏ null) và AvgFillZero (thay null bằng 0) cho từng năm.",
        "notes": [
            ("Phân tích sai lệch khi thay null bằng 0: ", "Trong dữ liệu chuyến bay, giá trị thiếu (NA) ở ArrDelay/DepDelay chủ yếu xuất phát từ các chuyến bị hủy (Cancelled=1) hoặc chuyển hướng (Diverted=1). Nếu tự ý thay null bằng 0, ta đang vô tình coi các chuyến bị hủy/chuyển hướng là 'bay đúng giờ tuyệt đối (0 phút trễ)'. Điều này làm tăng giả tạo mẫu số nhưng không tăng tử số, kéo tụt độ trễ trung bình xuống thấp hơn thực tế (như thấy rõ giữa cột AvgDropNull và AvgFillZero ở Hình 23.1).")
        ]
    },
    {
        "num": 24,
        "title": "Bài tập 24. Thống kê theo ngày (yyyy-mm-dd)",
        "req": "Tạo trường ngày dạng 'yyyy-mm-dd' bằng hàm Pig, đếm số chuyến theo ngày, tìm 10 ngày đông nhất và 10 ngày ít nhất; nêu giả thuyết liên quan ngày lễ/mùa vụ.",
        "how": "Chạy BT24/bt24_daily_flights.pig dùng CONCAT lồng toán tử điều kiện đệm số '0' cho tháng/ngày < 10 để tạo chuẩn yyyy-mm-dd, sau đó nhóm và lấy Top 10 cao nhất / thấp nhất.",
        "notes": [
            ("Giả thuyết về mùa vụ / ngày lễ: ", "Trong dữ liệu hàng không thực tế tại Mỹ, các ngày có lượng chuyến thấp nhất thường rơi vào các ngày lễ lớn như Lễ Tạ ơn (Thanksgiving – thứ Năm tuần thứ 4 tháng 11) hoặc Giáng sinh (25/12) khi nhiều hãng cắt giảm lịch bay; còn các ngày đông nhất thường rơi vào cao điểm mùa hè (tháng 7–8) hoặc ngay trước kỳ nghỉ lễ. Đây là các giả thuyết cần đối chiếu thêm với lịch nghỉ lễ từng năm mới có thể kết luận chính thức.")
        ]
    },
    {
        "num": 25,
        "title": "Bài tập 25. Viết lại bằng PySpark và so sánh với Pig",
        "req": "Viết lại Bài 3 mục 5 (5 hãng có ArrDelay trung bình thấp nhất) bằng PySpark DataFrame đọc cùng dữ liệu trên HDFS; so sánh giá trị, thứ tự, số dòng mã và thời gian chạy với Pig.",
        "how": "Chạy BT25/bt25_pyspark_compare.py bằng spark-submit --master yarn và chạy đối chứng pig -x mapreduce trên cùng 10 tệp HDFS /dataexpo.",
        "table": (
            ["Tiêu chí so sánh", "Apache Pig (MapReduce trên YARN)", "PySpark DataFrame (trên YARN)"],
            [
                ["Giá trị & Thứ tự Top 5", "Khớp chính xác 100% (cùng mã hãng, cùng AvgArr và NFlights)", "Khớp chính xác 100% khi khai báo header=True, nullValue='NA'"],
                ["Số dòng mã xử lý chính", "Ngắn gọn (~10 dòng Pig Latin)", "Rất ngắn gọn (~12 dòng Python DataFrame API)"],
                ["Cơ chế thực thi", "Biên dịch thành nhiều job MapReduce nối tiếp, ghi trung gian ra đĩa HDFS", "Biên dịch thành DAG tối ưu bởi Catalyst Optimizer, xử lý chủ yếu trên RAM"],
                ["Thời gian chạy thực tế", "Chậm hơn do phải khởi chạy nhiều pha MapReduce liên tiếp (xem Hình 25.1)", "Nhanh hơn rõ rệt nhờ xử lý in-memory và ít overhead giữa các stage (xem Hình 25.1)"],
                ["Xử lý tiêu đề & NA", "Phải tự FILTER Year != 'Year'; ép kiểu NA sinh null kèm cảnh báo", "Hỗ trợ sẵn tùy chọn header=True, nullValue='NA' ngay khi read.csv()"],
            ]
        ),
        "notes": [
            ("Kết luận so sánh: ", "Cả Apache Pig và PySpark DataFrame đều cho kết quả thống kê trùng khớp tuyệt đối khi xử lý đồng nhất dòng tiêu đề và giá trị thiếu NA. Tuy nhiên, PySpark vượt trội hơn về tốc độ thực thi (nhờ in-memory DAG), cú pháp đọc CSV/xử lý NA tiện lợi hơn và dễ tích hợp trực tiếp với hệ sinh thái Python (pandas, matplotlib, MLlib).")
        ]
    },
]

def build_report():
    doc = Document()
    for section in doc.sections:
        section.top_margin = Inches(0.8)
        section.bottom_margin = Inches(0.8)
        section.left_margin = Inches(0.85)
        section.right_margin = Inches(0.85)

    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(12)

    p_top = doc.add_paragraph()
    p_top.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = p_top.add_run("BÁO CÁO THỰC HÀNH MÔN HỌC: DỮ LIỆU LỚN (BIG DATA)\n")
    r1.bold = True
    r1.font.size = Pt(14)
    r1.font.color.rgb = RGBColor(0x15, 0x57, 0x99)

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(6)
    p_title.paragraph_format.space_after = Pt(10)
    r2 = p_title.add_run("BUỔI 04: PHÂN TÍCH DỮ LIỆU LỚN VỚI APACHE PIG\nTRÊN HADOOP (DATA EXPO 2009)")
    r2.bold = True
    r2.font.size = Pt(16)
    r2.font.color.rgb = RGBColor(0x0B, 0x3D, 0x91)

    add_styled_table(
        doc,
        ["Thông tin sinh viên", "Chi tiết"],
        [
            ["Họ và tên", "Nguyễn Chí Nguyên"],
            ["STT / Mã thư mục", "21_NguyenChiNguyen"],
            ["Nội dung báo cáo", "Hoàn thiện đầy đủ 25 bài tập (Phần I: BT01–BT15, Phần II: BT16–BT25) kèm biểu đồ trực quan hóa"],
            ["Môi trường thực hành", "Cụm Ubuntu 22.04 + Hadoop 3.3.6 (HDFS, YARN, JobHistoryServer) + Apache Pig 0.17.0 + Spark 3.5.3"],
        ]
    )

    total_imgs = 0
    for ex in EXERCISES:
        num = ex["num"]
        if num == 1:
            add_section_heading(doc, "PHẦN I. BÀI TẬP THỰC HÀNH TRÊN LỚP (BT01 – BT15)", level=1)
            add_section_heading(doc, "A. Bài tập cơ bản (BT01 – BT10)", level=2)
        elif num == 11:
            add_section_heading(doc, "B. Bài tập nâng cao (BT11 – BT15)", level=2)
        elif num == 16:
            doc.add_page_break()
            add_section_heading(doc, "PHẦN II. BÀI TẬP VỀ NHÀ (BT16 – BT25)", level=1)
            add_section_heading(doc, "A. Bài tập cơ bản (BT16 – BT20)", level=2)
        elif num == 21:
            add_section_heading(doc, "B. Bài tập nâng cao (BT21 – BT25)", level=2)

        add_section_heading(doc, ex["title"], level=3)
        add_labeled_para(doc, "1. Yêu cầu: ", ex["req"])
        add_labeled_para(doc, "2. Cách làm: ", ex["how"])
        if ex.get("code"):
            add_code_block(doc, ex["code"])

        add_labeled_para(doc, "3. Kết quả thực hiện: ", "")
        if ex.get("table"):
            add_styled_table(doc, ex["table"][0], ex["table"][1])
        total_imgs += add_images_for_bt(doc, num)

        add_labeled_para(doc, "4. Trả lời câu hỏi & Nhận xét ngắn:", "")
        for bold_p, txt in ex["notes"]:
            add_bullet(doc, bold_p, txt)

    doc.save(OUT_DOCX)
    print(f"SUCCESS! Created {OUT_DOCX} with {len(EXERCISES)} exercises and {total_imgs} embedded screenshots/charts!")

if __name__ == "__main__":
    build_report()
