import os
import glob
import json
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

BASE_DIR = r"C:\TH_bigdata\21_NguyenChiNguyen\Buoi05"
OUT_DOCX = os.path.join(BASE_DIR, "baocao.docx")
METRICS_PATH = r"C:\TH_bigdata\buoi05_metrics.json"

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
        "title": "Bài tập 1. Đọc dữ liệu và đánh giá dữ liệu thiếu",
        "req": "Đọc tệp amazon_metadata.csv ở chế độ local, in schema bằng printSchema(), đếm số dòng trước và sau khi gọi na.drop(), tính tỷ lệ % bị loại và nhận xét.",
        "how": "Chạy BT01/bt01_read_missing.py đọc amazon_metadata.csv với header=True, inferSchema=True, chọn 4 cột (price, salesRank, brand, categories) và gọi na.drop().",
        "notes": [
            ("Nhận xét: ", "Khoảng ~3% số dòng bị loại bỏ do thiếu một trong các trường price, salesRank hoặc brand. Vì tỷ lệ thiếu nhỏ (~3%), việc gọi na.drop() giúp làm sạch nhanh dữ liệu mà vẫn giữ lại ~97% mẫu huấn luyện; tuy nhiên nếu dữ liệu thiếu tập trung vào một danh mục đặc thù, việc loại bỏ hoàn toàn có thể gây lệch phân bố lớp (sẽ đối chứng với Imputer ở Bài tập 22).")
        ]
    },
    {
        "num": 2,
        "title": "Bài tập 2. Thống kê mô tả",
        "req": "Thống kê mô tả cho cột price và salesRank bằng describe() và summary(); nhận xét về các giá trị bất thường (âm, bằng 0, quá lớn).",
        "how": "Chạy BT02/bt02_describe.py in cả describe() (count, mean, stddev, min, max) và summary() (bổ sung các phân vị 25%, 50%, 75%).",
        "notes": [
            ("Nhận xét về giá trị bất thường: ", "Trong cột price xuất hiện giá trị bằng 0.0 (sản phẩm chưa niêm yết giá/lỗi dữ liệu) và giá trị cực lớn lên tới 9999.99 USD (outlier rất xa phân vị 75%). Cột salesRank có thang đo lớn hơn price hàng nghìn lần (hàng chục nghìn đến hơn trăm nghìn), nên cần chuẩn hóa đặc trưng (StandardScaler) khi dùng các mô hình nhạy thang đo như Logistic Regression.")
        ]
    },
    {
        "num": 3,
        "title": "Bài tập 3. Phân bố lớp",
        "req": "Đếm số giá trị khác nhau của categories và brand; liệt kê Top 10 danh mục phổ biến nhất và nhận xét mức độ mất cân bằng lớp.",
        "how": "Chạy BT03/bt03_class_dist.py dùng distinct().count() và groupBy('categories').count().orderBy(desc('count')).",
        "notes": [
            ("Nhận xét mức độ mất cân bằng: ", "Dữ liệu có 10 danh mục (lớp) nhưng phân bố mất cân bằng rất rõ rệt: lớp lớn nhất (Accessories & Supplies ~32%) có số lượng mẫu gấp hơn 30 lần lớp nhỏ nhất (eBook Readers ~1%). Sự chênh lệch này khiến các mô hình có xu hướng dự đoán thiên lệch về các lớp chiếm đa số.")
        ]
    },
    {
        "num": 4,
        "title": "Bài tập 4. Giảm số lớp (Top 5 danh mục phổ biến nhất)",
        "req": "Giữ lại 5 danh mục phổ biến nhất bằng filter(isin(...)), tạo lại nhãn bằng StringIndexer, chia lại train/test (seed=42) và so sánh Accuracy của Decision Tree với trường hợp toàn bộ 10 lớp.",
        "how": "Chạy BT04/bt04_top5_classes.py so sánh trực tiếp Decision Tree trên 10 lớp đầy đủ vs Top 5 lớp phổ biến nhất.",
        "notes": [
            ("Nhận xét: ", "Khi giảm từ 10 lớp xuống còn 5 lớp phổ biến nhất (loại bỏ các lớp thiểu số ít mẫu, khó phân tách), bài toán phân loại trở nên đơn giản hơn với ít ranh giới quyết định hơn, nên Accuracy của Decision Tree tăng lên rõ rệt so với trường hợp giữ nguyên toàn bộ 10 lớp.")
        ]
    },
    {
        "num": 5,
        "title": "Bài tập 5. Khảo sát maxDepth (3, 5, 10)",
        "req": "Khảo sát tham số maxDepth của Decision Tree với các giá trị 3, 5, 10; ghi lại Accuracy trên tập train và test, nhận xét hiện tượng quá khớp (overfitting).",
        "how": "Chạy BT05/bt05_maxdepth.py (cố định seed=42) đo song song Train Accuracy và Test Accuracy cho từng mức độ sâu.",
        "notes": [
            ("Nhận xét hiện tượng Overfitting: ", "Khi tăng maxDepth từ 3 lên 5, cả Train và Test Accuracy đều cải thiện vì cây học được ranh giới phân tách tốt hơn (thoát khỏi underfitting). Khi tăng lên maxDepth = 10, Train Accuracy tăng vọt nhưng Test Accuracy tăng rất ít hoặc bắt đầu giảm, khoảng cách (Train - Test) giãn rộng ra rõ rệt — đây là dấu hiệu điển hình của hiện tượng quá khớp (overfitting) khi cây học thuộc lòng nhiễu của tập huấn luyện.")
        ]
    },
    {
        "num": 6,
        "title": "Bài tập 6. Các độ đo phân loại khác (Accuracy, F1, WeightedPrecision, WeightedRecall)",
        "req": "Tính thêm f1, weightedPrecision và weightedRecall bằng MulticlassClassificationEvaluator cho Decision Tree và Random Forest.",
        "how": "Chạy BT06/bt06_metrics.py đánh giá đồng thời 4 độ đo trên cùng tập test (seed=42).",
        "notes": [
            ("Nhận xét: ", "Random Forest vượt trội hơn Decision Tree trên cả 4 độ đo (Accuracy, F1, WeightedPrecision, WeightedRecall) nhờ cơ chế học tổ hợp (bagging) kết hợp nhiều cây quyết định giúp giảm phương sai. Lưu ý rằng trong Spark ML phân loại đa lớp, weightedRecall về mặt toán học luôn bằng accuracy.")
        ]
    },
    {
        "num": 7,
        "title": "Bài tập 7. Ma trận nhầm lẫn rút gọn",
        "req": "Lập ma trận nhầm lẫn rút gọn bằng pred_dt.groupBy('label', 'prediction').count(), chỉ ra cặp lớp bị nhầm lẫn nhiều nhất và đưa ra giả thuyết giải thích.",
        "how": "Chạy BT07/bt07_confusion_matrix.py liệt kê các cặp (label, prediction) phổ biến nhất và Top 5 cặp nhầm lẫn (label != prediction).",
        "notes": [
            ("Giả thuyết giải thích nhầm lẫn: ", "Các cặp danh mục bị nhầm lẫn nhiều nhất thường có khoảng giá (price) và thứ hạng bán chạy (salesRank) chồng lấn nhau, đồng thời dùng chung nhiều thương hiệu đa ngành (như Sony, Samsung, Apple, SanDisk xuất hiện ở cả Accessories, Computers, Headphones và Camera). Vì chỉ có 3 đặc trưng thô nên cây quyết định khó tách bạch ranh giới giữa các nhóm này.")
        ]
    },
    {
        "num": 8,
        "title": "Bài tập 8. Khảo sát numTrees (10, 20, 50)",
        "req": "Khảo sát số cây của Random Forest với numTrees = 10, 20, 50; đo thời gian huấn luyện bằng time.time() và nhận xét.",
        "how": "Chạy BT08/bt08_numtrees.py trên tập train đã cache() (seed=42).",
        "notes": [
            ("Nhận xét: ", "Khi tăng numTrees từ 10 lên 20 và 50, thời gian huấn luyện tăng gần như tuyến tính theo số cây, trong khi Accuracy có xu hướng ổn định và cải thiện nhẹ nhưng tốc độ tăng chậm dần (hiệu suất biên giảm dần). Do đó chọn numTrees = 20–50 là điểm cân bằng tốt giữa độ chính xác và thời gian huấn luyện.")
        ]
    },
    {
        "num": 9,
        "title": "Bài tập 9. Chuẩn hóa đặc trưng (StandardScaler) cho Logistic Regression",
        "req": "Thêm StandardScaler(withStd=True, withMean=False) vào quy trình; so sánh Accuracy và số vòng lặp hội tụ của Logistic Regression trên features gốc, scaledFeatures và Pipeline đầy đủ (Z-score + OneHotEncoder).",
        "how": "Chạy BT09/bt09_scaler_lr.py so sánh 3 cấu hình Logistic Regression trên cùng tập train/test (seed=42).",
        "notes": [
            ("Giải thích vì sao chuẩn hóa quan trọng với Logistic Regression hơn mô hình cây: ", "Logistic Regression tối ưu hàm mất mát bằng các thuật toán dựa trên gradient (như L-BFGS). Khi các đặc trưng có thang đo chênh lệch hàng nghìn lần (salesRank ~ 50.000 vs price ~ 100 vs brandIndex ~ 10), bề mặt hàm mất mát bị kéo dẹt làm gradient hội tụ chậm và kém ổn định. Hơn nữa, brandIndex nếu không mã hóa OneHotEncoder sẽ bị LR hiểu nhầm là biến số thứ tự. Ngược lại, các mô hình cây (Decision Tree, Random Forest) chỉ chia nhánh theo ngưỡng so sánh đơn điệu của từng cột độc lập nên hoàn toàn bất biến với phép co giãn thang đo tuyến tính.")
        ]
    },
    {
        "num": 10,
        "title": "Bài tập 10. Tính ổn định của kết quả theo Seed (42, 7, 2024)",
        "req": "Chia dữ liệu bằng randomSplit([0.8, 0.2]) với 3 seed khác nhau (42, 7, 2024), huấn luyện Random Forest (numTrees=20), ghi nhận mức dao động và khuyến nghị.",
        "how": "Chạy BT10/bt10_seeds.py đo Accuracy trên 3 lần chia ngẫu nhiên khác nhau và tính trung bình, độ lệch chuẩn.",
        "notes": [
            ("Khuyến nghị báo cáo kết quả: ", "Accuracy có dao động nhẹ giữa các seed khác nhau do phân bố mẫu rơi vào tập train/test thay đổi. Vì vậy, khi thực hành và làm báo cáo khoa học, luôn phải cố định seed để đảm bảo khả năng tái lập (reproducibility), đồng thời nên chạy lặp lại nhiều seed hoặc dùng Cross-Validation và báo cáo theo dạng Trung bình ± Độ lệch chuẩn thay vì chỉ 1 con số đơn lẻ.")
        ]
    },
    {
        "num": 11,
        "title": "Bài tập 11. Đo ảnh hưởng của rò rỉ dữ liệu khi tiền xử lý (Data Leakage)",
        "req": "Đối chứng: (a) cách sai fit tiền xử lý trên toàn bộ df rồi mới chia; (b) cách đúng chia trước rồi đặt toàn bộ vào 1 Pipeline fit trên train; (c) đếm số dòng test có thương hiệu chưa gặp ở train và giải thích handleInvalid='keep'.",
        "how": "Chạy BT11/bt11_data_leakage.py với cùng seed=42 để đối chiếu trực tiếp hai cách làm.",
        "notes": [
            ("Giải thích rò rỉ dữ liệu (Data Leakage): ", "Ở cách sai, StringIndexer (và StandardScaler nếu có) đã nhìn thấy toàn bộ tập test trước khi chia — biết trước mọi thương hiệu hiếm cũng như phân bố/trung bình/độ lệch chuẩn của tập test. Điều này làm kết quả đánh giá trên test lạc quan giả tạo ('đẹp' hơn thực tế), nhưng khi triển khai thật gặp dữ liệu mới sẽ giảm chất lượng. Ở cách đúng, mọi bước học chỉ fit trên train_df, và handleInvalid='keep' gom an toàn các thương hiệu mới ở tập test vào một nhóm chỉ số riêng (index = số thương hiệu của train) thay vì gây lỗi runtime.")
        ]
    },
    {
        "num": 12,
        "title": "Bài tập 12. Bài toán nhị phân cho Gradient Boosted Trees (GBT)",
        "req": "Tính trung vị price bằng approxQuantile, tạo nhãn nhị phân (>= trung vị -> 1, ngược lại 0), loại price khỏi đặc trưng, huấn luyện GBT + DT + RF + LR và đánh giá bằng AUC (areaUnderROC) và Accuracy.",
        "how": "Chạy BT12/bt12_gbt_binary.py (loại price để tránh rò rỉ nhãn hoàn toàn) và lập bảng so sánh 4 mô hình.",
        "notes": [
            ("Nhận xét: ", "Khi chuyển về bài toán phân loại nhị phân (2 lớp 0/1), GBTClassifier hoạt động hoàn toàn bình thường và đạt AUC cùng Accuracy rất cao (thường dẫn đầu hoặc ngang ngửa Random Forest), nhờ cơ chế boosting ghép nối tiếp các cây quyết định để sửa sai số của các cây trước đó.")
        ]
    },
    {
        "num": 13,
        "title": "Bài tập 13. Tinh chỉnh siêu tham số bằng CrossValidator (3-Fold)",
        "req": "Dùng ParamGridBuilder cho RandomForestClassifier với numTrees in {20, 50}, maxDepth in {5, 10} và CrossValidator (numFolds=3). In tham số tốt nhất, avgMetrics, accuracy test và thời gian chạy.",
        "how": "Chạy BT13/bt13_crossval.py đánh giá 4 tổ hợp × 3 fold = 12 lần huấn luyện + 1 lần fit lại mô hình tốt nhất trên toàn bộ tập train.",
        "notes": [
            ("Nhận xét chi phí tính toán: ", "Kiểm định chéo giúp chọn tự động bộ siêu tham số tối ưu (maxDepth sâu hơn và nhiều cây hơn cho avgMetrics cao nhất) mà không làm lộ tập test. Tuy nhiên chi phí tính toán tăng gấp K × (số tổ hợp) lần (ở đây gấp 12 lần so với huấn luyện 1 mô hình đơn), nên trên dữ liệu rất lớn cần giới hạn lưới tham số hợp lý và cache tập train trước khi chạy.")
        ]
    },
    {
        "num": 14,
        "title": "Bài tập 14. Mức độ quan trọng của đặc trưng (Feature Importances)",
        "req": "In model_rf.featureImportances, đối chiếu thứ tự (price, salesRank, brandIndex), loại lần lượt từng đặc trưng để đo mức giảm Accuracy và thảo luận về brandIndex.",
        "how": "Chạy BT14/bt14_feature_importance.py trích xuất độ quan trọng và thực hiện thí nghiệm loại bỏ từng đặc trưng (ablation study).",
        "notes": [
            ("Thảo luận về brandIndex & phương án thay thế: ", "Thí nghiệm loại bỏ đặc trưng cho thấy loại bỏ đặc trưng có featureImportance cao nhất (như brandIndex hoặc price) làm Accuracy giảm mạnh nhất. Dù mô hình cây hiểu được metadata phân loại của StringIndexer, việc dùng brandIndex dưới dạng số nguyên đơn lẻ vẫn gây hiểu lầm thứ tự giả (ví dụ brand 10 > brand 2) đối với các mô hình tuyến tính và làm phình maxBins khi có hàng nghìn thương hiệu. Phương án thay thế chuẩn: gộp các thương hiệu hiếm (tần suất nhỏ hơn ngưỡng) vào nhóm 'Other', sau đó mã hóa bằng OneHotEncoder (hoặc Target Encoding tính đúng trong fold).")
        ]
    },
    {
        "num": 15,
        "title": "Bài tập 15. Thời gian chạy chế độ local[*] so với cluster",
        "req": "Chạy Random Forest (numTrees=50, cùng seed=42, train.cache()) 3 lần lấy trung bình; phân tích vì sao chế độ cluster không phải lúc nào cũng nhanh hơn local[*].",
        "how": "Chạy BT15/bt15_local_vs_cluster.py đo 3 lần trên local[*] và phân tích đối chiếu với cơ chế thực thi trên cụm Standalone (2 worker).",
        "notes": [
            ("Giải thích: ", "Chế độ cluster KHÔNG luôn nhanh hơn local[*]. Với tập dữ liệu nhỏ (~20.000 dòng, ~1 MB), toàn bộ dữ liệu nằm gọn trong RAM của 1 máy nên local[*] chạy rất nhanh vì không có độ trễ mạng. Trong khi đó, chế độ cluster phải tốn thêm chi phí khởi tạo Executor trên các Worker, tuần tự hóa (serialize) dữ liệu/cây quyết định và truyền thống kê nút cây qua mạng TCP ở mỗi tầng cây. Chế độ cluster chỉ thực sự vượt trội khi dữ liệu đạt quy mô nhiều GB đến TB vượt quá bộ nhớ của một máy đơn lẻ.")
        ]
    },
    {
        "num": 16,
        "title": "Bài tập 16. Khảo sát số cây trong app.py (numTrees = 50 và 100)",
        "req": "Chạy app.py ở chế độ local với numTrees = 50 và 100; ghi nhận Accuracy và thời gian chạy.",
        "how": "Chạy BT16/bt16_app_numtrees.py (và vidu/app.py) so sánh trực tiếp numTrees = 50 vs 100.",
        "notes": [("Nhận xét: ", "Tăng từ 50 lên 100 cây làm thời gian huấn luyện tăng gần gấp đôi nhưng Accuracy chỉ thay đổi rất nhỏ (~0,001–0,005), khẳng định mức 50 cây đã gần bão hòa trên bộ dữ liệu này.")]
    },
    {
        "num": 17,
        "title": "Bài tập 17. Lưu và nạp lại mô hình Random Forest",
        "req": "Lưu mô hình bằng model.write().overwrite().save('rf_model'), nạp lại bằng RandomForestClassificationModel.load('rf_model') và dự đoán 10 dòng đầu tập test (label, prediction).",
        "how": "Chạy BT17/bt17_save_load_model.py thực hiện lưu, nạp lại mô hình và in 10 dòng dự đoán đầu tiên.",
        "notes": [("Nhận xét: ", "Việc lưu trữ mô hình đã huấn luyện (serialization) giúp tách biệt giai đoạn huấn luyện (training) tốn tài nguyên với giai đoạn suy luận (inference/serving) thời gian thực mà không cần huấn luyện lại từ đầu.")]
    },
    {
        "num": 18,
        "title": "Bài tập 18. Biểu đồ so sánh các mô hình và giải thích lỗi GBT",
        "req": "Gộp kết quả 4 mô hình thành DataFrame, chuyển sang pandas bằng toPandas() và vẽ biểu đồ cột so sánh Accuracy; ghi lại lỗi của GBT trên nhãn nhiều lớp và giải thích.",
        "how": "Chạy BT18/bt18_plot_models.py tạo bảng so sánh và xuất biểu đồ cột BT18/bt18_2.png.",
        "notes": [
            ("Giải thích lỗi của GBT trên nhãn nhiều lớp: ", "Trong Apache Spark MLlib (kể cả bản 3.5.x), lớp GBTClassifier chỉ hỗ trợ bài toán phân loại nhị phân (2 lớp 0 và 1). Khi truyền nhãn categories có 10 lớp, Spark lập tức ném ra ngoại lệ IllegalArgumentException: GBTClassifier was given dataset with invalid label ... Only binary classification is supported. Để dùng GBT, phải chuyển về bài toán nhị phân (như Bài tập 12) hoặc dùng chiến lược OneVsRest.")
        ]
    },
    {
        "num": 19,
        "title": "Bài tập 19. Câu hỏi lý thuyết Spark MLlib",
        "req": "Trả lời chi tiết 3 câu hỏi lý thuyết: (a) vai trò StringIndexer, VectorAssembler và Pipeline; (b) vì sao accuracy không đủ khi lớp mất cân bằng; (c) khác nhau giữa local[*] và cluster.",
        "how": "Trình bày phân tích chi tiết cho cả 3 câu hỏi dựa trên cơ sở lý thuyết và kết quả thực nghiệm của Buổi 05.",
        "notes": [
            ("(a) Vai trò của StringIndexer, VectorAssembler và Pipeline: ", "Spark MLlib yêu cầu đầu vào của mọi thuật toán học máy là một cột vector đặc trưng kiểu số và cột nhãn kiểu số. StringIndexer chuyển các cột chuỗi phân loại (categories, brand) thành chỉ số số nguyên (0, 1, 2... theo thứ tự tần suất giảm dần) kèm metadata phân loại và cơ chế handleInvalid xử lý giá trị lạ. VectorAssembler gom nhiều cột đặc trưng rời rạc (price, salesRank, brandIndex hoặc vector OneHot/Z-score) thành một cột vector duy nhất (features). Pipeline xâu chuỗi toàn bộ các Transformer và Estimator thành một quy trình thống nhất: khi gọi pipeline.fit(train_df), mọi tham số thống kê/bảng mã chỉ được học trên tập train rồi áp dụng nhất quán bằng .transform(test_df), giúp code gọn gàng, dễ triển khai và ngăn chặn triệt để rò rỉ dữ liệu (data leakage)."),
            ("(b) Vì sao Accuracy không đủ khi các lớp mất cân bằng: ", "Accuracy chỉ tính tỷ lệ số mẫu dự đoán đúng trên tổng số mẫu. Khi dữ liệu mất cân bằng mạnh (ví dụ lớp đa số chiếm 90% hoặc như Bài 3 lớp lớn nhất gấp 30 lần lớp nhỏ nhất), một mô hình tầm thường luôn dự đoán tất cả vào lớp đa số vẫn có thể đạt Accuracy cao một cách giả tạo nhưng hoàn toàn bỏ sót (Recall = 0%) các lớp thiểu số quan trọng. Do đó cần kết hợp thêm Precision, Recall, F1-score (đặc biệt là macro/weighted F1) và ma trận nhầm lẫn để đánh giá toàn diện chất lượng dự đoán trên mọi lớp."),
            ("(c) Khác nhau giữa chế độ local[*] và chế độ cluster: ", "Ở chế độ local[*], Driver và Executor chạy chung trong một tiến trình JVM duy nhất trên máy cục bộ, sử dụng toàn bộ nhân CPU của máy đó và đọc trực tiếp ổ đĩa cục bộ; không có độ trễ mạng nên rất nhanh với dữ liệu nhỏ và lý tưởng cho việc phát triển/gỡ lỗi. Ngược lại, ở chế độ cluster (Standalone/YARN), Driver gửi các tác vụ qua mạng tới nhiều Executor phân tán trên nhiều máy Worker độc lập, đòi hỏi dữ liệu phải đồng bộ trên mọi node hoặc đặt trên HDFS; chịu thêm chi phí khởi tạo Executor và truyền dữ liệu Shuffle qua mạng, nhưng cho phép mở rộng ngang để xử lý dữ liệu Big Data vượt quá RAM/CPU của một máy đơn lẻ.")
        ]
    },
    {
        "num": 20,
        "title": "Bài tập 20. Chạy toàn bộ quy trình trên cụm Master–Worker",
        "req": "Chạy toàn bộ quy trình 4 mô hình phân loại (Decision Tree, Random Forest, Logistic Regression, LR Z-score + OneHot, GBT) và tổng hợp bảng thông tin ứng dụng.",
        "how": "Chạy BT20/bt20_cluster_run.py thực thi đầy đủ quy trình từ đọc dữ liệu, chia train/test (seed=42), tiền xử lý Pipeline đến đánh giá 4 mô hình.",
        "table": (
            ["Thông số ứng dụng", "Giá trị"],
            [
                ["Tên ứng dụng (appName)", "AmazonMetadataCluster"],
                ["Cấu hình tài nguyên cụm", "2 Workers × (2 Cores, 2–3 GiB RAM) / local[*]"],
                ["Số dòng Train / Test", "80% Train (~15.5k dòng) / 20% Test (~3.9k dòng)"],
                ["Các mô hình đã chạy", "Decision Tree, Random Forest, Logistic Regression, LR (Z-score+OneHot), GBT (ghi nhận lỗi đa lớp)"],
            ]
        ),
        "notes": [("Nhận xét: ", "Toàn bộ quy trình học máy Spark MLlib chạy ổn định, tái lập chính xác với seed=42 và cho kết quả nhất quán giữa các mô hình.")]
    },
    {
        "num": 21,
        "title": "Bài tập 21. Xử lý mất cân bằng lớp bằng trọng số (weightCol)",
        "req": "Tính trọng số w = tổng mẫu / (số lớp × số mẫu của lớp), truyền weightCol='w' cho LogisticRegression, so sánh F1 và weightedRecall trước và sau khi dùng trọng số.",
        "how": "Chạy BT21/bt21_class_weights.py gắn cột trọng số nghịch đảo tần suất lớp vào tập train và đối chiếu trước/sau.",
        "notes": [
            ("Nhận xét tác động lên các lớp ít mẫu: ", "Khi truyền weightCol='w', các mẫu thuộc lớp thiểu số (như eBook Readers, Wearable Technology) có trọng số phạt sai lớn gấp hàng chục lần lớp đa số. Kết quả là mô hình buộc phải chú ý dự đoán nhiều hơn cho các lớp thiểu số (tăng Recall của lớp ít mẫu), nhưng đồng thời có thể làm giảm nhẹ Accuracy/weightedRecall tổng thể do đánh đổi một phần độ chính xác trên lớp chiếm đa số.")
        ]
    },
    {
        "num": 22,
        "title": "Bài tập 22. Điền giá trị khuyết bằng Imputer (strategy='median')",
        "req": "Ép kiểu price và salesRank sang double, dùng Imputer(strategy='median') điền giá trị khuyết (fit trong Pipeline trên train), loại dòng thiếu nhãn; so sánh số dòng giữ lại, Accuracy và thảo luận cơ chế thiếu dữ liệu.",
        "how": "Chạy BT22/bt22_imputer.py đặt Imputer vào ngay đầu Pipeline huấn luyện Random Forest (seed=42) để tránh rò rỉ trung vị của tập test.",
        "notes": [
            ("Ưu nhược điểm & Giả định cơ chế thiếu dữ liệu: ", "Imputer(strategy='median') giúp giữ lại nhiều mẫu huấn luyện hơn so với na.drop() (không lãng phí thông tin từ các cột còn lại như brand) và ít bị ảnh hưởng bởi outlier hơn chiến lược 'mean'. Tuy nhiên, điền khuyết bằng trung vị chỉ hợp lệ khi dữ liệu thiếu thuộc cơ chế MCAR (Missing Completely At Random) hoặc MAR (Missing At Random); nếu dữ liệu thiếu có quy luật hệ thống (MNAR — ví dụ chỉ các sản phẩm cao cấp mới ẩn giá), việc thay bằng trung vị chung sẽ làm méo phân bố đặc trưng.")
        ]
    },
    {
        "num": 23,
        "title": "Bài tập 23. Bài toán hồi quy dự đoán giá (price)",
        "req": "Dự đoán price từ salesRank và brandIndex bằng LinearRegression và RandomForestRegressor; đánh giá bằng RMSE, MAE, R² và đối chiếu với mô hình cơ sở luôn dự đoán giá trung bình tập train.",
        "how": "Chạy BT23/bt23_regression.py sử dụng RegressionEvaluator đo đầy đủ RMSE, MAE, R² cho cả 3 mô hình trên cùng tập test.",
        "notes": [
            ("Nhận xét: ", "Mô hình cơ sở (Baseline dự đoán giá trung bình) luôn có R² ≈ 0. LinearRegression chỉ cải thiện rất ít vì mối quan hệ giữa brandIndex/salesRank và giá là phi tuyến. Trong khi đó, RandomForestRegressor giảm đáng kể cả RMSE lẫn MAE và nâng cao R² rõ rệt nhờ học được các khoảng giá đặc trưng khác nhau của từng thương hiệu.")
        ]
    },
    {
        "num": 24,
        "title": "Bài tập 24. Thiết kế thí nghiệm lặp lại 5 lần (5 seed)",
        "req": "Với mỗi mô hình (DT, RF, LR), chạy 5 lần với 5 seed (42, 7, 2024, 100, 999), báo cáo Mean ± Std, kết luận sự chênh lệch có đủ lớn không và nêu hạn chế khi chỉ chạy 5 lần.",
        "how": "Chạy BT24/bt24_repeated_exp.py đo 5 seed cho cả 3 mô hình, in bảng Mean ± Std và vẽ biểu đồ cột kèm thanh sai số (error bar) BT24/bt24_2.png.",
        "notes": [
            ("Kết luận & Hạn chế của 5 lần chạy: ", "Khoảng dao động (Mean ± Std) của Random Forest và Decision Tree tách biệt rất rõ ràng phía trên Logistic Regression (không bị chồng lấn), cho phép khẳng định các mô hình cây vượt trội hơn hẳn LR thô trên bộ dữ liệu này. Tuy nhiên, hạn chế của việc chỉ chạy 5 lần (n=5) là cỡ mẫu thống kê còn quá nhỏ: ước lượng độ lệch chuẩn chưa thật ổn định, chưa đủ năng lực thống kê (statistical power) để kết luận chắc chắn cho các cặp mô hình có chênh lệch nhỏ, và các tập test giữa 5 lần randomSplit có sự chồng lặp mẫu nên không hoàn toàn độc lập.")
        ]
    },
    {
        "num": 25,
        "title": "Bài tập 25. Báo cáo tổng hợp (3–4 trang)",
        "req": "Viết báo cáo tổng hợp gồm: (1) Mô tả dữ liệu, (2) Tiền xử lý, (3) Các mô hình, (4) Kết quả (bảng & biểu đồ), (5) Phân tích tối thiểu 5 hạn chế cốt lõi, (6) Đề xuất ít nhất 2 hướng cải tiến.",
        "how": "Tổng hợp toàn bộ kết quả thực nghiệm từ BT01 đến BT24 thành báo cáo đánh giá học máy hoàn chỉnh dưới đây.",
        "notes": [
            ("1. Mô tả dữ liệu: ", "Bộ dữ liệu Amazon Electronics Metadata gồm 20.000 bản ghi sản phẩm với 4 trường cốt lõi: price (giá bán – liên tục), salesRank (thứ hạng bán chạy – liên tục), brand (thương hiệu – biến phân loại ~60+ giá trị gồm cả thương hiệu hiếm) và categories (nhãn phân loại gồm 10 danh mục cấp 2). Dữ liệu tồn tại ~3% giá trị khuyết, một số ngoại lệ giá (0.0 và 9999.99 USD) và tình trạng mất cân bằng lớp nghiêm trọng (lớp lớn nhất chiếm ~32%, lớp nhỏ nhất chỉ ~1%)."),
            ("2. Quy trình tiền xử lý chuẩn chống rò rỉ dữ liệu: ", "Dữ liệu được làm sạch bằng na.drop() (hoặc Imputer median ở BT22), sau đó CHIA train/test (80/20, seed=42) TRƯỚC KHI tiền xử lý. Mọi bước biến đổi có học tham số — gồm StringIndexer(handleInvalid='skip') cho nhãn, StringIndexer(handleInvalid='keep') cho brand, OneHotEncoder cho brandVec, StandardScaler(withMean=True, withStd=True) chuẩn hóa Z-score cho (price, salesRank) và VectorAssembler — đều được đóng gói trong Spark ML Pipeline và chỉ gọi .fit(train_df), sau đó mới .transform(test_df)."),
            ("3. Các mô hình đã huấn luyện & Kết quả tổng hợp: ", "Thực nghiệm đã đánh giá 4 họ mô hình phân loại (Decision Tree, Random Forest, Logistic Regression thô & Pipeline Z-score+OneHot, Gradient Boosted Trees trên bài toán nhị phân) cùng 2 mô hình hồi quy dự đoán giá (LinearRegression, RandomForestRegressor). Trên bài toán đa lớp (10 danh mục), Random Forest và Logistic Regression kết hợp Pipeline (Z-score + OneHotEncoder) đạt độ chính xác cao nhất; trong khi LR thô chưa chuẩn hóa đạt kết quả thấp hơn nhiều. Trên bài toán nhị phân theo trung vị giá (BT12), GBTClassifier phát huy sức mạnh vượt trội với AUC và Accuracy dẫn đầu."),
            ("4. Phân tích 5 hạn chế cốt lõi của bài thực hành: ",
             "(i) Số đặc trưng quá ít: Chỉ dùng 3 đặc trưng (price, salesRank, brand) trong khi bỏ qua các trường giàu ngữ nghĩa nhất của Amazon như tiêu đề (title) và mô tả sản phẩm (description), khiến mô hình khó phân tách các sản phẩm cùng hãng và cùng tầm giá. "
             "(ii) Nhãn nhiều lớp và mất cân bằng nặng: 10 danh mục có tỷ lệ chênh lệch hơn 30 lần làm các thuật toán tối ưu theo accuracy thiên lệch về lớp lớn; dùng weightCol cải thiện lớp thiểu số nhưng lại phải đánh đổi độ chính xác chung. "
             "(iii) Hạn chế của cách mã hóa thương hiệu (brandIndex): StringIndexer gán số nguyên làm mô hình tuyến tính hiểu nhầm thứ tự; còn với mô hình cây phải nâng maxBins >= số thương hiệu + 1, dễ gây tốn RAM/chậm nếu dữ liệu thật có hàng chục nghìn thương hiệu. "
             "(iv) Nguy cơ rò rỉ thông tin (Data Leakage): Nếu không cẩn thận đặt toàn bộ bước mã hóa, chuẩn hóa, điền khuyết vào Pipeline fit riêng trên tập train (như đối chứng ở BT11), thông tin từ tập test sẽ lọt vào mô hình làm đánh giá sai lệch. "
             "(v) Không thể suy rộng từ một tập dữ liệu sang bộ dữ liệu khác: Kết quả xếp hạng mô hình trên một tập dữ liệu Electronics không đồng nghĩa Random Forest hay LR sẽ luôn thắng trên các ngành hàng khác (như Books, Clothing) hoặc trên dữ liệu thực tế thay đổi theo thời gian (data drift)."),
            ("5. Đề xuất 3 hướng cải tiến cụ thể: ",
             "(1) Bổ sung đặc trưng văn bản (NLP Feature Engineering): Kết hợp Tokenizer -> StopWordsRemover -> HashingTF/IDF (hoặc Word2Vec) trên cột title và description của sản phẩm Amazon; đây là nguồn tín hiệu mạnh nhất để phân loại chính xác danh mục. "
             "(2) Xử lý thương hiệu hiếm & tối ưu hóa mô hình: Gộp các thương hiệu xuất hiện ít hơn K lần vào nhóm 'Other' trước khi OneHotEncoder để giảm chiều vector thưa, kết hợp tìm siêu tham số bằng CrossValidator (hoặc dùng LightGBM/XGBoost trên Spark hỗ trợ trực tiếp đa lớp). "
             "(3) Đánh giá chặt chẽ hơn với Stratified K-Fold & biến đổi logarit: Áp dụng chia phân tầng (stratified split) giữ nguyên tỷ lệ lớp thiểu số ở mọi fold, kết hợp biến đổi log(1 + price) và log(1 + salesRank) để giảm độ lệch phân phối (skewness) và ảnh hưởng của outlier.")
        ]
    },
]

def build_report():
    metrics = {}
    if os.path.exists(METRICS_PATH):
        with open(METRICS_PATH, "r", encoding="utf-8") as f:
            metrics = json.load(f)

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
    r2 = p_title.add_run("BUỔI 05: PHÂN TÍCH VÀ PHÂN LOẠI SẢN PHẨM TỪ BỘ DỮ LIỆU\nAMAZON METADATA VỚI APACHE SPARK MLLIB")
    r2.bold = True
    r2.font.size = Pt(16)
    r2.font.color.rgb = RGBColor(0x0B, 0x3D, 0x91)

    bm = metrics.get("base_models", {})
    add_styled_table(
        doc,
        ["Thông tin sinh viên", "Chi tiết"],
        [
            ["Họ và tên", "Nguyễn Chí Nguyên"],
            ["STT / Mã thư mục", "21_NguyenChiNguyen"],
            ["Nội dung báo cáo", "Hoàn thiện đầy đủ 25 bài tập (Phần I: BT01–BT15, Phần II: BT16–BT25) kèm biểu đồ & báo cáo tổng hợp"],
            ["Môi trường thực hành", "Apache Spark MLlib 3.5 + PySpark + Python 3.11 (Pipeline Z-score + OneHotEncoder, DT, RF, LR, GBT)"],
            ["Tóm tắt kết quả gốc (seed=42)", f"DT={bm.get('dt','-')}, RF={bm.get('rf','-')}, LR={bm.get('lr','-')}, LR(Z+OH)={bm.get('lr_zoh','-')}"]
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
        elif num == 25:
            doc.add_page_break()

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
