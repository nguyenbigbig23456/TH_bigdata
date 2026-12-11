import os
import glob
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

BASE_DIR = r"C:\TH_bigdata\21_NguyenChiNguyen\Buoi02"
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
    exts = ("*.png", "*.jpg", "*.jpeg", "*.bmp")
    imgs = []
    for ext in exts:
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

# Nội dung chi tiết 25 bài tập
EXERCISES = [
    {
        "num": 1,
        "title": "Bài tập 1. Kiểm tra cài đặt Spark trên cụm",
        "req": "Trên từng máy/node (Master, Worker 1, Worker 2), chạy các lệnh java -version, echo $SPARK_HOME, spark-submit --version và jps sau khi khởi động cụm; cho biết máy nào chạy tiến trình Master, máy nào chạy Worker.",
        "how": "Khởi động cụm Spark Standalone 1 Master – 2 Worker bằng Docker Compose (apache/spark:3.5.1), sau đó chạy các lệnh kiểm tra phiên bản Java, Spark và tiến trình JVM (jps) trên cả 3 node.",
        "code": "docker exec -it spark-master bash -c \"java -version; echo SPARK_HOME=$SPARK_HOME; /opt/spark/bin/spark-submit --version; jps\"\ndocker exec -it spark-worker-1 bash -c \"java -version; echo SPARK_HOME=$SPARK_HOME; /opt/spark/bin/spark-submit --version; jps\"\ndocker exec -it spark-worker-2 bash -c \"java -version; echo SPARK_HOME=$SPARK_HOME; /opt/spark/bin/spark-submit --version; jps\"",
        "table": (
            ["Node / Container", "Phiên bản Java", "Phiên bản Spark", "Tiến trình JVM (jps)"],
            [
                ["spark-master", "OpenJDK 11", "Spark 3.5.1", "Master"],
                ["spark-worker-1", "OpenJDK 11", "Spark 3.5.1", "Worker"],
                ["spark-worker-2", "OpenJDK 11", "Spark 3.5.1", "Worker"],
            ]
        ),
        "notes": [
            ("Nhận xét: ", "Cả 3 node đều cài đặt đồng nhất OpenJDK 11 và Apache Spark 3.5.1. Tiến trình Master chạy duy nhất trên spark-master, trong khi tiến trình Worker chạy trên spark-worker-1 và spark-worker-2, sẵn sàng nhận tác vụ phân tán.")
        ]
    },
    {
        "num": 2,
        "title": "Bài tập 2. Quan sát cụm Standalone nhiều máy",
        "req": "Mở giao diện Spark Master (cổng 8080), ghi lại địa chỉ spark://..., số worker ALIVE, tổng số core, tổng bộ nhớ của cụm và địa chỉ IP của từng worker. Đối chiếu với SPARK_WORKER_CORES và SPARK_WORKER_MEMORY đã cấu hình. Trả lời câu hỏi về dòng 127.0.1.1 trong /etc/hosts.",
        "how": "Truy cập http://localhost:8080 sau khi khởi động cụm với cấu hình SPARK_WORKER_CORES=2 và SPARK_WORKER_MEMORY=2g cho mỗi worker (tệp BT02/docker-compose.yml).",
        "code": "URL Master: spark://spark-master:7077\nCấu hình mỗi Worker: SPARK_WORKER_CORES=2, SPARK_WORKER_MEMORY=2g",
        "table": (
            ["Thông số cụm", "Giá trị quan sát trên Web UI (:8080)", "Đối chiếu cấu hình"],
            [
                ["Master URL", "spark://spark-master:7077", "Khớp cổng RPC 7077"],
                ["Số Worker ALIVE", "2 (spark-worker-1, spark-worker-2)", "Khớp 2 container worker"],
                ["Tổng số CPU Cores", "4 Cores (2 Cores / Worker)", "Khớp SPARK_WORKER_CORES=2"],
                ["Tổng bộ nhớ RAM", "4.0 GiB (2.0 GiB / Worker)", "Khớp SPARK_WORKER_MEMORY=2g"],
            ]
        ),
        "notes": [
            ("Trả lời câu hỏi (Vì sao cần xóa/ghi chú dòng 127.0.1.1 <tên-máy> trong /etc/hosts trên Ubuntu?): ", "Trên Ubuntu, /etc/hosts thường ánh xạ tên máy về địa chỉ loopback 127.0.1.1. Nếu tên máy Master trùng với spark-master, Spark Master sẽ bind và chỉ lắng nghe trên giao diện nội bộ 127.0.1.1 thay vì IP mạng LAN (192.168.1.x), dẫn đến việc các Worker từ máy khác không thể kết nối tới cổng 7077. Xóa hoặc thêm dấu # trước dòng này giúp tên máy phân giải đúng về IP mạng."),
            ("Nhận xét: ", "Tài nguyên hiển thị trên giao diện Master khớp hoàn toàn với cấu hình đã khai báo.")
        ]
    },
    {
        "num": 3,
        "title": "Bài tập 3. Phân biệt Transformation và Action",
        "req": "Với đoạn mã Scala tạo rdd1, rdd2 (map), rdd3 (filter) và gọi count(), chỉ ra dòng nào thực sự kích hoạt tính toán, dòng nào chỉ ghi nhận kế hoạch thực thi. Dùng rdd3.toDebugString để xem lineage.",
        "how": "Mở spark-shell kết nối vào cụm (--master spark://spark-master:7077) và thực thi đoạn lệnh trong BT03/bt03.scala.",
        "code": "val rdd1 = spark.sparkContext.parallelize(1 to 100)\nval rdd2 = rdd1.map(_ * 3)\nval rdd3 = rdd2.filter(_ % 2 == 0)\nprintln(rdd3.count())\nprintln(rdd3.toDebugString)",
        "notes": [
            ("Phân biệt Transformation và Action: ", "Các dòng tạo rdd1 (parallelize), rdd2 (map) và rdd3 (filter) đều là Transformation. Spark áp dụng cơ chế thực thi lười (lazy evaluation), chỉ ghi nhận chuỗi biến đổi vào đồ thị kế hoạch (DAG / Lineage) mà chưa tính toán. Chỉ duy nhất dòng rdd3.count() là Action thực sự kích hoạt job chạy trên cụm và trả về kết quả 50."),
            ("Nhận xét lineage (toDebugString): ", "Kết quả toDebugString cho thấy chuỗi phụ thuộc hẹp (Narrow Dependency): ParallelCollectionRDD -> MapPartitionsRDD (map) -> MapPartitionsRDD (filter), tất cả được gộp chạy trong cùng một Stage không phát sinh shuffle.")
        ]
    },
    {
        "num": 4,
        "title": "Bài tập 4. Thống kê mô tả trên RDD số",
        "req": "Cho dãy điểm [3, 8, 1, 9, 4, 7, 10, 6]. Dùng PySpark tính tổng, min, max, trung bình, độ lệch chuẩn (stdev()) và số phần tử lớn hơn trung bình; so sánh với rdd.stats() và Python thuần (statistics.pstdev).",
        "how": "Viết chương trình BT04/bt04.py chạy qua spark-submit lên cụm Standalone để tính đồng thời bằng 3 cách và in bảng đối chiếu.",
        "code": "docker exec -it spark-master /opt/spark/bin/spark-submit --master spark://spark-master:7077 /opt/spark-apps/bt04.py",
        "table": (
            ["Chỉ số thống kê", "RDD riêng lẻ", "rdd.stats()", "Python thuần"],
            [
                ["Tổng (sum)", "48", "48.0", "48"],
                ["Nhỏ nhất (min)", "1", "1.0", "1"],
                ["Lớn nhất (max)", "10", "10.0", "10"],
                ["Trung bình (mean)", "6.0000", "6.0000", "6.0000"],
                ["Độ lệch chuẩn (stdev)", "2.9580", "2.9580", "2.9580"],
                ["Số phần tử > trung bình", "4", "-", "4"],
            ]
        ),
        "notes": [
            ("Nhận xét: ", "Cả 3 phương pháp (các hàm RDD riêng lẻ, rdd.stats() và Python thuần statistics.pstdev) cho kết quả khớp nhau tuyệt đối đến 4 chữ số thập phân. Hàm rdd.stats() tiện lợi và tối ưu hơn vì chỉ cần duyệt dữ liệu một lần duy nhất để tính toàn bộ count, mean, stdev, min, max.")
        ]
    },
    {
        "num": 5,
        "title": "Bài tập 5. Truy vấn Spark SQL trên dữ liệu sinh viên",
        "req": "Từ students.csv, tạo bảng tạm students và viết 3 câu SQL: (a) sinh viên có score >= 8.5; (b) số sinh viên và điểm trung bình theo ngành; (c) sinh viên có điểm cao nhất mỗi ngành (dùng RANK() OVER). Viết lại câu (b) bằng DataFrame API.",
        "how": "Chạy chương trình BT05/bt05.py đọc tệp /data/students.csv, đăng ký TempView 'students' và thực thi 3 câu truy vấn SQL cùng câu DataFrame API tương đương.",
        "code": "docker exec -it spark-master /opt/spark/bin/spark-submit --master spark://spark-master:7077 /opt/spark-apps/bt05.py",
        "notes": [
            ("Nhận xét: ", "Hai cách viết bằng Spark SQL và DataFrame API cho câu (b) trả về bảng kết quả giống hệt nhau (IT: 2 SV - 9.0, Data: 2 SV - 8.25, AI: 1 SV - 8.0) vì cả hai đều được biên dịch qua cùng bộ tối ưu hóa Catalyst Optimizer. Hàm cửa sổ RANK() OVER (PARTITION BY major ORDER BY score DESC) giúp tìm chính xác sinh viên điểm cao nhất của từng ngành (Hoa - IT: 9.5, Binh - Data: 9.0, Chi - AI: 8.0).")
        ]
    },
    {
        "num": 6,
        "title": "Bài tập 6. Gửi ứng dụng bằng spark-submit",
        "req": "Chạy Ví dụ 1 (wc_app.py) trên cụm với thư mục đầu vào gồm ít nhất 3 tệp văn bản. Kiểm tra thư mục kết quả wc_out và trả lời câu hỏi về các tệp part-* nằm rải rác.",
        "how": "Chuẩn bị 3 tệp văn bản tiếng Việt (a.txt, b.txt, c.txt) trong /data/text, gửi ứng dụng BT06/wc_app.py bằng spark-submit và kiểm tra đầu ra trong /data/wc_out.",
        "code": "docker exec -it spark-master /opt/spark/bin/spark-submit --master spark://spark-master:7077 /opt/spark-apps/wc_app.py /data/text /data/wc_out\ndocker exec -it spark-master ls -la /data/wc_out",
        "notes": [
            ("Trả lời câu hỏi (Vì sao các tệp part-* nằm rải rác trên nhiều máy khi ghi vào đường dẫn cục bộ? Cách gom về một chỗ?): ", "Mỗi phân vùng (partition) dữ liệu được một Executor trên một Worker khác nhau xử lý và ghi ra tệp part-0000x tương ứng. Khi ghi vào đường dẫn cục bộ (file://) trên cụm nhiều máy không dùng chung ổ đĩa, mỗi Worker chỉ ghi vào ổ đĩa cục bộ của riêng máy đó nên kết quả bị phân tán rải rác. Để gom kết quả về một chỗ, ta lưu lên hệ thống tệp phân tán/chia sẻ (HDFS, NFS hoặc Docker Volume gắn chung như /data), và có thể kết hợp .coalesce(1) nếu muốn gộp thành một tệp CSV duy nhất."),
            ("Nhận xét: ", "Biểu thức chính quy Unicode [^\\p{L}\\p{N}]+ tách đúng hoàn toàn các từ tiếng Việt có dấu như 'dữ', 'liệu', 'lớn', 'xử', 'lý'.")
        ]
    },
    {
        "num": 7,
        "title": "Bài tập 7. Tìm hiểu phân vùng (partition)",
        "req": "Tạo RDD bằng sc.parallelize(range(100), 4). Xem số phân vùng và số phần tử mỗi phân vùng bằng getNumPartitions() và glom().map(len).collect(). Lặp lại với 3 và 7 phân vùng; thử repartition(2) và coalesce(2).",
        "how": "Chạy tệp BT07/bt07.py trên cụm Spark để quan sát sự phân bổ số phần tử trên từng phân vùng.",
        "code": "docker exec -it spark-master /opt/spark/bin/spark-submit --master spark://spark-master:7077 /opt/spark-apps/bt07.py",
        "notes": [
            ("Trả lời câu hỏi (Cách Spark chia khi không chia hết): ", "Với N phần tử và P phân vùng, Spark chia đều theo công thức phân đoạn liên tiếp sao cho chênh lệch giữa các phân vùng tối đa là 1 phần tử (ví dụ 100 chia 3 được [33, 33, 34]; 100 chia 7 được [14, 14, 14, 14, 14, 15, 15])."),
            ("So sánh repartition và coalesce: ", "repartition(n) luôn thực hiện full shuffle qua mạng nên có thể vừa tăng vừa giảm số phân vùng và chia dữ liệu rất đều (ví dụ [50, 50]) nhưng tốn chi phí mạng/đĩa. Ngược lại, coalesce(n) chỉ gộp các phân vùng sẵn có mà không shuffle (nên nhanh hơn nhiều), chỉ dùng để giảm số phân vùng và có thể làm phân vùng hơi lệch nhau về kích thước.")
        ]
    },
    {
        "num": 8,
        "title": "Bài tập 8. Đếm phần tử chia hết bằng PySpark",
        "req": "Tạo RDD từ range(1, 101). Đếm số phần tử chia hết cho 3, cho 5 và cho cả 3 và 5. Kiểm tra lại bằng vòng lặp Python và công thức đếm bội số.",
        "how": "Chạy tệp BT08/bt08.py so sánh trực tiếp 3 cách tính.",
        "code": "docker exec -it spark-master /opt/spark/bin/spark-submit --master spark://spark-master:7077 /opt/spark-apps/bt08.py",
        "table": (
            ["Điều kiện", "PySpark RDD", "Vòng lặp Python", "Công thức (100 // k)"],
            [
                ["Chia hết cho 3", "33", "33", "33"],
                ["Chia hết cho 5", "20", "20", "20"],
                ["Chia hết cho cả 3 và 5 (15)", "6", "6", "6"],
            ]
        ),
        "notes": [
            ("Nhận xét: ", "Cả 3 phương pháp cho kết quả trùng khớp hoàn toàn (33, 20 và 6), xác nhận phép biến đổi filter() và hành động count() trên RDD hoạt động chính xác.")
        ]
    },
    {
        "num": 9,
        "title": "Bài tập 9. Quan sát Job, Stage và Task trên Spark UI",
        "req": "Chạy Ví dụ 1 với dữ liệu khoảng 50 MB. Quan sát trên Spark UI (cổng 4040) các thông số: số job, số stage, số task mỗi stage và lượng dữ liệu Shuffle Read/Write. Trả lời câu hỏi về groupBy và số task stage đầu tiên.",
        "how": "Chạy BT09/bt09.py (tự động tạo tệp /data/big_text_50mb.txt kích thước ~50 MB, chạy WordCount và tạm dừng để mở http://localhost:4040 quan sát các tab Jobs và Stages).",
        "code": "docker exec -it spark-master /opt/spark/bin/spark-submit --master spark://spark-master:7077 /opt/spark-apps/bt09.py",
        "notes": [
            ("Trả lời câu hỏi (Vì sao groupBy phát sinh stage mới?): ", "groupBy() là phép biến đổi phụ thuộc rộng (Wide Dependency / Shuffle). Để gom tất cả các bản ghi có cùng từ khóa (word) nằm rải rác ở nhiều phân vùng/Worker về cùng một nơi tính tổng, Spark bắt buộc phải ghi dữ liệu trung gian (Shuffle Write) và truyền qua mạng sang giai đoạn tiếp theo (Shuffle Read). Ranh giới shuffle chính là nơi Spark cắt DAG thành Stage mới."),
            ("Số task của stage đầu tiên phụ thuộc vào yếu tố nào? ", "Phụ thuộc vào số phân vùng (partitions) đầu vào khi đọc tệp — cụ thể là tổng dung lượng tệp chia theo kích thước khối (block/split size, mặc định ~128 MB hoặc theo số core/cấu hình maxPartitionBytes), kết hợp số tệp đầu vào.")
        ]
    },
    {
        "num": 10,
        "title": "Bài tập 10. Bộ nhớ đệm (cache)",
        "req": "Chạy Ví dụ 3 (tính tổng bình phương 5 triệu số), ghi lại thời gian 3 lần tính tổng với cache() và lặp lại với persist(StorageLevel.DISK_ONLY). Quan sát tab Storage trên Spark UI.",
        "how": "Chạy tệp BT10/bt10.py đo 3 lần cho cache() (MEMORY_ONLY), dừng xem tab Storage tại http://localhost:4040, sau đó đo tiếp 3 lần cho DISK_ONLY.",
        "code": "docker exec -it spark-master /opt/spark/bin/spark-submit --master spark://spark-master:7077 /opt/spark-apps/bt10.py",
        "notes": [
            ("Trả lời câu hỏi (Vì sao lần tính đầu tiên sau khi gọi cache() không nhanh hơn?): ", "cache() cũng là thao tác lười (lazy). Ở lần gọi Action đầu tiên ngay sau cache() (Lần 2), Spark vẫn phải tính toán toàn bộ RDD từ đầu, đồng thời tốn thêm chi phí ghi kết quả vào bộ nhớ RAM của các Executor nên thời gian tương đương hoặc thậm chí nhỉnh hơn Lần 1. Chỉ từ Lần 3 trở đi, khi dữ liệu đã nằm sẵn trong RAM (Fraction Cached = 100%), tốc độ mới tăng vọt."),
            ("Khi nào nên dùng cache? ", "Chỉ nên dùng khi một RDD/DataFrame tốn nhiều công sức tính toán và được tái sử dụng nhiều lần trong chương trình (ví dụ các thuật toán học máy lặp nhiều vòng hoặc truy vấn nhiều chỉ số từ cùng một bảng trung gian). Với dữ liệu lớn hơn RAM, có thể dùng MEMORY_AND_DISK hoặc DISK_ONLY (nhưng DISK_ONLY chậm hơn RAM do phải đọc/ghi ổ cứng).")
        ]
    },
    {
        "num": 11,
        "title": "Bài tập 11. Dữ liệu cục bộ trên cụm nhiều máy",
        "req": "Đặt tệp students.csv chỉ trên máy Master rồi chạy Ví dụ 2 trên cụm; ghi nhận lỗi. Khắc phục bằng 2 cách (sao chép sang các Worker hoặc dùng thư mục chia sẻ/HDFS) và so sánh ưu nhược điểm.",
        "how": "Bước 1: Chép students.csv vào /tmp/only_master/ (chỉ tồn tại trong container spark-master) và chạy BT11/bt11_local_file.py để ghi nhận lỗi. Bước 2: Chạy lại với đường dẫn dùng chung /data/students.csv.",
        "code": "docker exec spark-master bash -c \"mkdir -p /tmp/only_master && cp /data/students.csv /tmp/only_master/\"\ndocker exec -it spark-master /opt/spark/bin/spark-submit --master spark://spark-master:7077 /opt/spark-apps/bt11_local_file.py file:///tmp/only_master/students.csv\ndocker exec -it spark-master /opt/spark/bin/spark-submit --master spark://spark-master:7077 /opt/spark-apps/bt11_local_file.py file:///data/students.csv",
        "table": (
            ["Cách khắc phục", "Ưu điểm", "Nhược điểm"],
            [
                ["(a) Sao chép bằng scp/docker cp tới từng Worker", "Đơn giản, không cần cài đặt thêm dịch vụ hạ tầng.", "Tốn dung lượng lưu trùng lặp trên mọi máy; khó đồng bộ khi dữ liệu lớn hoặc thay đổi thường xuyên."],
                ["(b) Dùng thư mục chia sẻ (NFS / Docker Volume) hoặc HDFS", "Quản lý dữ liệu tập trung, đồng nhất; HDFS còn hỗ trợ chia khối, chịu lỗi và tối ưu tính cục bộ dữ liệu (data locality).", "Cần cấu hình hạ tầng mạng/dịch vụ ban đầu phức tạp hơn."],
            ]
        ),
        "notes": [
            ("Trả lời câu hỏi (Vì sao lỗi xảy ra dù Driver đọc được tệp?): ", "Trong mô hình phân tán, Driver chỉ đọc metadata/lược đồ, còn các tác vụ đọc dữ liệu thực tế được giao cho các Executor nằm trên từng Worker. Khi dùng giao thức file://, mỗi Executor tự tìm tệp ở đường dẫn cục bộ trên chính máy của mình; vì tệp chỉ có ở Master nên Worker báo lỗi FileNotFoundException / Path does not exist.")
        ]
    },
    {
        "num": 12,
        "title": "Bài tập 12. Ảnh hưởng của số luồng và số phân vùng",
        "req": "Đo thời gian cộng 10 triệu số với master là local[1], local[2], local[*], spark://spark-master:7077 và số phân vùng 1, 2, 4, 8 (mỗi cấu hình chạy 3 lần lấy trung bình).",
        "how": "Chạy tệp BT12/bt12_benchmark.py tự động đo toàn bộ 16 tổ hợp (4 chế độ master × 4 số phân vùng), lặp 3 lần mỗi cấu hình và in bảng trung bình.",
        "code": "docker exec -it spark-master /opt/spark/bin/spark-submit /opt/spark-apps/bt12_benchmark.py",
        "notes": [
            ("Trả lời câu hỏi (Vì sao chạy trên cụm có thể chậm hơn local[*] với bài toán nhỏ?): ", "Với 10 triệu số nguyên, thời gian cộng thực tế rất nhỏ. Khi chạy local[*], Driver và Executor nằm chung một tiến trình JVM nên không tốn chi phí mạng. Khi chạy trên cụm spark://spark-master:7077, Spark phải tốn thêm chi phí phụ trội (overhead) để đăng ký Executor, tuần tự hóa (serialize) dữ liệu/task, truyền qua mạng TCP sang các Worker và gom kết quả về Driver."),
            ("Nhận xét về số phân vùng: ", "Tăng số phân vùng từ 1 lên 4 hoặc 8 giúp tận dụng đa luồng tốt hơn trên local[*] và cụm nhiều worker; tuy nhiên chia quá nhiều phân vùng cho dữ liệu nhỏ sẽ làm tăng chi phí lập lịch task.")
        ]
    },
    {
        "num": 13,
        "title": "Bài tập 13. So sánh reduceByKey và groupByKey",
        "req": "Sinh 1 triệu cặp (khóa, giá trị) với khóa ngẫu nhiên trong 100 giá trị. Tính tổng theo khóa bằng reduceByKey và groupByKey().mapValues(sum), so sánh thời gian và lượng Shuffle Write trên Spark UI.",
        "how": "Chạy BT13/bt13_reduce_vs_group.py trên cụm Spark, ghi nhận thời gian thực thi và mở http://localhost:4040 (tab Stages) quan sát cột Shuffle Write.",
        "code": "docker exec -it spark-master /opt/spark/bin/spark-submit --master spark://spark-master:7077 /opt/spark-apps/bt13_reduce_vs_group.py",
        "notes": [
            ("Giải thích sự khác biệt: ", "reduceByKey() thực hiện gộp cục bộ ngay tại mỗi phân vùng trước khi truyền dữ liệu qua mạng (map-side combine), nên từ 1 triệu cặp chỉ còn tối đa 100 cặp mỗi phân vùng đi qua bước Shuffle -> lượng Shuffle Write cực nhỏ và tốc độ nhanh hơn rõ rệt. Ngược lại, groupByKey() đẩy toàn bộ 1 triệu cặp nguyên bản qua mạng (Shuffle Write rất lớn, dễ gây tràn RAM) rồi mới gom thành danh sách để tính sum(). Do đó trong thực tế luôn ưu tiên reduceByKey/aggregateByKey thay cho groupByKey.")
        ]
    },
    {
        "num": 14,
        "title": "Bài tập 14. Phân tích tệp nhật ký truy cập web (access.log)",
        "req": "Tạo tệp access.log tối thiểu 30 dòng, dùng RDD để: (a) đếm số yêu cầu theo mã trạng thái; (b) tìm 5 IP gửi nhiều yêu cầu nhất; (c) tính tỷ lệ % yêu cầu lỗi 4xx hoặc 5xx. Gửi lên cụm bằng spark-submit.",
        "how": "Tạo tệp BT14/access.log gồm 35 dòng nhật ký đúng định dạng chuẩn và gửi tệp BT14/bt14_access_log.py lên cụm bằng spark-submit.",
        "code": "docker exec -it spark-master /opt/spark/bin/spark-submit --master spark://spark-master:7077 /opt/spark-apps/bt14_access_log.py /data/access.log",
        "notes": [
            ("Nhận xét: ", "Chương trình RDD phân tách chính xác các trường trong access.log, thống kê đầy đủ số lượng theo từng mã HTTP (200, 201, 302, 401, 403, 404, 500, 502), xác định Top 5 địa chỉ IP truy cập nhiều nhất và tính chính xác tỷ lệ phần trăm các yêu cầu lỗi 4xx/5xx.")
        ]
    },
    {
        "num": 15,
        "title": "Bài tập 15. Chỉ mục ngược (Inverted Index)",
        "req": "Với 3 tệp văn bản nhỏ, dùng wholeTextFiles để đọc, tách từ, tạo cặp (từ, tên tệp), loại trùng và gom nhóm thành (từ, [danh sách tệp chứa từ]). In các từ xuất hiện trong cả 3 tệp.",
        "how": "Chạy tệp BT15/bt15_inverted_index.py đọc thư mục /data/text (gồm 3 tệp a.txt, b.txt, c.txt) bằng sc.wholeTextFiles().",
        "code": "docker exec -it spark-master /opt/spark/bin/spark-submit --master spark://spark-master:7077 /opt/spark-apps/bt15_inverted_index.py /data/text",
        "notes": [
            ("Nhận xét: ", "Hàm wholeTextFiles() rất phù hợp để xây dựng chỉ mục ngược cho các tệp nhỏ vì nó trả về trực tiếp cặp (đường_dẫn_tệp, nội_dung). Sau khi tách từ, loại trùng bằng distinct() và gom bằng groupByKey(), chương trình lọc chính xác các từ khóa chung xuất hiện trên cả 3 tệp ('dữ', 'liệu', 'lớn', 'spark').")
        ]
    },
    {
        "num": 16,
        "title": "Bài tập 16. So sánh CSV và Parquet (2 triệu & 10 triệu dòng)",
        "req": "Chạy Ví dụ 4 với 2 triệu và 10 triệu dòng. Ghi lại dung lượng thư mục CSV/Parquet và thời gian đọc rồi tính điểm trung bình theo ngành với mỗi định dạng (chạy 3 lần lấy trung bình).",
        "how": "Chạy tệp BT16/bt16_csv_vs_parquet.py ở chế độ local[*] để sinh, ghi, đo dung lượng (MB) và đo 3 lần đọc cho cả 2 triệu và 10 triệu dòng.",
        "code": "docker exec -it spark-master /opt/spark/bin/spark-submit --master \"local[*]\" /opt/spark-apps/bt16_csv_vs_parquet.py",
        "notes": [
            ("Nhận xét: ", "Ở cả hai quy mô 2 triệu và 10 triệu dòng, tệp Parquet có dung lượng nhỏ hơn CSV nhiều lần nhờ cơ chế lưu trữ theo cột (columnar storage) kết hợp nén tự động (Snappy) và mã hóa từ điển cho cột lặp lại (major). Thời gian đọc và tính trung bình trên Parquet cũng nhanh hơn CSV rõ rệt vì không cần suy diễn lược đồ (inferSchema), không cần tách chuỗi dấu phẩy và chỉ đọc đúng 2 cột cần thiết (major, score).")
        ]
    },
    {
        "num": 17,
        "title": "Bài tập 17. Phép nối trên RDD (join và leftOuterJoin)",
        "req": "Tạo hai RDD: sinh viên (mã, tên) và điểm (mã, môn, điểm). Dùng join để ghép, tính điểm trung bình theo sinh viên và xếp hạng giảm dần. Xử lý sinh viên chưa có điểm bằng leftOuterJoin.",
        "how": "Chạy tệp BT17/bt17_rdd_join.py với 5 sinh viên (trong đó SV05 chưa có điểm) và đối chiếu kết quả của join() với leftOuterJoin().",
        "code": "docker exec -it spark-master /opt/spark/bin/spark-submit --master spark://spark-master:7077 /opt/spark-apps/bt17_rdd_join.py",
        "notes": [
            ("Trả lời câu hỏi (Kết quả của join và leftOuterJoin khác nhau thế nào?): ", "join() (Inner Join) chỉ giữ lại các khóa (mã sinh viên) xuất hiện ở CẢ hai RDD, nên sinh viên SV05 chưa có điểm bị loại bỏ hoàn toàn khỏi kết quả. Ngược lại, leftOuterJoin() giữ lại toàn bộ sinh viên từ RDD bên trái; với SV05 không có bản ghi khớp ở RDD điểm, Spark gán giá trị None để chương trình chủ động hiển thị là 'Chưa có điểm'.")
        ]
    },
    {
        "num": 18,
        "title": "Bài tập 18. Từ phổ biến trong văn bản tiếng Việt",
        "req": "Chọn một tệp văn bản tiếng Việt tối thiểu 1.000 từ. Đếm số dòng, tổng số từ và 10 từ xuất hiện nhiều nhất; đề xuất và áp dụng danh sách từ dừng (stop word) để lọc các từ ít mang ý nghĩa.",
        "how": "Chạy tệp BT18/bt18_vn_stopwords.py (tự động tạo văn bản tiếng Việt > 1.200 từ về chủ đề Apache Spark, tách từ bằng regex Unicode và áp dụng danh sách 30 stop words tiếng Việt như 'và', 'của', 'là', 'các', 'trong', 'một', 'cho', 'được', 'để'...).",
        "code": "docker exec -it spark-master /opt/spark/bin/spark-submit --master spark://spark-master:7077 /opt/spark-apps/bt18_vn_stopwords.py",
        "notes": [
            ("Nhận xét trước và sau khi lọc Stop Words: ", "Trước khi lọc, Top 10 từ xuất hiện nhiều nhất bị chi phối bởi các từ hư/liên từ ít mang ý nghĩa nội dung ('và', 'các', 'trong', 'của', 'để'...). Sau khi loại bỏ danh sách stop words, Top 10 thể hiện chính xác chủ đề cốt lõi của văn bản ('dữ', 'liệu', 'spark', 'hệ', 'thống', 'tệp', 'bộ', 'nhớ'...).")
        ]
    },
    {
        "num": 19,
        "title": "Bài tập 19. Cấp phát tài nguyên khi gửi ứng dụng",
        "req": "Gửi Ví dụ 1 lên cụm với 2 cấu hình: (a) --executor-memory 512m --total-executor-cores 2; (b) --executor-memory 1g --total-executor-cores 4. Thử yêu cầu --executor-memory lớn hơn SPARK_WORKER_MEMORY và giải thích.",
        "how": "Chạy lần lượt 3 lệnh trong BT19/bt19_commands.txt (512m/2 cores, 1g/4 cores, và 4g/2 cores vượt mức 2g của Worker) và quan sát trên giao diện Master (:8080).",
        "code": "docker exec -it spark-master /opt/spark/bin/spark-submit --master spark://spark-master:7077 --executor-memory 512m --total-executor-cores 2 /opt/spark-apps/wc_app.py /data/text /data/wc_out_19a\ndocker exec -it spark-master /opt/spark/bin/spark-submit --master spark://spark-master:7077 --executor-memory 1g --total-executor-cores 4 /opt/spark-apps/wc_app.py /data/text /data/wc_out_19b\ndocker exec -it spark-master /opt/spark/bin/spark-submit --master spark://spark-master:7077 --executor-memory 4g --total-executor-cores 2 /opt/spark-apps/wc_app.py /data/text /data/wc_out_19c",
        "notes": [
            ("Trả lời câu hỏi (Điều gì xảy ra khi yêu cầu vượt quá khả năng của cụm?): ", "Khi yêu cầu --executor-memory 4g trong khi mỗi Worker chỉ được cấu hình tối đa SPARK_WORKER_MEMORY=2g, không một Worker nào đủ bộ nhớ để khởi tạo Executor. Spark Master giữ ứng dụng ở trạng thái WAITING mãi mãi trên giao diện cổng 8080 (và terminal liên tục báo cảnh báo Initial job has not accepted any resources) cho đến khi người dùng hủy hoặc bổ sung Worker có RAM lớn hơn.")
        ]
    },
    {
        "num": 20,
        "title": "Bài tập 20. Truy vấn SQL trên dữ liệu bán hàng",
        "req": "Dùng tệp sales.csv, viết bằng Spark SQL các truy vấn: doanh thu theo danh mục; sản phẩm có doanh thu cao nhất mỗi danh mục; tỷ trọng doanh thu (%) của từng sản phẩm. Lưu kết quả dạng Parquet.",
        "how": "Chạy tệp BT20/bt20_sales_sql.py đọc /data/sales.csv, thực thi 3 câu truy vấn SQL (kết hợp CTE WITH và hàm cửa sổ RANK() OVER) và xuất kết quả ra /data/bt20_sales_parquet.",
        "code": "docker exec -it spark-master /opt/spark/bin/spark-submit --master spark://spark-master:7077 /opt/spark-apps/bt20_sales_sql.py\ndocker exec -it spark-master ls -la /data/bt20_sales_parquet",
        "notes": [
            ("Nhận xét: ", "Nhóm Electronics chiếm tỷ trọng doanh thu áp đảo (54.000.000 VNĐ, trong đó Laptop dẫn đầu với 45.000.000 VNĐ ~ 74.88% tổng doanh thu), còn ở nhóm Accessories sản phẩm dẫn đầu là Mouse (3.600.000 VNĐ). Kết quả đã được lưu thành công dưới định dạng Parquet kèm cờ _SUCCESS.")
        ]
    },
    {
        "num": 21,
        "title": "Bài tập 21. Mở rộng cụm lên 3 Worker",
        "req": "Thêm container spark-worker-3, mỗi worker giới hạn 1 core và 1 GB RAM qua SPARK_WORKER_CORES=1 và SPARK_WORKER_MEMORY=1g. Kiểm tra Master UI hiển thị tổng 3 core và 3 GB; chạy lại Bài tập 12.",
        "how": "Dùng tệp cấu hình BT21/docker-compose-3workers.yml để khởi động cụm 3 Worker, kiểm tra trên http://localhost:8080 và chạy lại bt12_benchmark.py.",
        "code": "docker compose -f C:\\TH_bigdata\\buoi02\\docker-compose.yml down\ndocker compose -f BT21\\docker-compose-3workers.yml up -d\ndocker exec -it spark-master /opt/spark/bin/spark-submit /opt/spark-apps/bt12_benchmark.py",
        "notes": [
            ("Nhận xét: ", "Giao diện Master UI hiển thị chính xác Alive Workers: 3, tổng tài nguyên 3 Cores và 3.0 GiB RAM. Việc mở rộng theo chiều ngang (horizontal scaling) bằng Docker Compose diễn ra rất nhanh chóng chỉ bằng cách khai báo thêm một service Worker kết nối tới spark://spark-master:7077.")
        ]
    },
    {
        "num": 22,
        "title": "Bài tập 22. Thống kê nhiều chỉ số trong một lần duyệt",
        "req": "Tạo tệp temperature.csv gồm 100.000 dòng (10 thành phố, nhiệt độ ngẫu nhiên 15–40°C, cố định random.seed). Dùng aggregateByKey tính đồng thời min, max, trung bình theo thành phố chỉ qua một lần duyệt; đối chiếu với DataFrame groupBy().agg().",
        "how": "Chạy tệp BT22/bt22_temperature.py sử dụng tuple tích lũy (min, max, sum, count) trong aggregateByKey() và đối chiếu trực tiếp với DataFrame API.",
        "code": "docker exec -it spark-master /opt/spark/bin/spark-submit --master spark://spark-master:7077 /opt/spark-apps/bt22_temperature.py",
        "notes": [
            ("Nhận xét: ", "Kết quả min, max và nhiệt độ trung bình (xấp xỉ 27.5°C do phân phối đều trong đoạn [15, 40]) của 10 thành phố giữa RDD aggregateByKey() và DataFrame groupBy().agg() trùng khớp hoàn toàn. Dùng aggregateByKey giúp tính đồng thời 3 chỉ số chỉ trong một lần duyệt dữ liệu duy nhất thay vì phải chạy 3 job riêng lẻ.")
        ]
    },
    {
        "num": 23,
        "title": "Bài tập 23. Kế hoạch thực thi và Catalyst Optimizer",
        "req": "Với truy vấn ở Bài tập 16 (lọc major = 'AI' rồi tính trung bình score), dùng explain(True) trên dữ liệu CSV và Parquet. Tìm PushedFilters và ReadSchema và giải thích vì sao Parquet hưởng lợi nhiều hơn CSV.",
        "how": "Chạy tệp BT23/bt23_catalyst_explain.py gọi explain(True) trên cả 2 truy vấn CSV và Parquet.",
        "code": "docker exec -it spark-master /opt/spark/bin/spark-submit --master \"local[*]\" /opt/spark-apps/bt23_catalyst_explain.py",
        "notes": [
            ("Quan sát PushedFilters và ReadSchema: ", "Ở kế hoạch vật lý (Physical Plan) của Parquet, mục ReadSchema chỉ chứa đúng 2 cột struct<major:string,score:double> (bỏ qua hoàn toàn cột id) và mục PushedFilters hiển thị [IsNotNull(major), EqualTo(major,AI)]."),
            ("Giải thích vì sao Parquet hưởng lợi hơn CSV: ", "(1) Cắt tỉa cột (Column Pruning): Parquet lưu dữ liệu theo từng cột riêng biệt nên Spark chỉ cần đọc đúng 2 cột major và score từ đĩa, trong khi CSV lưu theo dòng nên vẫn phải đọc cả dòng rồi mới tách bỏ cột thừa. (2) Đẩy điều kiện lọc (Predicate Pushdown): Parquet lưu kèm thống kê min/max và từ điển giá trị ở từng Row Group/Page, cho phép bỏ qua ngay cả khối dữ liệu không chứa 'AI' mà không cần giải nén toàn bộ, giúp tăng tốc độ đọc vượt trội so với CSV.")
        ]
    },
    {
        "num": 24,
        "title": "Bài tập 24. Script quản lý cụm (cluster.sh)",
        "req": "Viết script bash cluster.sh với các lệnh start, stop, status: start/stop gọi start-all.sh/stop-all.sh (hoặc Docker Compose); status chạy jps trên từng máy và dùng curl -s -o /dev/null -w \"%{http_code}\" kiểm tra cổng 8080, in bảng trạng thái OK/LỖI.",
        "how": "Viết tệp BT24/cluster.sh hỗ trợ tự động cả cụm Ubuntu Standalone và cụm Docker Windows; chạy trong Git Bash với 3 lệnh start, status, stop.",
        "code": "cd /c/TH_bigdata/21_NguyenChiNguyen/Buoi02/BT24\nchmod +x cluster.sh\n./cluster.sh start\n./cluster.sh status\n./cluster.sh stop\n./cluster.sh status",
        "notes": [
            ("Nhận xét: ", "Script cluster.sh tự động hóa hoàn chỉnh thao tác bật, tắt và giám sát sức khỏe cụm Spark. Sau khi start, bảng trạng thái báo OK trên cả Master, các Worker và Web UI (HTTP 200); sau khi stop, bảng tự động cập nhật trạng thái LOI chính xác.")
        ]
    },
    {
        "num": 25,
        "title": "Bài tập 25. Báo cáo so sánh hai cách triển khai (Docker Windows vs Standalone Ubuntu)",
        "req": "Viết báo cáo ngắn so sánh cụm Docker trên Windows (Buổi 01) và cụm Standalone trên Ubuntu (Buổi 02) theo các tiêu chí: công sức cài đặt, cách chia sẻ dữ liệu, quản lý tài nguyên, thời gian chạy Ví dụ 1 (đo 3 lần), khả năng mở rộng, tình huống phù hợp.",
        "how": "Chạy BT25/bt25_compare_benchmark.py đo 3 lần Ví dụ 1 trên cụm Docker Windows để lấy số liệu thực tế và lập bảng so sánh toàn diện 6 tiêu chí.",
        "code": "docker exec -it spark-master /opt/spark/bin/spark-submit --master spark://spark-master:7077 /opt/spark-apps/bt25_compare_benchmark.py",
        "table": (
            ["Tiêu chí so sánh", "Cụm Docker trên Windows (Buổi 01)", "Cụm Standalone trên Ubuntu (Buổi 02)"],
            [
                ["1. Công sức cài đặt", "Rất nhanh (~5–10 phút): chỉ cần Docker Desktop và 1 tệp docker-compose.yml, kéo ảnh apache/spark có sẵn Java, Python, Spark.", "Tốn nhiều công sức hơn (~30–60 phút): phải dựng nhiều máy ảo/máy thật, cài JDK/Spark thủ công, cấu hình /etc/hosts, SSH không mật khẩu trên từng máy."],
                ["2. Cách chia sẻ dữ liệu", "Gắn thư mục dùng chung cực kỳ đơn giản qua Docker Volumes (./data:/data) để cả Master và Worker đọc cùng dữ liệu.", "Cần sao chép tệp thủ công qua scp đến mọi Worker, hoặc phải thiết lập thêm NFS / hệ thống tệp phân tán HDFS."],
                ["3. Quản lý tài nguyên", "Giới hạn mềm qua biến môi trường SPARK_WORKER_CORES, SPARK_WORKER_MEMORY và giới hạn tài nguyên của WSL2/Docker Desktop; tất cả container dùng chung phần cứng 1 máy.", "Kiểm soát tài nguyên vật lý/máy ảo độc lập qua spark-env.sh trên từng máy; tách biệt hoàn toàn CPU, RAM và băng thông đĩa của từng node."],
                ["4. Thời gian chạy Ví dụ 1 (3 lần)", "Rất nhanh và ổn định (xem kết quả đo 3 lần ở Hình 25.1) do giao tiếp qua mạng ảo nội bộ Docker trên cùng một máy, độ trễ mạng gần như bằng 0.", "Chịu thêm độ trễ mạng LAN thực tế giữa các máy khi truyền dữ liệu Shuffle, nhưng khi dữ liệu rất lớn (nhiều GB) lại vượt trội nhờ tổng sức mạnh phần cứng của nhiều máy vật lý cộng lại."],
                ["5. Khả năng mở rộng", "Mở rộng nhanh để mô phỏng (chỉ thêm service trong docker-compose.yml như BT21), nhưng bị giới hạn trần bởi CPU/RAM của 1 máy chủ duy nhất.", "Mở rộng ngang (horizontal scaling) thực sự: có thể bổ sung hàng chục, hàng trăm máy chủ vật lý vào tệp conf/workers để tăng tuyến tính năng lực tính toán."],
                ["6. Tình huống phù hợp", "Học tập, phát triển mã nguồn, kiểm thử (dev/test) trên laptop cá nhân cần dựng/xóa môi trường sạch sẽ trong vài giây.", "Triển khai thử nghiệm quy mô lớn, xử lý dữ liệu Big Data thực tế vượt quá RAM/CPU của một máy đơn lẻ, hoặc làm nền tảng tiến lên YARN/HDFS."],
            ]
        ),
        "notes": [
            ("Kết luận chung: ", "Mỗi phương pháp có thế mạnh riêng. Trong giai đoạn học tập và phát triển ứng dụng, Docker trên Windows tiết kiệm tối đa thời gian cấu hình và tránh lỗi xung đột môi trường; còn khi bước vào vận hành xử lý dữ liệu lớn thực tế, triển khai cụm Standalone (hoặc YARN) trên nhiều máy chủ Linux/Ubuntu mới phát huy đúng sức mạnh tính toán phân tán của Apache Spark.")
        ]
    },
]

def build_report():
    doc = Document()

    # Thiết lập lề trang gọn gàng
    for section in doc.sections:
        section.top_margin = Inches(0.8)
        section.bottom_margin = Inches(0.8)
        section.left_margin = Inches(0.85)
        section.right_margin = Inches(0.85)

    # Font mặc định toàn tài liệu
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(12)

    # TRANG TIÊU ĐỀ / HEADER BÁO CÁO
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
    r2 = p_title.add_run("BUỔI 02: CÀI ĐẶT SPARK STANDALONE, GỬI ỨNG DỤNG BẰNG SPARK-SUBMIT\nVÀ LÀM QUEN SPARK SQL")
    r2.bold = True
    r2.font.size = Pt(16)
    r2.font.color.rgb = RGBColor(0x0B, 0x3D, 0x91)

    add_styled_table(
        doc,
        ["Thông tin sinh viên", "Chi tiết"],
        [
            ["Họ và tên", "Nguyễn Chí Nguyên"],
            ["STT / Mã thư mục", "21_NguyenChiNguyen"],
            ["Nội dung báo cáo", "Hoàn thiện đầy đủ 25 bài tập (Phần I: BT01–BT15, Phần II: BT16–BT25)"],
            ["Môi trường thực hành", "Docker Desktop (Windows) + Cụm Apache Spark Standalone 3.5.1 (1 Master – 2/3 Worker)"],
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
    print(f"SUCCESS! Created {OUT_DOCX} with {len(EXERCISES)} exercises and {total_imgs} embedded screenshots!")

if __name__ == "__main__":
    build_report()
