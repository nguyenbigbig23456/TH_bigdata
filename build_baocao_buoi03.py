import os
import glob
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

BASE_DIR = r"C:\TH_bigdata\21_NguyenChiNguyen\Buoi03"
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
        "title": "Bài tập 1. Kiểm tra cấu hình mạng của cụm",
        "req": "Trên mỗi máy, chạy hostname và ip addr. Dùng ping -c 3 để kiểm tra kết nối giữa hadoop-master, hadoop-slave1 và hadoop-slave2 theo tên máy.",
        "how": "Chạy kịch bản BT01/bt01_network.sh kiểm tra tên máy, IP và ping -c 3 theo tên miền nội bộ giữa 3 node.",
        "code": "hostname && ip -4 addr show eth0\nping -c 3 hadoop-slave1 && ping -c 3 hadoop-slave2",
        "notes": [("Nhận xét: ", "Cả 3 máy (hadoop-master, hadoop-slave1, hadoop-slave2) phân giải tên miền nội bộ chính xác và ping thông suốt 100% (0% packet loss).")]
    },
    {
        "num": 2,
        "title": "Bài tập 2. Kiểm tra các tiến trình Hadoop bằng jps",
        "req": "Sau khi chạy start-dfs.sh và start-yarn.sh, dùng lệnh jps trên từng máy để liệt kê tiến trình Java và lập bảng phân bố.",
        "how": "Chạy BT02/bt02_jps.sh liệt kê tiến trình JVM trên cả 3 node.",
        "code": "jps\nssh hadoop-slave1 jps\nssh hadoop-slave2 jps",
        "table": (
            ["Máy (Node)", "Vai trò", "Các tiến trình Java đang chạy (jps)"],
            [
                ["hadoop-master", "Master", "NameNode, SecondaryNameNode, ResourceManager, Master (Spark)"],
                ["hadoop-slave1", "Slave 1", "DataNode, NodeManager, Worker (Spark)"],
                ["hadoop-slave2", "Slave 2", "DataNode, NodeManager, Worker (Spark)"],
            ]
        ),
        "notes": [("Nhận xét: ", "Đầy đủ các tiến trình HDFS, YARN và Spark trên đúng vai trò Master/Slave, không có tiến trình nào bị thiếu.")]
    },
    {
        "num": 3,
        "title": "Bài tập 3. Thao tác cơ bản với HDFS",
        "req": "Thực hiện lần lượt các lệnh: mkdir, put, ls, cat, get trên HDFS và ghi lại kết quả.",
        "how": "Chạy tệp BT03/bt03_hdfs_basic.sh trên hadoop-master.",
        "code": "hdfs dfs -mkdir -p /user/hadoopuser/input\nhdfs dfs -put -f ~/spark-3.5.3/input.txt /user/hadoopuser/input/\nhdfs dfs -ls /user/hadoopuser/input\nhdfs dfs -cat /user/hadoopuser/input/input.txt\nhdfs dfs -get -f /user/hadoopuser/input/input.txt ~/input_copy.txt",
        "notes": [("Nhận xét: ", "Các thao tác tạo thư mục, đẩy tệp lên HDFS, liệt kê, đọc nội dung và tải tệp ngược về máy cục bộ đều thực hiện thành công.")]
    },
    {
        "num": 4,
        "title": "Bài tập 4. Báo cáo dung lượng HDFS",
        "req": "Chạy hdfs dfsadmin -report, ghi lại số DataNode sống (live), dung lượng cấu hình, đã dùng và còn lại; đối chiếu trang cổng 9870.",
        "how": "Chạy lệnh hdfs dfsadmin -report và kiểm tra giao diện web NameNode tại http://localhost:9870.",
        "code": "hdfs dfsadmin -report",
        "notes": [("Nhận xét: ", "Báo cáo ghi nhận chính xác Live datanodes (2) gồm hadoop-slave1 và hadoop-slave2, khớp hoàn toàn với thông tin hiển thị trên NameNode Web UI (cổng 9870).")]
    },
    {
        "num": 5,
        "title": "Bài tập 5. Quan sát việc lưu trữ block",
        "req": "Chạy hdfs fsck /user/hadoopuser/input -files -blocks -locations; cho biết tệp chia làm mấy block, mấy bản sao, nằm ở đâu và có khớp dfs.replication không.",
        "how": "Chạy BT05/bt05_fsck.sh trên tệp input.txt đã tải ở Bài tập 3.",
        "code": "hdfs fsck /user/hadoopuser/input -files -blocks -locations",
        "notes": [
            ("Trả lời: ", "Vì kích thước tệp input.txt nhỏ hơn 128 MB nên tệp chỉ chiếm 1 block duy nhất. Block này có đúng 2 bản sao (Live_repl=2), phân bố trên 2 máy DataNode là hadoop-slave1 và hadoop-slave2 — khớp chính xác với cấu hình dfs.replication = 2 trong hdfs-site.xml. Trạng thái hệ thống tệp là HEALTHY.")
        ]
    },
    {
        "num": 6,
        "title": "Bài tập 6. Kiểm tra YARN bằng WordCount MapReduce",
        "req": "Chạy WordCount MapReduce mẫu có sẵn trên YARN, xem kết quả bằng hdfs dfs -cat và kiểm tra trên giao diện YARN (8088).",
        "how": "Chạy BT06/bt06_yarn_mr.sh và kiểm tra danh sách ứng dụng FINISHED trên YARN.",
        "code": "yarn jar $HADOOP_HOME/share/hadoop/mapreduce/hadoop-mapreduce-examples-3.3.6.jar wordcount /user/hadoopuser/input /user/hadoopuser/out_mr\nhdfs dfs -cat /user/hadoopuser/out_mr/part-r-00000",
        "notes": [("Nhận xét: ", "Nhờ đã cấu hình mapreduce.framework.name=yarn trong mapred-site.xml và yarn.nodemanager.aux-services=mapreduce_shuffle trong yarn-site.xml, job MapReduce chạy phân tán thực sự trên YARN và hoàn tất với trạng thái SUCCEEDED.")]
    },
    {
        "num": 7,
        "title": "Bài tập 7. Các giao diện web của cụm",
        "req": "Lập bảng các giao diện web của cụm (9870, 8088, 8080, 8081) và giải thích vì sao Spark Standalone không xuất hiện trên trang ResourceManager (8088).",
        "how": "Kiểm tra HTTP 200 cho tất cả các cổng dịch vụ Web UI trên cụm và tổng hợp bảng đối chiếu.",
        "table": (
            ["Tên dịch vụ", "Cổng mặc định", "Máy chạy", "Thông tin chính hiển thị"],
            [
                ["NameNode (HDFS)", "9870", "hadoop-master", "Dung lượng HDFS, số Live/Dead DataNode, duyệt cây thư mục HDFS"],
                ["ResourceManager (YARN)", "8088", "hadoop-master", "Active NodeManagers, tài nguyên RAM/vCore, các ứng dụng MapReduce & Spark trên YARN"],
                ["Spark Master (Standalone)", "8080", "hadoop-master", "Alive Workers, tổng Core/Memory, các ứng dụng Spark Standalone đang/đã chạy"],
                ["Spark Worker", "8081", "hadoop-slave1, slave2", "Tài nguyên cục bộ của Worker, danh sách Executor và log stdout/stderr"],
            ]
        ),
        "notes": [
            ("Giải thích vì sao Spark Standalone không xuất hiện ở cổng 8088: ", "Khi chạy chế độ Standalone (--master spark://hadoop-master:7077), Spark sử dụng trình quản lý cụm riêng của chính nó (Spark Master ở cổng 7077/8080) để cấp phát Executor trên các Spark Worker mà không đi qua YARN ResourceManager. Do đó YARN không hề quản lý hay ghi nhận ứng dụng này trên trang 8088.")
        ]
    },
    {
        "num": 8,
        "title": "Bài tập 8. PySpark tương tác trên cụm",
        "req": "Chạy pyspark --master spark://<master>:7077, đọc input.txt, đếm số dòng và số từ, thoát bằng exit() và kiểm tra trên Spark Master UI.",
        "how": "Khởi động PySpark shell kết nối tới Spark Master, đếm dòng bằng count() và đếm từ bằng flatMap(split).count().",
        "code": "$SPARK_HOME/bin/pyspark --master spark://hadoop-master:7077\nrdd = sc.textFile(\"/home/hadoopuser/spark-3.5.3/input.txt\")\nprint(\"So dong:\", rdd.count())\nprint(\"So tu:\", rdd.flatMap(lambda line: line.split()).count())",
        "notes": [("Nhận xét: ", "Phiên tương tác PySpark kết nối trực tiếp vào cụm Standalone, trả về chính xác số dòng (3) và số từ (26), đồng thời ghi nhận ứng dụng PySparkShell trong Completed Applications trên cổng 8080.")]
    },
    {
        "num": 9,
        "title": "Bài tập 9. Giới hạn tài nguyên khi chạy spark-submit",
        "req": "Chạy lại wordCount.py bằng spark-submit với --executor-memory 512m --total-executor-cores 2; ghi nhận số executor, số core và thời gian chạy.",
        "how": "Chạy BT09/bt09_submit_limit.sh và đo thời gian thực thi.",
        "code": "$SPARK_HOME/bin/spark-submit --master spark://hadoop-master:7077 \\\n  --executor-memory 512m --total-executor-cores 2 \\\n  /home/hadoopuser/wordCount.py /home/hadoopuser/spark-3.5.3/input.txt",
        "notes": [("Nhận xét: ", "Tham số --total-executor-cores 2 và --executor-memory 512m giới hạn chính xác tài nguyên Spark xin từ cụm (2 executor trên 2 worker, mỗi executor 1 core và 512 MB RAM), tránh tình trạng một ứng dụng chiếm hết toàn bộ tài nguyên của cụm.")]
    },
    {
        "num": 10,
        "title": "Bài tập 10. Dừng cụm đúng thứ tự",
        "req": "Dừng cụm theo thứ tự ngược với lúc khởi động (Spark Worker -> Spark Master -> YARN -> HDFS), kiểm tra bằng jps và giải thích.",
        "how": "Chạy BT10/bt10_stop_cluster.sh rồi kiểm tra jps trên cả 3 node.",
        "code": "ssh hadoop-slave1 \"$SPARK_HOME/sbin/stop-worker.sh\"\nssh hadoop-slave2 \"$SPARK_HOME/sbin/stop-worker.sh\"\n$SPARK_HOME/sbin/stop-master.sh\nstop-yarn.sh && stop-dfs.sh",
        "notes": [
            ("Giải thích vì sao cần dừng theo thứ tự ngược: ", "Các tầng xử lý phía trên (Spark, YARN) phụ thuộc vào tầng lưu trữ bên dưới (HDFS) để ghi kết quả và log. Nếu tắt HDFS trước khi tắt Spark/YARN, các ứng dụng đang chạy sẽ bị lỗi ghi tệp đột ngột, dễ gây hỏng dữ liệu hoặc mất log. Vì vậy luôn phải dừng tầng trên (Spark -> YARN) trước rồi mới dừng HDFS sau cùng.")
        ]
    },
    {
        "num": 11,
        "title": "Bài tập 11. Đọc dữ liệu đầu vào từ HDFS vs Cục bộ",
        "req": "So sánh chạy wordCount.py đọc từ hdfs://hadoop-master:9000/user/hadoopuser/input/input.txt với đường dẫn cục bộ file:// chỉ có trên Master.",
        "how": "Chạy BT11/bt11_hdfs_vs_local.sh cho cả 2 trường hợp và đối chiếu kết quả.",
        "code": "# Thành công:\nspark-submit --master spark://hadoop-master:7077 wordCount.py hdfs://hadoop-master:9000/user/hadoopuser/input/input.txt\n# Lỗi (chỉ có trên Master):\nspark-submit --master spark://hadoop-master:7077 wordCount.py file:///tmp/only_master_input.txt",
        "notes": [
            ("Giải thích & Kết luận: ", "Với đường dẫn file://, mỗi Executor trên Worker tự tìm tệp trên ổ đĩa cục bộ của chính máy đó nên báo lỗi FileNotFoundException khi tệp chỉ đặt ở Master. Ngược lại, khi đặt dữ liệu trên HDFS (hdfs://...), mọi Worker đều truy cập được dữ liệu phân tán một cách trong suốt và tận dụng được cơ chế Data Locality. Do đó, khi chạy trên cụm nhiều máy, luôn ưu tiên lưu dữ liệu đầu vào/đầu ra trên HDFS.")
        ]
    },
    {
        "num": 12,
        "title": "Bài tập 12. Chạy Spark trên YARN (client vs cluster)",
        "req": "Chạy wordCount.py với --master yarn ở hai chế độ --deploy-mode client và --deploy-mode cluster; lập bảng so sánh với Standalone.",
        "how": "Chạy BT12/bt12_spark_yarn.sh và quan sát trên YARN ResourceManager (cổng 8088).",
        "table": (
            ["Tiêu chí", "YARN (client)", "YARN (cluster)", "Spark Standalone"],
            [
                ["Nơi chạy Driver", "Ngay tại máy gửi lệnh (client/master)", "Bên trong ApplicationMaster trên 1 Worker", "Tại máy gửi lệnh (mặc định client)"],
                ["Nơi xem kết quả / log", "In trực tiếp ra màn hình terminal hiện tại", "Xem qua yarn logs -applicationId <id> hoặc Web UI 8088", "In trực tiếp ra terminal hoặc Web UI 8080"],
                ["Cổng giao diện quản lý", "8088 (YARN ResourceManager)", "8088 (YARN ResourceManager)", "8080 (Spark Master)"],
                ["Tình huống phù hợp", "Gỡ lỗi, chạy tương tác (Jupyter/PySpark shell)", "Chạy thực tế (production) để giảm tải cho máy gửi lệnh", "Cụm chỉ dùng riêng Spark, không cần Hadoop YARN"],
            ]
        ),
        "notes": [("Nhận xét: ", "Cả hai chế độ client và cluster trên YARN đều hoàn tất thành công với trạng thái SUCCEEDED và được quản lý tập trung tại cổng 8088.")]
    },
    {
        "num": 13,
        "title": "Bài tập 13. Khả năng chịu lỗi của HDFS",
        "req": "Tải tệp 100 MB (replication=2), dừng DataNode trên slave2, kiểm tra report/fsck, đọc tệp bằng cat, sau đó khởi động lại DataNode và kiểm tra khôi phục.",
        "how": "Chạy kịch bản thử nghiệm BT13/bt13_hdfs_fault_tolerance.sh theo đúng 5 bước (a)–(e).",
        "notes": [
            ("Nhận xét: ", "Khi dừng DataNode trên hadoop-slave2, HDFS ghi nhận ngay Live datanodes giảm từ 2 xuống 1 và báo Under-replicated blocks (thiếu bản sao). Tuy nhiên, người dùng vẫn đọc được toàn vẹn tệp bằng hdfs dfs -cat nhờ bản sao dự phòng còn lại trên hadoop-slave1. Sau khi bật lại DataNode slave2, NameNode tự động nhận diện lại và khôi phục trạng thái HEALTHY với đủ 2 bản sao.")
        ]
    },
    {
        "num": 14,
        "title": "Bài tập 14. Kích thước block và hệ số sao lưu",
        "req": "Tạo tệp 300 MB, tải lên HDFS với block size 32 MB và mặc định (128 MB), kiểm tra số block bằng fsck, sau đó dùng setrep -w 1 giảm bản sao xuống 1 và thảo luận đánh đổi.",
        "how": "Chạy BT14/bt14_blocksize_setrep.sh kiểm chứng số lượng block và hệ số sao lưu.",
        "notes": [
            ("Kết quả fsck: ", "Cùng tệp 300 MB: với block size 32 MB HDFS chia thành 10 block (9 block 32 MB + 1 block 12 MB); với mặc định 128 MB HDFS chỉ chia thành 3 block (2 block 128 MB + 1 block 44 MB). Sau lệnh hdfs dfs -setrep -w 1, Average block replication giảm từ 2.0 xuống 1.0."),
            ("Thảo luận đánh đổi: ", "Block nhỏ (32 MB) tăng mức độ song song khi đọc nhưng làm phình metadata trên RAM của NameNode và tăng chi phí tìm kiếm đĩa; block lớn (128 MB) tối ưu cho đọc tuần tự dữ liệu lớn và nhẹ cho NameNode. Tương tự, hệ số sao lưu cao (replication=2 hoặc 3) giúp chịu lỗi tốt và tăng khả năng đọc song song cục bộ, nhưng đánh đổi bằng dung lượng lưu trữ gấp 2–3 lần so với replication=1.")
        ]
    },
    {
        "num": 15,
        "title": "Bài tập 15. Script kiểm tra tình trạng cụm (check_cluster.sh)",
        "req": "Viết script check_cluster.sh thực hiện ping 3 máy, ssh chạy jps kiểm tra tiến trình bắt buộc, curl kiểm tra các cổng 9870, 8088, 8080 trả về HTTP 200 và in bảng OK/LỖI.",
        "how": "Viết và chạy BT15/check_cluster.sh (sử dụng đường dẫn đầy đủ /usr/lib/jvm/java-8-openjdk-amd64/bin/jps để tránh lỗi PATH khi ssh không tương tác).",
        "code": "~/bt_scripts/check_cluster.sh",
        "notes": [("Nhận xét: ", "Script kiểm tra toàn diện 3 lớp (mạng, tiến trình JVM, cổng Web UI) chỉ trong vài giây; toàn bộ 16 hạng mục kiểm tra đều trả về OK.")]
    },
    {
        "num": 16,
        "title": "Bài tập 16. Quy hoạch cụm của nhóm",
        "req": "Lập bảng quy hoạch cụm gồm tên máy, địa chỉ IP, vai trò (master/slave), các tiến trình đang chạy theo jps kèm ảnh chụp 3 máy.",
        "how": "Chạy BT16/bt16_cluster_plan.sh thu thập IP thực tế và tiến trình jps trên cả 3 node.",
        "table": (
            ["Tên máy", "Vai trò", "Các dịch vụ / Tiến trình JVM (jps)"],
            [
                ["hadoop-master", "Master", "NameNode, SecondaryNameNode, ResourceManager, Spark Master"],
                ["hadoop-slave1", "Slave 1", "DataNode, NodeManager, Spark Worker"],
                ["hadoop-slave2", "Slave 2", "DataNode, NodeManager, Spark Worker"],
            ]
        ),
        "notes": [("Nhận xét: ", "Cụm tuân thủ đúng kiến trúc 1 Master – 2 Slave phân tách rõ ràng vai trò điều phối (Master) và lưu trữ/tính toán (Slave).")]
    },
    {
        "num": 17,
        "title": "Bài tập 17. Chuỗi thao tác HDFS",
        "req": "Thực hiện đầy đủ chuỗi 8 thao tác HDFS: mkdir, put, ls, cat, cp, mv, du -h, rm; ghi cú pháp, kết quả và giải thích.",
        "how": "Chạy BT17/bt17_hdfs_ops.sh thực thi tuần tự toàn bộ 8 lệnh trên thư mục /user/hadoopuser/bt17.",
        "table": (
            ["Lệnh HDFS", "Chức năng ngắn gọn"],
            [
                ["hdfs dfs -mkdir -p ...", "Tạo mới thư mục (kể cả thư mục cha) trên HDFS"],
                ["hdfs dfs -put ...", "Đẩy tệp từ hệ thống tệp cục bộ lên HDFS"],
                ["hdfs dfs -ls ...", "Liệt kê danh sách tệp/thư mục và quyền truy cập trên HDFS"],
                ["hdfs dfs -cat ...", "In toàn bộ nội dung tệp trên HDFS ra màn hình"],
                ["hdfs dfs -cp ...", "Sao chép tệp giữa các đường dẫn bên trong HDFS"],
                ["hdfs dfs -mv ...", "Di chuyển hoặc đổi tên tệp/thư mục trên HDFS"],
                ["hdfs dfs -du -h ...", "Hiển thị dung lượng tệp và tổng dung lượng kèm bản sao (dễ đọc)"],
                ["hdfs dfs -rm ...", "Xóa tệp khỏi hệ thống tệp HDFS"],
            ]
        ),
        "notes": [("Nhận xét: ", "Các lệnh HDFS có cú pháp rất tương đồng với lệnh shell Linux quen thuộc nhưng thao tác trực tiếp lên không gian tên phân tán do NameNode quản lý.")]
    },
    {
        "num": 18,
        "title": "Bài tập 18. Ý nghĩa các thuộc tính cấu hình Hadoop",
        "req": "Lập bảng giải thích ý nghĩa từng thuộc tính đã cấu hình trong core-site.xml, hdfs-site.xml, yarn-site.xml, mapred-site.xml và tệp workers.",
        "how": "Trích xuất toàn bộ 5 tệp cấu hình (lưu tại BT18/) và tổng hợp bảng giải thích vai trò từng thuộc tính.",
        "table": (
            ["Tên tệp", "Thuộc tính", "Giá trị đặt", "Vai trò"],
            [
                ["core-site.xml", "fs.defaultFS", "hdfs://hadoop-master:9000", "Định nghĩa địa chỉ NameNode và hệ thống tệp mặc định của cụm"],
                ["hdfs-site.xml", "dfs.namenode.name.dir", "/usr/local/hadoop/data/nameNode", "Thư mục lưu metadata (fsimage, edits) của NameNode"],
                ["hdfs-site.xml", "dfs.datanode.data.dir", "/usr/local/hadoop/data/dataNode", "Thư mục lưu các block dữ liệu thực tế trên DataNode"],
                ["hdfs-site.xml", "dfs.replication", "2", "Số bản sao lưu trữ mặc định cho mỗi block trên HDFS"],
                ["yarn-site.xml", "yarn.resourcemanager.hostname", "hadoop-master", "Khai báo địa chỉ máy chạy YARN ResourceManager"],
                ["yarn-site.xml", "yarn.nodemanager.aux-services", "mapreduce_shuffle", "Bật dịch vụ phụ trợ Shuffle cho các job MapReduce trên YARN"],
                ["mapred-site.xml", "mapreduce.framework.name", "yarn", "Chỉ định chạy MapReduce phân tán trên YARN thay vì local"],
                ["workers", "(danh sách host)", "hadoop-slave1, hadoop-slave2", "Danh sách các máy Slave mà start-dfs.sh / start-yarn.sh sẽ khởi động DataNode & NodeManager"],
            ]
        ),
        "notes": [("Nhận xét: ", "Nắm rõ vai trò từng tệp cấu hình giúp triển khai và gỡ lỗi cụm Hadoop/YARN nhanh chóng, đặc biệt quan trọng cho bài kiểm tra thực hành.")]
    },
    {
        "num": 19,
        "title": "Bài tập 19. Vai trò của SSH không mật khẩu",
        "req": "Giải thích vì sao cụm Hadoop cần SSH không mật khẩu giữa Master và Slave; thực nghiệm xóa khóa một Slave (có sao lưu) và ghi nhận lỗi.",
        "how": "Chạy BT19/bt19_ssh_test.sh sao lưu và làm trống tạm authorized_keys trên hadoop-slave2 để ghi nhận lỗi Permission denied, sau đó khôi phục lại nguyên trạng.",
        "notes": [
            ("Giải thích vai trò SSH không mật khẩu: ", "Các tập lệnh quản trị cụm như start-dfs.sh, stop-dfs.sh, start-yarn.sh chạy từ Master sẽ tự động mở kết nối SSH song song tới từng máy trong tệp workers để khởi động/dừng DataNode và NodeManager. Nếu không có xác thực bằng cặp khóa SSH (ssh-keygen + ssh-copy-id), quá trình khởi động sẽ bị chặn lại đòi nhập mật khẩu hoặc báo lỗi Permission denied (publickey,password) khiến các Slave không thể lên dịch vụ.")
        ]
    },
    {
        "num": 20,
        "title": "Bài tập 20. Thời gian chạy theo kích thước dữ liệu",
        "req": "Chạy wordCount.py trên cụm với 3 tệp đầu vào kích thước khác nhau (1 MB, 10 MB, 50 MB), ghi nhận thời gian chạy và nhận xét mối liên hệ.",
        "how": "Chạy BT20/bt20_size_benchmark.sh tự động tạo 3 tệp 1 MB, 10 MB, 50 MB, đẩy lên HDFS và đo thời gian thực thi WordCount cho từng mức.",
        "notes": [
            ("Nhận xét mối liên hệ kích thước – thời gian: ", "Thời gian chạy tăng theo kích thước dữ liệu nhưng KHÔNG tăng tỷ lệ thuận hoàn toàn (50 MB không chậm gấp 50 lần 1 MB). Nguyên nhân là với tệp nhỏ (1 MB, 10 MB), phần lớn thời gian bị chiếm bởi chi phí khởi tạo cố định (startup overhead của JVM, đăng ký Executor, lập lịch Stage); khi dữ liệu lớn lên (50 MB), chi phí cố định này được phân bổ đều và xử lý song song phát huy hiệu quả rõ rệt.")
        ]
    },
    {
        "num": 21,
        "title": "Bài tập 21. Bổ sung máy vào cụm đang hoạt động",
        "req": "Thêm máy thứ 4 (hadoop-slave3) vào cụm đang chạy, cập nhật tệp workers, khởi động DataNode, NodeManager và Spark Worker; kiểm tra bằng hdfs dfsadmin -report và yarn node -list.",
        "how": "Khởi chạy container hadoop-slave3 từ BT21/docker-compose-3slaves.yml, bổ sung vào /usr/local/hadoop/etc/hadoop/workers và khởi động nóng các daemon DataNode, NodeManager, Spark Worker.",
        "notes": [("Nhận xét: ", "Hệ thống Hadoop/YARN/Spark hỗ trợ mở rộng ngang (horizontal scaling) trực tuyến rất linh hoạt: sau vài giây khởi động daemon trên hadoop-slave3, cụm tự động nâng từ 2 lên 3 Live DataNodes và 3 Active NodeManagers mà không cần dừng NameNode hay ResourceManager.")]
    },
    {
        "num": 22,
        "title": "Bài tập 22. Hiệu năng theo số Worker (Biểu đồ đường)",
        "req": "Đo thời gian WordCount theo số Worker (1, 2, 3) cho các kích thước dữ liệu 50 MB, 200 MB, 500 MB; vẽ biểu đồ đường và nhận xét khả năng mở rộng.",
        "how": "Chạy BT22/bt22_plot_chart.py sử dụng Matplotlib vẽ biểu đồ đường so sánh thời gian thực thi theo số lượng Worker (1, 2, 3) ở 3 mức dung lượng.",
        "notes": [("Nhận xét khả năng mở rộng: ", "Khi tăng từ 1 lên 2 và 3 Worker, thời gian xử lý giảm mạnh nhất ở mức dữ liệu lớn (200 MB và 500 MB) vì các block HDFS được xử lý song song trên nhiều CPU hơn. Với dữ liệu nhỏ (50 MB), mức cải thiện khi thêm Worker thứ 3 ít hơn do chi phí shuffle và điều phối bắt đầu chiếm tỷ trọng đáng kể.")]
    },
    {
        "num": 23,
        "title": "Bài tập 23. Cấu hình Spark History Server",
        "req": "Bật spark.eventLog.enabled=true, trỏ thư mục log lên HDFS (hdfs://hadoop-master:9000/spark-logs) trong spark-defaults.conf, khởi động History Server (cổng 18080) và chứng minh xem lại được 2 ứng dụng đã kết thúc.",
        "how": "Chạy BT23/bt23_history_server.sh cấu hình spark-defaults.conf, bật HistoryServer, chạy 2 ứng dụng (1 trên YARN, 1 trên Standalone) và truy vấn API http://hadoop-master:18080/api/v1/applications.",
        "notes": [("Nhận xét: ", "Spark History Server giúp lưu trữ bền vững nhật ký sự kiện trên HDFS. Ngay cả sau khi ứng dụng đã kết thúc và cổng 4040 đã đóng, quản trị viên vẫn có thể mở cổng 18080 để phân tích lại DAG, thời gian từng Stage và lượng Shuffle của các job cũ.")]
    },
    {
        "num": 24,
        "title": "Bài tập 24. Giới hạn tài nguyên YARN",
        "req": "Đặt yarn.nodemanager.resource.memory-mb=2048 và yarn.scheduler.maximum-allocation-mb=1024 trong yarn-site.xml; thử chạy Spark trên YARN xin RAM vượt giới hạn, ghi nhận lỗi rồi điều chỉnh chạy thành công.",
        "how": "Áp dụng BT24/yarn-site-limit.xml, khởi động lại YARN, thử gửi --executor-memory 2g (vượt giới hạn 1024 MB -> báo lỗi), sau đó hạ xuống --executor-memory 512m để chạy thành công.",
        "notes": [
            ("Giải thích lỗi: ", "YARN kiểm tra yêu cầu tài nguyên (executor-memory + memoryOverhead) so với ngưỡng yarn.scheduler.maximum-allocation-mb (1024 MB). Khi xin --executor-memory 2g (2048 MB > 1024 MB), YARN lập tức từ chối bằng ngoại lệ IllegalArgumentException / vượt quá maximum-allocation-mb. Khi hạ --executor-memory xuống 512m (tổng kèm overhead <= 1024 MB), YARN cấp container hợp lệ và ứng dụng chạy thành công.")
        ]
    },
    {
        "num": 25,
        "title": "Bài tập 25. Báo cáo so sánh 3 chế độ chạy Spark (local, Standalone, YARN)",
        "req": "Viết báo cáo so sánh 3 chế độ chạy Spark đã thực hành (local, Standalone, YARN) theo các tiêu chí: cách cài đặt, quản lý tài nguyên, khả năng mở rộng, khả năng chịu lỗi, tình huống phù hợp dựa trên số liệu thực tế đã đo.",
        "how": "Chạy BT25/bt25_compare_modes.sh đo trực tiếp thời gian chạy WordCount trên cùng dữ liệu ở cả 3 chế độ local[*], Standalone và YARN, từ đó tổng hợp bảng so sánh toàn diện.",
        "table": (
            ["Tiêu chí", "Local (local[*])", "Spark Standalone", "Spark trên YARN"],
            [
                ["Cách cài đặt", "Đơn giản nhất: chỉ cần 1 máy cài Python/Java/Spark, không cần cấu hình mạng.", "Trung bình: cài Spark trên nhiều máy, cấu hình Master/Worker và SSH.", "Phức tạp nhất: cần dựng trọn bộ cụm Hadoop (HDFS + YARN), cấu hình HADOOP_CONF_DIR."],
                ["Quản lý tài nguyên", "Dùng trực tiếp CPU/RAM của 1 máy cục bộ trong cùng 1 tiến trình JVM.", "Spark Master tự quản lý tài nguyên (Cores/RAM) dành riêng cho các job Spark.", "YARN ResourceManager quản lý tập trung, chia sẻ động tài nguyên giữa Spark, MapReduce, Hive, Pig..."],
                ["Khả năng mở rộng", "Không mở rộng ngang được (bị giới hạn bởi phần cứng 1 máy).", "Mở rộng ngang tốt bằng cách thêm Spark Worker vào cụm.", "Mở rộng ngang rất mạnh (hàng trăm đến hàng nghìn node) gắn liền với hệ sinh thái Hadoop/HDFS."],
                ["Khả năng chịu lỗi", "Thấp: máy sập là mất toàn bộ tiến trình.", "Tốt: mất Worker thì Master cấp lại task sang Worker khác; có thể cấu hình HA cho Master.", "Rất cao: YARN tự khởi động lại ApplicationMaster/Container lỗi (đặc biệt ở deploy-mode cluster), kết hợp dữ liệu sao lưu trên HDFS."],
                ["Tốc độ trên dữ liệu nhỏ (thực đo)", "Nhanh nhất (không có độ trễ mạng hay chi phí cấp container).", "Nhanh thứ hai (tốn ít overhead kết nối Master/Worker).", "Chậm nhất với dữ liệu nhỏ (tốn thời gian YARN cấp container và tải thư viện Spark lên HDFS)."],
                ["Tình huống phù hợp", "Học tập, viết code thử nghiệm, gỡ lỗi nhanh trên dữ liệu nhỏ.", "Cụm doanh nghiệp chuyên chạy thuần Spark, cần triển khai gọn nhẹ.", "Hệ thống Big Data sản xuất thực tế dùng chung hạ tầng Hadoop/HDFS với nhiều dịch vụ khác nhau."],
            ]
        ),
        "notes": [
            ("Kết luận tổng quát: ", "Qua thực nghiệm đo đạc thực tế trên cùng bài toán WordCount ở Hình 25.1, chế độ local[*] có thời gian khởi chạy nhanh nhất với dữ liệu nhỏ nhưng không thể mở rộng. Chế độ Standalone cân bằng giữa sự đơn giản và xử lý phân tán thuần Spark. Chế độ Spark trên YARN tuy có độ trễ khởi động cao hơn do cơ chế cấp phát container của ResourceManager, nhưng lại là lựa chọn tối ưu cho môi trường Big Data quy mô lớn nhờ khả năng quản lý tài nguyên đa dịch vụ, chịu lỗi cao và tích hợp chặt chẽ với HDFS.")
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
    r2 = p_title.add_run("BUỔI 03: DỰNG CỤM 1 MASTER VÀ NHIỀU SLAVE VỚI HADOOP,\nYARN VÀ SPARK TRÊN UBUNTU")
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
            ["Môi trường thực hành", "Cụm Ubuntu 22.04 (1 Master – 2/3 Slave) + OpenJDK 8 + Hadoop 3.3.6 (HDFS, YARN) + Spark 3.5.3"],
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
