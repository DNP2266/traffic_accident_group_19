# Phân tích tai nạn giao thông tại Vương quốc Anh (2005–2017)

Dự án phân tích dữ liệu khám phá (EDA), nghiên cứu sự thay đổi về mức độ nghiêm trọng của các vụ tai nạn giao thông theo đặc điểm thời gian, loại đường, phương tiện và điều kiện môi trường tại Vương quốc Anh trong giai đoạn 2005–2017.

---

## Cau hoi phan tich

### Câu hỏi nghiên cứu chính

Mức độ nghiêm trọng của các vụ tai nạn giao thông tại Vương quốc Anh thay đổi như thế nào theo loại đường, đặc điểm phương tiện, yếu tố thời gian và điều kiện môi trường trong giai đoạn 2005–2017?

- **Câu hỏi trọng tâm định lượng:** Tỷ lệ vụ có người chết hoặc bị thương nặng (KSI — Killed or Seriously Injured) khác nhau thế nào giữa các nhóm tuổi xe và giữa các loại đường, và tổ hợp nào có tỷ lệ cao nhất tại Vương quốc Anh trong giai đoạn 2005–2017?

### Các câu hỏi nghiên cứu phụ

**1. Mức độ nghiêm trọng của tai nạn và các yếu tố thời gian**

- Mức độ nghiêm trọng của tai nạn có thay đổi theo các ngày khác nhau trong tuần không?
- Tỷ lệ các vụ tai nạn chết người và nghiêm trọng đã thay đổi như thế nào từ năm 2005 đến năm 2017?
- Các vụ tai nạn chết người và nghiêm trọng xảy ra thường xuyên nhất vào khoảng thời gian nào trong ngày?

**2. Phân tích rủi ro theo loại đường**

- Loại đường nào có tỷ lệ tai nạn chết người và nghiêm trọng cao nhất?
- Mức độ nghiêm trọng của tai nạn có khác biệt giữa khu vực đô thị và nông thôn không?
- Những loại đường nào có liên quan đến tỷ lệ tai nạn chết người và nghiêm trọng cao hơn?

**3. Đặc điểm phương tiện**

- Mức độ nghiêm trọng của tai nạn khác nhau như thế nào giữa xe máy, ô tô, xe buýt và xe tải hạng nặng?
- Những loại phương tiện nào thường xuyên liên quan đến tai nạn nhất?
- Tuổi đời của phương tiện có mối liên hệ với mức độ nghiêm trọng của tai nạn không?

**4. Điều kiện môi trường**

- Tình trạng mặt đường (khô, ướt, có tuyết, đóng băng, v.v.) có mối liên hệ như thế nào với mức độ nghiêm trọng của tai nạn?
- Mức độ nghiêm trọng của tai nạn thay đổi như thế nào trong các điều kiện thời tiết khác nhau?

**5. Phân tích kết hợp**

- Mối quan hệ giữa tuổi đời phương tiện và mức độ nghiêm trọng của tai nạn có thay đổi theo từng loại đường không?

### Phạm vi phân tích

Phân tích tập trung vào thống kê mô tả, phân phối tần suất, tỷ lệ, so sánh và mối quan hệ giữa các biến.

Dự án không nhằm mục đích xác định mối quan hệ nhân quả trực tiếp giữa các đặc điểm của vụ tai nạn và mức độ nghiêm trọng của tai nạn.

---

## Nguon du lieu

Dự án sử dụng hai bộ dữ liệu thuộc bộ dữ liệu mở về an toàn giao thông đường bộ của Vương quốc Anh (UK Road Safety Open Data), được công bố bởi Bộ Giao thông Vận tải Vương quốc Anh (Department for Transport - DfT).

| Bộ dữ liệu | Mô tả | Mục đích sử dụng chính |
|---|---|---|
| `Accident_Information.csv` | Thông tin về các vụ tai nạn giao thông | Mức độ nghiêm trọng, ngày, giờ, loại đường, thời tiết và tình trạng mặt đường |
| `Vehicle_Information.csv` | Thông tin về các phương tiện tham gia tai nạn | Loại phương tiện, tuổi đời phương tiện và các đặc điểm liên quan |

### Nguồn dữ liệu

- **Thông tin tai nạn:** https://www.kaggle.com/datasets/tsiaras/uk-road-safety-accidents-and-vehicles?select=Accident_Information.csv
- **Thông tin phương tiện:** https://www.kaggle.com/datasets/tsiaras/uk-road-safety-accidents-and-vehicles?select=Vehicle_Information.csv
- **Đơn vị công bố:** Bộ Giao thông Vận tải Vương quốc Anh (UK Department for Transport - DfT).
- **Giai đoạn nghiên cứu:** 2005–2017.
- **Giấy phép:** https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/

### Tích hợp dữ liệu

Hai bộ dữ liệu được tích hợp thông qua mã định danh chung của vụ tai nạn:

- `Accident_Index`

Bộ dữ liệu tai nạn chứa thông tin ở cấp độ vụ tai nạn, trong khi bộ dữ liệu phương tiện chứa thông tin ở cấp độ phương tiện. Do đó, một vụ tai nạn có thể tương ứng với nhiều bản ghi phương tiện. Vì `Vehicle_Information.csv` dừng ở năm 2016, phần giao đầy đủ cả hai bộ dữ liệu theo `Accident_Index` phủ giai đoạn **2005–2016** (`1.389.724` vụ duy nhất / `2.058.408` lượt phương tiện).

### Các biến chính phục vụ phân tích

| Biến | Bộ dữ liệu | Mô tả |
|---|---|---|
| `Accident_Severity` | Tai nạn | Phân loại mức độ nghiêm trọng của vụ tai nạn |
| `Date` | Tai nạn | Ngày xảy ra tai nạn |
| `Time` | Tai nạn | Thời gian xảy ra tai nạn |
| `Day_of_Week` | Tai nạn | Ngày trong tuần |
| `Road_Type` | Tai nạn | Loại đường |
| `Urban_or_Rural_Area` | Tai nạn | Phân loại khu vực đô thị hoặc nông thôn |
| `Road_Surface_Conditions` | Tai nạn | Tình trạng mặt đường |
| `Weather_Conditions` | Tai nạn | Điều kiện thời tiết |
| `Vehicle_Type` | Phương tiện | Loại phương tiện |
| `Age_of_Vehicle` | Phương tiện | Tuổi đời của phương tiện |

Để xem mô tả chi tiết, đơn vị đo, kiểu dữ liệu và các giá trị hợp lệ của tất cả các cột, tham khảo file `tai_lieu/tu_dien_du_lieu.md`.

---

## Cach chay

### 3.1. Sao chép repository

```bash
git clone https://github.com/DNP2266/traffic_accident_group_19.git
cd traffic_accident_group_19
```

### 3.2. Tạo môi trường ảo

**Windows PowerShell:**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3.3. Cài đặt các thư viện cần thiết

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 3.4. Tải các bộ dữ liệu gốc

Tải xuống hai file sau từ nguồn dữ liệu chính thức của Bộ Giao thông Vận tải Vương quốc Anh:

- `Accident_Information.csv`
- `Vehicle_Information.csv`

Đặt cả hai file vào thư mục:

```text
data/raw/
```

Không chỉnh sửa các bộ dữ liệu gốc.

Nếu dữ liệu gốc không được đưa vào repository, hãy làm theo hướng dẫn tải dữ liệu trong file `data/raw/CACH_LAY_DU_LIEU.md`.

### 3.5. Chạy toàn bộ quy trình phân tích

```bash
python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
```

### 3.6. Chạy từng giai đoạn riêng biệt

```bash
python chay.py --giai-doan nap
python chay.py --giai-doan lam-sach
python chay.py --giai-doan phan-tich
python chay.py --giai-doan bieu-do
```

### 3.7. Chạy kiểm thử

```bash
pytest -q
```

### Kết quả đầu ra

Sau khi chương trình chạy thành công, các kết quả sau sẽ được tạo ra:

- Bộ dữ liệu sau xử lý trong `data/processed/`.
- Các bảng kết quả phân tích trong `ket_qua/bang/`.
- Các biểu đồ trực quan hóa trong `ket_qua/hinh/`.
- Thống kê tổng hợp trong `ket_qua/tom_tat.json`.
- Nhật ký thực thi trong `ket_qua/nhat_ky.log`.

---

## Cau truc thu muc

```text
traffic_accident_group_19/
│
├── README.md
├── PHAN_CONG.md
├── requirements.txt
├── cau_hinh.yaml
├── chay.py
├── .gitignore
│
├── data/
│   ├── raw/
│   │   └── CACH_LAY_DU_LIEU.md
│   ├── external/
│   ├── interim/
│   └── processed/
│
├── src/
│   └── ten_goi/
│       ├── __init__.py
│       ├── cau_hinh.py
│       ├── lop_co_so.py
│       ├── nap.py
│       ├── lam_sach.py
│       ├── phan_tich.py
│       └── bieu_do.py
│
├── tests/
│   ├── du_lieu_mau/
│   ├── test_nap.py
│   ├── test_lam_sach.py
│   ├── test_phan_tich.py
│   └── test_bieu_do.py
│
├── notebooks/
│   └── 1.0-khao-sat-ban-dau.ipynb
│
├── ket_qua/
│   ├── hinh/
│   ├── bang/
│   ├── tom_tat.json
│   └── nhat_ky.log
│
└── tai_lieu/
    ├── BAO_CAO.pdf
    ├── SLIDE.pdf
    └── tu_dien_du_lieu.md
```

---

## Danh sach lop

Dự án sử dụng lập trình hướng đối tượng (OOP) để phân chia trách nhiệm giữa các thành phần: nạp dữ liệu, làm sạch dữ liệu, phân tích và trực quan hóa.

| Tên lớp | File | Chức năng |
|---|---|---|
| `LoiDuAnError` *(và các lớp con)*, `BoNapDuLieu` *(ABC)* | `src/ten_goi/lop_co_so.py` | Định nghĩa cây ngoại lệ nghiệp vụ chung và giao diện trừu tượng (`@abstractmethod`) cho các lớp nạp dữ liệu |
| `NapCSV`, `NapExcel` | `src/ten_goi/nap.py` | Kế thừa `BoNapDuLieu` để nạp dữ liệu từ tệp CSV (hỗ trợ nhiều bảng mã) và tệp Excel |
| `BoLamSach` | `src/ten_goi/lam_sach.py` | Xử lý giá trị thiếu, dữ liệu trùng lặp, kiểu dữ liệu không chính xác và chuẩn hóa danh mục theo `cau_hinh.yaml` |
| `BoPhanTichTaiNan` *(và các lớp thành phần theo từng trục)* | `src/ten_goi/phan_tich.py` | Tính toán thống kê mô tả, tỷ lệ nghiêm trọng cấp vụ và giải quyết các câu hỏi phân tích |
| `BangSoLieuBieuDo`, `BoVeBieuDo` | `src/ten_goi/bieu_do.py` | Xác thực đầu vào, khử trùng lặp cấp vụ, dựng 5 bảng số liệu và xuất 5 biểu đồ PNG (≥ 150 dpi) |
| `CauHinh` | `src/ten_goi/cau_hinh.py` | Đọc và kiểm tra tính hợp lệ của cấu hình dự án từ `cau_hinh.yaml` |

Danh sách lớp trên khớp với phần cài đặt thực tế trong `src/ten_goi/`.

---

## Quyet dinh lam sach du lieu

Dữ liệu gốc có thể chứa nhiều vấn đề liên quan đến chất lượng dữ liệu. Quy trình làm sạch sẽ xác định và xử lý những vấn đề này trước khi tiến hành phân tích.

| Vấn đề chất lượng dữ liệu | Phương pháp xử lý | Lý do |
|---|---|---|
| Giá trị thiếu | Phân tích số lượng giá trị thiếu theo từng cột; áp dụng phương pháp xử lý phù hợp tùy theo từng biến | Tránh điền giá trị thiếu không phù hợp và làm mất thông tin không cần thiết |
| Bản ghi trùng lặp | Xác định và loại bỏ các bản ghi thực sự trùng lặp bằng các mã định danh phù hợp | Tránh để các quan sát trùng lặp ảnh hưởng đến kết quả thống kê |
| Kiểu dữ liệu không chính xác | Chuyển đổi các cột ngày, giờ, số và phân loại về kiểu dữ liệu phù hợp | Đảm bảo việc phân nhóm và tính toán chính xác |
| Danh mục không nhất quán | Chuẩn hóa nhãn danh mục và xử lý các cách biểu diễn không đồng nhất | Đảm bảo các danh mục có cùng ý nghĩa được phân tích chung |
| Giá trị không hợp lệ | Kiểm tra giá trị dựa trên phạm vi hợp lệ và định nghĩa danh mục đã được tài liệu hóa | Tránh để các quan sát không hợp lệ làm sai lệch kết quả phân tích |

### Những lưu ý quan trọng khi làm sạch dữ liệu

- Giữ nguyên các file dữ liệu gốc trong `data/raw/`.
- Không tự động xóa tất cả các dòng chứa giá trị thiếu.
- Phân biệt giá trị thiếu với các danh mục hợp lệ như `Unknown` hoặc `Data missing`.
- Kiểm tra mối quan hệ giữa các bản ghi tai nạn và phương tiện trước khi gộp dữ liệu.
- Ghi lại số lượng giá trị thiếu, bản ghi trùng lặp, kiểu dữ liệu không chính xác và các danh mục đã được chuẩn hóa trong quá trình làm sạch.
- Tách biệt các quan sát ở cấp độ vụ tai nạn và cấp độ phương tiện khi tính toán tỷ lệ.

Các quyết định làm sạch dữ liệu chi tiết và số liệu thống kê được trình bày trong báo cáo dự án.

---

## Ket qua chinh

Phần này trình bày các kết quả phân tích chính nhằm trả lời những câu hỏi nghiên cứu đã đề ra trên phần giao đầy đủ hai nguồn giai đoạn `2005–2016` (`1.389.724` vụ duy nhất / `2.058.408` lượt phương tiện). Các chỉ số bổ sung từ `phan_tich.py` sẽ tiếp tục được đồng bộ 100% với `ket_qua/tom_tat.json` sau lần chạy toàn tuyến cuối cùng.

### 7.1. Mức độ nghiêm trọng của tai nạn và các yếu tố thời gian

- Phân phối mức độ nghiêm trọng của tai nạn theo các ngày trong tuần.
- Sự thay đổi tỷ lệ tai nạn chết người và nghiêm trọng trong giai đoạn 2005–2016.
- Các khoảng thời gian có tần suất xảy ra tai nạn chết người và nghiêm trọng cao nhất.

**Kết luận chính:** Tỷ lệ vụ nghiêm trọng/tử vong (KSI) tăng dần từ `13,7%` (`2005`) lên đỉnh **`17,1%`** (`2016`); khung giờ **Đêm (`00–05h`)** có tỷ lệ KSI cao vượt trội ở cả ba loại đường chính (`Đường đôi: 24,3%`, `Đường 1 làn/chiều: 22,7%`, `Vòng xuyến: 16,6%`).

### 7.2. Phân tích rủi ro theo loại đường

- So sánh tỷ lệ tai nạn chết người và nghiêm trọng giữa các loại đường.
- Phân tích sự khác biệt về mức độ nghiêm trọng của tai nạn giữa khu vực đô thị và nông thôn.
- Xác định loại đường có tỷ lệ tai nạn nghiêm trọng cao nhất.

**Kết luận chính:** Đường 1 làn/chiều (`Single carriageway`) và Đường đôi (`Dual carriageway`) có tỷ lệ KSI cao hơn rõ rệt so với Vòng xuyến (`Roundabout`, thấp nhất ở mức `7,7%–16,6%` tùy nhóm tuổi xe và khung giờ).

### 7.3. Đặc điểm phương tiện

- So sánh mức độ tham gia vào các vụ tai nạn giữa các loại phương tiện.
- Phân phối mức độ nghiêm trọng của tai nạn theo các nhóm tuổi đời phương tiện.
- Xác định các loại phương tiện và nhóm tuổi phương tiện có tỷ lệ tai nạn nghiêm trọng và chết người cao hơn.

**Kết luận chính:** **Xe máy (`28,6%`)** có tỷ lệ KSI cao gần gấp đôi trung bình chung (`14,8%`) và hơn gấp đôi **Ô tô con / Taxi (`13,3%`)**; tiếp theo là **Xe tải nặng HGV (`19,8%`)** và **Xe đạp (`18,7%`)**. Theo tuổi xe, nhóm **trên 15 năm** ghi nhận tỷ lệ KSI cao nhất.

### 7.4. Điều kiện môi trường

- So sánh mức độ nghiêm trọng của tai nạn theo tình trạng mặt đường.
- So sánh mức độ nghiêm trọng của tai nạn theo điều kiện thời tiết.

**Kết luận chính:** **Sương mù (`16,9%`)** ghi nhận tỷ lệ KSI cao nhất; tiếp theo là **Quang đãng (`15,2%`)** cao hơn **Mưa (`13,3%`)** và **Tuyết (`10,6%`)**, phản ánh tương quan với tốc độ lưu thông cao hơn khi trời khô ráo (không suy diễn nhân quả).

### 7.5. Phân tích kết hợp

- So sánh mức độ nghiêm trọng của tai nạn giữa các nhóm tuổi phương tiện và các loại đường.
- Xác định những tổ hợp có tỷ lệ tai nạn chết người và nghiêm trọng cao hơn.

**Kết luận chính:** Tổ hợp có tỷ lệ KSI cao nhất là **Xe trên 15 năm × Đường 1 làn/chiều (`Single carriageway`)** đạt **`20,3%`** (`n = 54.959` vụ), tiếp theo là **Xe trên 15 năm × Đường đôi (`Dual carriageway`)** đạt **`18,6%`** (`n = 9.290` vụ); thấp nhất là **Xe 8–11 năm × Vòng xuyến (`Roundabout`)** đạt **`7,7%`** (`n = 27.420` vụ).

### Các biểu đồ trực quan hóa chính

Dự án tạo ra 5 biểu đồ PNG (≥ 150 dpi) trong `ket_qua/hinh/` nhằm hỗ trợ trình bày và làm rõ những kết quả phân tích:

1. `h1_to_hop_tuoi_xe_va_loai_duong.png`: Bản đồ nhiệt tỷ lệ KSI theo tổ hợp nhóm tuổi xe × loại đường.
2. `h2_loai_duong_va_khung_gio.png`: Tỷ lệ KSI theo 3 loại đường phổ biến và 4 khung giờ trong ngày.
3. `h3_nhom_phuong_tien.png`: So sánh tỷ lệ KSI giữa các nhóm phương tiện kèm đường trung bình chung.
4. `h4_dieu_kien_moi_truong.png`: So sánh tỷ lệ KSI theo các điều kiện thời tiết.
5. `h5_xu_huong_theo_nam.png`: Xu hướng số vụ khớp và tỷ lệ KSI qua các năm 2005–2016.

Tất cả các kết quả định lượng trong phần này phải thống nhất với file `ket_qua/tom_tat.json`, báo cáo cuối kỳ và bài thuyết trình.

---

## Moi truong

| Thành phần | Phiên bản |
|---|---|
| Python | Python 3.12.10 / 3.15.0 |
| Hệ điều hành | Windows 11 |
| Thư viện lõi | `pandas==3.1.2`, `numpy==2.5.5`, `matplotlib==3.11.2`, `PyYAML==6.0.5`, `pytest==9.2.0` |

Các thư viện phụ thuộc đầy đủ được ghim phiên bản bằng `==` trong file `requirements.txt`.
