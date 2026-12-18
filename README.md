# Phân tích tai nạn giao thông tại Vương quốc Anh (2005–2017)

Dự án phân tích dữ liệu khám phá (EDA), nghiên cứu sự thay đổi về mức độ nghiêm trọng của các vụ tai nạn giao thông theo đặc điểm thời gian, loại đường, phương tiện và điều kiện môi trường tại Vương quốc Anh trong giai đoạn 2005–2017.

---

## Cau hoi phan tich

### Câu hỏi nghiên cứu chính

Mức độ nghiêm trọng của các vụ tai nạn giao thông tại Vương quốc Anh khác nhau như thế nào theo loại đường, đặc điểm phương tiện, yếu tố thời gian và điều kiện môi trường?

**Câu hỏi trọng tâm định lượng:** Tỷ lệ vụ tai nạn có người chết hoặc bị thương nặng (KSI — Killed or Seriously Injured) khác nhau như thế nào giữa các nhóm tuổi xe và các loại đường? Tổ hợp nhóm tuổi xe và loại đường nào có tỷ lệ KSI cao nhất trong giai đoạn dữ liệu ghép 2005–2016?

### Các câu hỏi nghiên cứu phụ

**1. Yếu tố thời gian**

- Tỷ lệ KSI khác nhau như thế nào giữa các khung giờ trong ngày?
- Tỷ lệ KSI thay đổi như thế nào giữa các loại đường và khung giờ?
- Số vụ tai nạn và tỷ lệ KSI biến động như thế nào trong giai đoạn 2005–2016?

**2. Đặc điểm loại đường**

- Loại đường nào có tỷ lệ KSI cao nhất và thấp nhất?
- Tỷ lệ KSI của từng loại đường chênh lệch như thế nào so với tỷ lệ chung?

**3. Đặc điểm phương tiện**

- Nhóm phương tiện nào có tỷ lệ KSI cao nhất?
- Số lượt phương tiện tham gia tai nạn phân bố như thế nào giữa các nhóm?
- Nhóm tuổi xe nào có tỷ lệ KSI cao nhất và thấp nhất?

**4. Điều kiện môi trường**

- Tỷ lệ KSI khác nhau như thế nào giữa các điều kiện thời tiết?
- Điều kiện thời tiết nào ghi nhận tỷ lệ KSI cao nhất?

**5. Phân tích kết hợp**

- Tỷ lệ KSI thay đổi như thế nào giữa các tổ hợp nhóm tuổi xe và loại đường?
- Tổ hợp nào có tỷ lệ KSI cao nhất trong các nhóm đủ ngưỡng mẫu?

### Phạm vi phân tích

Dự án sử dụng phương pháp phân tích dữ liệu khám phá (EDA), thống kê mô tả, phân phối tần suất, tính tỷ lệ và so sánh giữa các nhóm dữ liệu.

Dữ liệu tai nạn bao phủ giai đoạn 2005–2017. Tuy nhiên, do dữ liệu phương tiện kết thúc vào năm 2016, các kết quả phân tích trên dữ liệu ghép được giới hạn trong giai đoạn 2005–2016.

### Phương pháp tính tỷ lệ KSI

Tỷ lệ KSI được xác định bằng công thức:

KSI (%) = Số vụ tai nạn thuộc nhóm Fatal hoặc Serious / Tổng số vụ tai nạn hợp lệ × 100

Trong đó:

- `Fatal`: Vụ tai nạn có người tử vong.
- `Serious`: Vụ tai nạn có người bị thương nặng.
- `Slight`: Vụ tai nạn có mức độ nhẹ.

Đơn vị thống kê tỷ lệ KSI là vụ tai nạn duy nhất, được xác định thông qua `Accident_Index`.

Đối với các phân tích theo đặc điểm phương tiện, một vụ tai nạn có thể xuất hiện trong nhiều nhóm khác nhau nhưng chỉ được tính một lần trong mỗi nhóm.

Ngưỡng mẫu tối thiểu khi xếp hạng là 30 vụ tai nạn. Các nhóm không xác định và nhóm khác được giữ lại trong bảng thống kê nhưng được loại khỏi phép xếp hạng tương ứng.

### Giới hạn nghiên cứu

Tỷ lệ KSI phản ánh mức độ nghiêm trọng trong các vụ tai nạn đã được ghi nhận, không phải xác suất xảy ra tai nạn trên tổng số phương tiện tham gia giao thông.

Do không có đầy đủ dữ liệu về lưu lượng giao thông, quãng đường di chuyển và mức độ tiếp xúc giao thông, dự án không nhằm xác định nguy cơ tai nạn tuyệt đối hoặc chứng minh mối quan hệ nhân quả giữa các yếu tố.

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

Hai bộ dữ liệu được tích hợp thông qua mã định danh chung của vụ tai nạn là `Accident_Index`.

Bộ dữ liệu tai nạn chứa thông tin ở cấp độ vụ tai nạn, trong khi bộ dữ liệu phương tiện chứa thông tin ở cấp độ phương tiện. Một vụ tai nạn có thể liên quan đến nhiều phương tiện.

Do dữ liệu phương tiện kết thúc vào năm 2016, phạm vi phân tích trên dữ liệu ghép được giới hạn trong giai đoạn **2005–2016**.

Phương pháp tích hợp sử dụng phép ghép `inner join` theo `Accident_Index`, với quan hệ một-nhiều (`one_to_many`) giữa bảng tai nạn và bảng phương tiện.

#### Thống kê trước và sau khi ghép

| Chỉ tiêu | Số lượng |
|---|---:|
| Số vụ tai nạn trước ghép (2005–2016) | 1.917.127 |
| Số lượt phương tiện trước ghép (2005–2016) | 2.058.408 |
| Số vụ tai nạn duy nhất sau ghép | 1.389.639 |
| Số lượt phương tiện sau ghép | 2.058.281 |
| Số vụ tai nạn không khớp | 527.488 |
| Số lượt phương tiện không khớp | 127 |
| Số bản ghi ghép có năm không nhất quán | 0 |

Các số liệu trên được kiểm chứng trực tiếp từ hai bộ dữ liệu đã làm sạch.

#### Đơn vị phân tích

- **Cấp vụ tai nạn:** Sử dụng `Accident_Index` để xác định số vụ duy nhất, số vụ nghiêm trọng, tổng số người thương vong và tỷ lệ KSI.
- **Cấp phương tiện:** Sử dụng cặp khóa `Accident_Index` và `Vehicle_Reference` để xác định số lượt phương tiện.
- **Cấp nhóm phương tiện:** Một vụ tai nạn có thể liên quan đến nhiều nhóm phương tiện, nhưng chỉ được tính một lần trong mỗi nhóm.

Việc phân biệt các đơn vị phân tích giúp tránh đếm lặp số vụ tai nạn và số người thương vong sau khi ghép dữ liệu.

Khoảng 27,51% số vụ tai nạn trong giai đoạn 2005–2016 không khớp với dữ liệu phương tiện đã làm sạch. Vì vậy, kết quả phân tích chỉ đại diện cho tập dữ liệu ghép và có thể chịu ảnh hưởng của sai lệch lựa chọn mẫu.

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

#### Kiểm thử độc lập mô-đun phân tích (TV3)

File `tests/test_phan_tich.py` sử dụng dữ liệu mẫu, câu lệnh `assert` và khối `if __name__ == "__main__"`.

Sau khi các mô-đun của nhóm được tích hợp và đồng bộ, chạy lệnh:

    python -m tests.test_phan_tich

Bộ kiểm thử TV3 gồm 14 trường hợp kiểm tra thống kê, phân nhóm, kiểu dữ liệu, ngoại lệ, ngưỡng mẫu, xuất CSV và kết quả trả lời câu hỏi nghiên cứu.

Trong quá trình phát triển độc lập, cả 14 trường hợp đã vượt qua kiểm thử. Lệnh chạy thông thường cần được xác nhận lại sau khi hoàn tất tích hợp các mô-đun.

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

### Các lớp phân tích dữ liệu (TV3)

Các lớp dưới đây được triển khai trong `src/ten_goi/phan_tich.py`.

| Tên lớp | Trách nhiệm |
|---|---|
| `ThongKeCoBan` | Tính toán thống kê mô tả bằng Pandas và NumPy |
| `PhanTichTaiNan` | Phân tích tổng quan và phân phối mức độ nghiêm trọng |
| `PhanTichTheoNhomTuoi` | Chuẩn hóa và phân tích theo nhóm tuổi xe |
| `PhanTichTheoLoaiDuong` | Chuẩn hóa và phân tích theo loại đường |
| `PhanTichTheoThoiGian` | Phân tích theo khung giờ, ngày và năm |
| `PhanTichMoiTruong` | Phân tích thời tiết và tình trạng mặt đường |
| `PhanTichTheoLoaiXe` | Phân tích nhóm phương tiện và tần suất tham gia tai nạn |
| `PhanTichTyLeNghiemTrong` | So sánh tỷ lệ KSI và áp dụng ngưỡng mẫu |
| `PhanTichKetHop` | Phân tích kết hợp nhiều yếu tố |
| `BoPhanTichTaiNan` | Điều phối các lớp thành phần, tạo bảng kết quả và trả lời câu hỏi nghiên cứu |

#### Áp dụng lập trình hướng đối tượng

- **Kế thừa:** `BoPhanTichTaiNan` kế thừa lớp trừu tượng `PhanTichDuLieu`.
- **Đóng gói:** Quản lý dữ liệu và trạng thái thông qua các thuộc tính nội bộ và property.
- **Trừu tượng:** Sử dụng giao diện phân tích được định nghĩa trong lớp cơ sở.
- **Đa hình:** Cài đặt các phương thức theo giao diện lớp cơ sở.
- **Composition:** Sử dụng các đối tượng phân tích thành phần để thực hiện từng nhiệm vụ.
- **Xử lý ngoại lệ:** Sử dụng các lớp ngoại lệ nghiệp vụ chung để kiểm tra dữ liệu đầu vào.

#### Các hàm giao diện phân tích

| Hàm | Chức năng |
|---|---|
| `tong_hop(df, theo)` | Tổng hợp số liệu theo một hoặc nhiều biến phân nhóm |
| `tra_loi_cau_hoi(df)` | Trả về dictionary chứa kết quả trả lời câu hỏi nghiên cứu |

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

Các kết quả dưới đây được kiểm chứng bằng mô-đun `phan_tich.py` trên dữ liệu ghép giai đoạn 2005–2016. Kết quả sẽ được đối chiếu với `ket_qua/tom_tat.json` sau khi tích hợp toàn bộ chương trình.

### Thống kê tổng quan

| Chỉ tiêu | Kết quả |
|---|---:|
| Phạm vi dữ liệu ghép | 2005–2016 |
| Số vụ tai nạn hợp lệ | 1.389.639 |
| Số lượt phương tiện | 2.058.281 |
| Số vụ tử vong | 18.221 |
| Số vụ nghiêm trọng | 187.131 |
| Số vụ nhẹ | 1.184.287 |
| Tổng số vụ thuộc nhóm Fatal hoặc Serious | 205.352 |
| Tổng số người thương vong | 1.916.434 |
| Tỷ lệ KSI chung | 14,7774% |
| Ngưỡng mẫu tối thiểu khi xếp hạng | 30 vụ |

### 7.1. Mức độ nghiêm trọng của tai nạn và các yếu tố thời gian

| Chỉ tiêu | Kết quả |
|---|---:|
| KSI năm 2005 | 13,7252% |
| KSI năm 2016 | 17,1417% |
| Số vụ trong khung giờ đêm | 69.723 |
| Số vụ nghiêm trọng hoặc tử vong trong khung giờ đêm | 15.604 |
| KSI khung giờ đêm | 22,3800% |

**Kết luận chính:** Khung giờ đêm (00:00–05:59) ghi nhận tỷ lệ KSI cao nhất trong các khung giờ xác định, cao hơn tỷ lệ chung 7,6026 điểm phần trăm.

Tổ hợp đường đôi (`Dual carriageway`) và khung giờ đêm ghi nhận tỷ lệ KSI đạt 24,2509%, với 13.517 vụ tai nạn.

Tỷ lệ KSI biến động qua các năm, từ 13,7252% vào năm 2005 đến 17,1417% vào năm 2016. Kết quả không cho thấy tỷ lệ này tăng liên tục trong mọi năm.

### 7.2. Phân tích theo loại đường

| Loại đường | Số vụ | Số vụ KSI | Tỷ lệ KSI |
|---|---:|---:|---:|
| Single carriageway | 1.026.209 | 161.202 | 15,7085% |
| Roundabout | 96.312 | 8.862 | 9,2013% |

**Kết luận chính:** Đường một phần xe chạy, không có dải phân cách giữa hai chiều (`Single carriageway`), ghi nhận tỷ lệ KSI cao nhất trong các loại đường xác định đủ ngưỡng mẫu.

Vòng xuyến (`Roundabout`) ghi nhận tỷ lệ thấp nhất. Chênh lệch giữa hai loại đường là 6,5072 điểm phần trăm.

### 7.3. Đặc điểm phương tiện

#### Phân tích theo nhóm phương tiện

| Nhóm phương tiện | Số lượt phương tiện | Tỷ lệ KSI |
|---|---:|---:|
| Xe máy | 173.099 | 28,5685% |
| Khác/Không rõ | 19.406 | 18,8383% |
| Xe đạp | 38.876 | 18,6514% |
| Xe tải và xe van | 180.066 | 16,0142% |
| Ô tô | 1.528.539 | 13,2449% |
| Xe buýt | 74.514 | 13,0475% |
| Taxi | 43.781 | 12,9484% |

**Kết luận chính:** Xe máy ghi nhận tỷ lệ KSI cao nhất trong các nhóm phương tiện xác định, đạt 28,5685%, cao hơn tỷ lệ chung 13,7911 điểm phần trăm.

Ô tô là nhóm có số lượt phương tiện liên quan đến tai nạn lớn nhất trong dữ liệu ghép.

#### Phân tích theo nhóm tuổi xe

| Nhóm tuổi xe | Số vụ liên quan | Số vụ KSI | Tỷ lệ KSI |
|---|---:|---:|---:|
| Trên 12 năm | 211.021 | 34.114 | 16,1662% |
| 8–12 năm | 472.592 | 64.858 | 13,7239% |

Trong các nhóm tuổi xe xác định, nhóm trên 12 năm có tỷ lệ KSI cao nhất và nhóm 8–12 năm có tỷ lệ thấp nhất.

Các tỷ lệ trên được tính theo số vụ tai nạn duy nhất trong từng nhóm, không phải theo số lượt phương tiện.

### 7.4. Điều kiện môi trường

| Điều kiện thời tiết | Số vụ | Tỷ lệ KSI |
|---|---:|---:|
| Sương mù | 7.493 | 16,8557% |
| Trời tốt | 1.134.564 | 15,2301% |
| Mưa | 181.924 | 13,3056% |
| Khác | 28.685 | 11,9993% |
| Tuyết | 11.151 | 10,6089% |
| Không rõ | 25.822 | 9,5384% |

**Kết luận chính:** Sương mù ghi nhận tỷ lệ KSI cao nhất trong các nhóm thời tiết xác định, đạt 16,8557%, cao hơn tỷ lệ chung 2,0783 điểm phần trăm.

Kết quả phản ánh sự khác biệt về mức độ nghiêm trọng giữa các nhóm thời tiết trong dữ liệu quan sát, không chứng minh thời tiết là nguyên nhân trực tiếp gây ra tai nạn nghiêm trọng.

### 7.5. Phân tích kết hợp

Phân tích kết hợp sử dụng hai yếu tố là nhóm tuổi xe và loại đường để xác định các tổ hợp có tỷ lệ KSI khác nhau.

| Tổ hợp | Số vụ liên quan | Số vụ KSI | Tỷ lệ KSI |
|---|---:|---:|---:|
| Xe trên 12 năm × Single carriageway | 161.528 | 27.653 | 17,1196% |
| Xe 8–12 năm × Roundabout | 31.885 | 2.498 | 7,8344% |

**Kết luận trọng tâm:** Trong các tổ hợp xác định đủ ngưỡng mẫu, nhóm xe trên 12 năm kết hợp với loại đường `Single carriageway` ghi nhận tỷ lệ KSI cao nhất, đạt 17,1196%.

Tỷ lệ này cao hơn tỷ lệ KSI chung 2,3422 điểm phần trăm.

Kết quả cho thấy mức độ nghiêm trọng của tai nạn khác nhau giữa các tổ hợp tuổi xe và loại đường. Tuy nhiên, không thể kết luận tuổi xe hoặc loại đường là nguyên nhân trực tiếp làm tăng mức độ nghiêm trọng.

### Các bảng kết quả phân tích

Mô-đun `phan_tich.py` tạo ra 5 bảng CSV trong thư mục `ket_qua/bang/`.

| Tên file | Nội dung | Số dòng |
|---|---|---:|
| `b1_to_hop_tuoi_xe_va_loai_duong.csv` | Phân tích kết hợp tuổi xe và loại đường | 30 |
| `b2_theo_loai_duong_va_khung_gio.csv` | Phân tích loại đường và khung giờ | 35 |
| `b3_theo_nhom_phuong_tien.csv` | Phân tích nhóm phương tiện | 7 |
| `b4_theo_dieu_kien_moi_truong.csv` | Phân tích điều kiện thời tiết | 6 |
| `b5_xu_huong_theo_nam.csv` | Phân tích xu hướng theo năm | 12 |
| **Tổng cộng** | | **90** |

Cả 5 bảng CSV đã được xuất, đọc lại và đối chiếu với các bảng dữ liệu trong bộ nhớ bằng Pandas.

Hàm trả lời câu hỏi nghiên cứu trả về một dictionary gồm 15 khóa kết quả, đã được kiểm tra khả năng chuyển đổi sang JSON hợp lệ.

### Kiểm chứng kết quả phân tích

- Kiểm thử độc lập 14/14 trường hợp bằng `assert`.
- Kiểm tra dữ liệu đầu vào và kiểu dữ liệu.
- Kiểm tra tính duy nhất của khóa tai nạn và khóa phương tiện.
- Kiểm tra tính nhất quán của các chỉ số cấp vụ.
- Kiểm tra tỷ lệ KSI nằm trong khoảng từ 0% đến 100%.
- Kiểm tra ngưỡng mẫu tối thiểu khi xếp hạng.
- Kiểm tra 5 bảng CSV và khả năng chuyển đổi kết quả sang JSON.

Các kiểm thử độc lập của mô-đun phân tích đã thành công. Kiểm thử tích hợp toàn tuyến sẽ được thực hiện sau khi đồng bộ các mô-đun của nhóm.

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
