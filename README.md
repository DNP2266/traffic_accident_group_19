# Phân tích tai nạn giao thông tại Vương quốc Anh (2005–2017)

Dự án phân tích dữ liệu khám phá (EDA), nghiên cứu sự thay đổi về mức độ nghiêm trọng của các vụ tai nạn giao thông theo đặc điểm thời gian, loại đường, phương tiện và điều kiện môi trường tại Vương quốc Anh trong giai đoạn 2005–2017.

---

## Mục lục

- [1. Câu hỏi phân tích](#1-câu-hỏi-phân-tích)
  - [Câu hỏi nghiên cứu chính](#câu-hỏi-nghiên-cứu-chính)
  - [Các câu hỏi nghiên cứu phụ](#các-câu-hỏi-nghiên-cứu-phụ)
  - [Phạm vi phân tích](#phạm-vi-phân-tích)
- [2. Nguồn dữ liệu](#2-nguồn-dữ-liệu)
  - [Nguồn dữ liệu](#nguồn-dữ-liệu)
  - [Tích hợp dữ liệu](#tích-hợp-dữ-liệu)
  - [Các biến chính phục vụ phân tích](#các-biến-chính-phục-vụ-phân-tích)
- [3. Hướng dẫn chạy chương trình](#3-hướng-dẫn-chạy-chương-trình)
  - [Sao chép repository](#1-sao-chép-repository)
  - [Tạo môi trường ảo](#2-tạo-môi-trường-ảo)
  - [Cài đặt thư viện](#3-cài-đặt-các-thư-viện-cần-thiết)
  - [Tải dữ liệu](#4-tải-các-bộ-dữ-liệu-gốc)
  - [Chạy toàn bộ chương trình](#5-chạy-toàn-bộ-quy-trình-phân-tích)
  - [Chạy từng giai đoạn](#6-chạy-từng-giai-đoạn-riêng-biệt)
  - [Chạy kiểm thử](#7-chạy-kiểm-thử)
  - [Kết quả đầu ra](#kết-quả-đầu-ra)
- [4. Cấu trúc thư mục](#4-cấu-trúc-thư-mục)
- [5. Danh sách các lớp](#5-danh-sách-các-lớp)
- [6. Các quyết định trong quá trình làm sạch dữ liệu](#6-các-quyết-định-trong-quá-trình-làm-sạch-dữ-liệu)
- [7. Kết quả chính](#7-kết-quả-chính)
- [8. Môi trường thực thi](#8-môi-trường-thực-thi)

---

## 1. Câu hỏi phân tích

### Câu hỏi nghiên cứu chính

Mức độ nghiêm trọng của các vụ tai nạn giao thông tại Vương quốc Anh thay đổi như thế nào theo loại đường, đặc điểm phương tiện, yếu tố thời gian và điều kiện môi trường trong giai đoạn 2005–2017?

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

## 2. Nguồn dữ liệu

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

Bộ dữ liệu tai nạn chứa thông tin ở cấp độ vụ tai nạn, trong khi bộ dữ liệu phương tiện chứa thông tin ở cấp độ phương tiện. Do đó, một vụ tai nạn có thể tương ứng với nhiều bản ghi phương tiện.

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

## 3. Hướng dẫn chạy chương trình

### 3.1. Sao chép repository

```bash
git clone <GITHUB_REPOSITORY_URL>
cd Traffic_Accidents_Vehicles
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

## 4. Cấu trúc thư mục

```text
Traffic_Accidents_Vehicles/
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

## 5. Danh sách các lớp

Dự án sử dụng lập trình hướng đối tượng (OOP) để phân chia trách nhiệm giữa các thành phần: nạp dữ liệu, làm sạch dữ liệu, phân tích và trực quan hóa.

| Tên lớp | File | Chức năng |
|---|---|---|
| [Tên lớp cơ sở trừu tượng thực tế] | `lop_co_so.py` | Định nghĩa giao diện chung cho các lớp nạp hoặc xử lý dữ liệu |
| [Tên lớp con thứ nhất] | `nap.py` | Nạp bộ dữ liệu tai nạn |
| [Tên lớp con thứ hai] | `nap.py` | Nạp bộ dữ liệu phương tiện |
| [Tên lớp làm sạch thực tế] | `lam_sach.py` | Xử lý giá trị thiếu, dữ liệu trùng lặp, kiểu dữ liệu không chính xác và chuẩn hóa danh mục |
| [Tên lớp phân tích thực tế] | `phan_tich.py` | Tính toán thống kê mô tả và giải quyết các câu hỏi phân tích |
| [Tên lớp trực quan hóa thực tế] | `bieu_do.py` | Tạo và xuất các biểu đồ phân tích |
| [Tên lớp cấu hình thực tế] | `cau_hinh.py` | Đọc và kiểm tra tính hợp lệ của cấu hình dự án |

Danh sách lớp cuối cùng phải khớp với phần cài đặt thực tế trong mã nguồn.

---

## 6. Các quyết định trong quá trình làm sạch dữ liệu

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

## 7. Kết quả chính

Phần này trình bày các kết quả phân tích chính nhằm trả lời những câu hỏi nghiên cứu đã đề ra.

**Lưu ý:** Các kết quả định lượng bên dưới cần được cập nhật sau khi chạy hoàn chỉnh chương trình phân tích. Không đưa vào các giá trị ước tính hoặc chưa được kiểm chứng.

### 7.1. Mức độ nghiêm trọng của tai nạn và các yếu tố thời gian

- Phân phối mức độ nghiêm trọng của tai nạn theo các ngày trong tuần.
- Sự thay đổi tỷ lệ tai nạn chết người và nghiêm trọng trong giai đoạn 2005–2017.
- Các khoảng thời gian có tần suất xảy ra tai nạn chết người và nghiêm trọng cao nhất.

**Kết luận chính:** [Điền kết quả định lượng nổi bật nhất.]

### 7.2. Phân tích rủi ro theo loại đường

- So sánh tỷ lệ tai nạn chết người và nghiêm trọng giữa các loại đường.
- Phân tích sự khác biệt về mức độ nghiêm trọng của tai nạn giữa khu vực đô thị và nông thôn.
- Xác định loại đường có tỷ lệ tai nạn nghiêm trọng cao nhất.

**Kết luận chính:** [Điền loại đường có tỷ lệ cao nhất và tỷ lệ phần trăm tương ứng.]

### 7.3. Đặc điểm phương tiện

- So sánh mức độ tham gia vào các vụ tai nạn giữa các loại phương tiện.
- Phân phối mức độ nghiêm trọng của tai nạn theo các nhóm tuổi đời phương tiện.
- Xác định các loại phương tiện và nhóm tuổi phương tiện có tỷ lệ tai nạn nghiêm trọng và chết người cao hơn.

**Kết luận chính:** [Điền kết quả phân tích nổi bật nhất liên quan đến phương tiện.]

### 7.4. Điều kiện môi trường

- So sánh mức độ nghiêm trọng của tai nạn theo tình trạng mặt đường.
- So sánh mức độ nghiêm trọng của tai nạn theo điều kiện thời tiết.

**Kết luận chính:** [Điền kết quả phân tích nổi bật nhất liên quan đến môi trường.]

### 7.5. Phân tích kết hợp

- So sánh mức độ nghiêm trọng của tai nạn giữa các nhóm tuổi phương tiện và các loại đường.
- Xác định những tổ hợp có tỷ lệ tai nạn chết người và nghiêm trọng cao hơn.

**Kết luận chính:** [Điền kết quả phân tích kết hợp nổi bật nhất.]

### Các biểu đồ trực quan hóa chính

Dự án tạo ra các biểu đồ nhằm hỗ trợ trình bày và làm rõ những kết quả phân tích:

1. Phân phối mức độ nghiêm trọng của tai nạn.
2. Xu hướng mức độ nghiêm trọng của tai nạn theo thời gian.
3. Tỷ lệ tai nạn chết người và nghiêm trọng theo loại đường.
4. Mức độ nghiêm trọng của tai nạn theo loại phương tiện và nhóm tuổi phương tiện.
5. Mức độ nghiêm trọng của tai nạn theo tình trạng mặt đường và điều kiện thời tiết.
6. Mối quan hệ giữa tuổi đời phương tiện và mức độ nghiêm trọng của tai nạn theo từng loại đường.

Tất cả các kết quả định lượng trong phần này phải thống nhất với file `ket_qua/tom_tat.json`, báo cáo cuối kỳ và bài thuyết trình.

---

## 8. Môi trường thực thi

| Thành phần | Phiên bản |
|---|---|
| Python | Python 3.12.10 |
| Hệ điều hành | Windows 11 |

Các thư viện phụ thuộc được khai báo trong file `requirements.txt`.
