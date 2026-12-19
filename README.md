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
| Số vụ tai nạn gốc trong `Accident_Information.csv` (2005–2017) | 2.047.256 |
| Số lượt phương tiện gốc trong `Vehicle_Information.csv` (2004–2016) | 2.177.205 |
| Số lượt phương tiện không khớp (chủ yếu năm 2004, bị loại khi `inner join` và ghi log) | 118.797 |
| Số vụ tai nạn không có bản ghi phương tiện khớp (gồm năm 2017 và phần thiếu xe) | 657.532 |
| Số lượt phương tiện hợp lệ sau ghép (2005–2016) | 2.058.408 |
| Số vụ tai nạn duy nhất sau ghép (2005–2016) | 1.389.724 |
| Số bản ghi trùng khóa (`Accident_Index` / `Accident_Index + Vehicle_Reference`) | 0 |

Các số liệu trên được xác thực trực tiếp từ lệnh chạy `python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml` và ghi nhận trong `ket_qua/nhat_ky.log`.

#### Đơn vị phân tích

- **Cấp vụ tai nạn:** Sử dụng `Accident_Index` (loại bỏ bản ghi trùng theo mã vụ trước khi đếm) để xác định số vụ duy nhất, số vụ nghiêm trọng, tổng số người thương vong và tỷ lệ KSI, tránh lỗi nở dòng sau phép ghép một-nhiều.
- **Cấp phương tiện:** Sử dụng cặp khóa `Accident_Index` và `Vehicle_Reference` để xác định số lượt phương tiện.
- **Cấp nhóm phương tiện:** Một vụ tai nạn có thể liên quan đến nhiều nhóm phương tiện, nhưng chỉ được tính một lần trong mỗi nhóm.

Do `Vehicle_Information.csv` kết thúc năm 2016 và có một phần vụ tai nạn không có bản ghi phương tiện khớp, kết quả phân tích trên dữ liệu ghép đại diện cho giai đoạn **2005–2016** (`1.389.724` vụ duy nhất / `2.058.408` lượt phương tiện) và không suy diễn nhân quả.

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

Bộ kiểm thử tự động gồm 4 tệp (`tests/test_nap.py`, `tests/test_lam_sach.py`, `tests/test_phan_tich.py`, `tests/test_bieu_do.py`), chạy hoàn toàn độc lập không cần mạng và không cần tệp trong `data/` (kết quả xác thực: **52 passed, 2 skipped**, 0 cảnh báo), phủ đầy đủ 6 hàm công khai, 3 ca biên (`pytest.raises`) và ca kiểm thử bất biến tính tay.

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
│   ├── conftest.py
│   ├── du_lieu_mau/
│   ├── test_nap.py
│   ├── test_lam_sach.py
│   ├── test_phan_tich.py
│   └── test_bieu_do.py
│
├── notebooks/
│   ├── 1.0-khao-sat-ban-dau.ipynb
│   └── 2.0_lam_sach.ipynb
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
| `LoiDuAnError`, `TepKhongTonTaiError`, `LoiCauHinhError`, `DuLieuRongError`, `LoiNapDuLieuError`, `ThieuCotError`, `GiaTriThieuToanBoError`, `LoiLamSachError`, `LoiPhanTichError` | `src/ten_goi/lop_co_so.py` | Định nghĩa cây ngoại lệ nghiệp vụ chung gồm lớp gốc `LoiDuAnError(Exception)` và 8 lớp ngoại lệ con cho toàn bộ dự án |
| `BoNapDuLieu`, `BuocLamSach`, `XuLyDuLieu`, `DocDuLieu`, `LamSachDuLieu`, `PhanTichDuLieu` | `src/ten_goi/lop_co_so.py` | Định nghĩa 6 lớp cơ sở trừu tượng (`abc.ABC`, `@abstractmethod`) cho các tầng nạp, làm sạch và phân tích dữ liệu |
| `CauHinhDuAn` | `src/ten_goi/cau_hinh.py` | Đọc, kiểm tra tính hợp lệ của 5 nhóm tham số từ `cau_hinh.yaml` và tạo thư mục đầu ra |
| `BoNapTep`, `NapCSV`, `NapExcel` | `src/ten_goi/nap.py` | Triển khai chuỗi kế thừa `BoNapDuLieu → BoNapTep → NapCSV / NapExcel` để nạp dữ liệu từ tệp CSV (dự phòng nhiều bảng mã) và Excel |
| `BoLamSach` | `src/ten_goi/lam_sach.py` | Xử lý giá trị thiếu, bản ghi trùng lặp, kiểu dữ liệu sai và chuẩn hóa danh mục theo `cau_hinh.yaml` |
| `ThongKeCoBan`, `PhanTichTaiNan`, `PhanTichKetHop`, `PhanTichTheoNhomTuoi`, `PhanTichTheoLoaiDuong`, `PhanTichTyLeNghiemTrong`, `PhanTichTheoThoiGian`, `PhanTichMoiTruong`, `PhanTichTheoLoaiXe`, `BoPhanTichTaiNan` | `src/ten_goi/phan_tich.py` | Kế thừa `PhanTichDuLieu` và kết hợp (composition) 9 lớp phân tích chuyên biệt để tính KSI cấp vụ, xuất 5 bảng CSV và trả lời câu hỏi nghiên cứu |
| `BangSoLieuBieuDo`, `BoVeBieuDo` | `src/ten_goi/bieu_do.py` | Xác thực đầu vào, loại bỏ bản ghi trùng cấp vụ, dựng 5 bảng số liệu và xuất 5 biểu đồ PNG theo `dpi` trong `cau_hinh.yaml` |
| `LoiChay` | `chay.py` | Lớp ngoại lệ con của `LoiDuAnError` dùng cho tầng điều phối dòng lệnh |

### Các lớp phân tích dữ liệu 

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

Dữ liệu gốc chứa nhiều khuyết tật chất lượng (5 cột thiếu nặng `87,2%–98,1%`, nhãn danh mục thiếu ẩn dạng chuỗi, định dạng ngày/giờ dạng chuỗi và chênh lệch phạm vi năm giữa hai nguồn). Quy trình làm sạch được cấu hình tập trung trong `cau_hinh.yaml` và đo lường tự động qua `thong_ke_lam_sach()`.

| Khuyết tật gặp phải | Cách xử lý | Lý do chọn cách đó |
|---|---|---|
| Giá trị thiếu (`NaN`) — **9.978.754 ô** (`4.002.981` tai nạn + `5.975.773` phương tiện) | Xóa 5 cột thiếu nặng `87,2%–98,1%` (`Carriageway_Hazards` 98,1%, `Special_Conditions_at_Site` 97,5%, `Hit_Object_in_Carriageway` 95,9%, `Hit_Object_off_Carriageway` 91,4%, `Skidding_and_Overturning` 87,2% — tổng `9.978.717` ô `NaN`); điền `37` ô thiếu `Speed_limit` theo mode nhóm `(Road_Type, Urban_or_Rural_Area)`; giữ nguyên `NA` ở `Age_of_Vehicle` | Không xóa toàn bộ dòng thiếu để tránh mất mẫu; không tự suy đoán tuổi xe; loại bỏ cột quá thưa không đủ giá trị phân tích |
| Danh mục chưa chuẩn hóa & nhãn thiếu ẩn (`Unknown`, `Data missing or out of range`, `Unallocated`, `Not known`, `Other`, `Other/Not known (2005-10)`, `Other tow`) — **3.086.602 ô** (`861.540` tai nạn + `2.225.062` phương tiện) | Loại bỏ ký tự khoảng trắng ẩn (`\xa0`, `.str.strip()`) và chuyển toàn bộ nhãn thiếu ẩn/không nhất quán về `NA`; gom nhóm đồng bộ giữa TV3 & TV4 | Tránh coi nhãn `"Data missing or out of range"` hay `"Unknown"` là danh mục hợp lệ hoặc tách nhầm cùng một loại đường/thời tiết thành nhiều nhóm |
| Kiểu dữ liệu sai — **2 cột** (`Date`, `Time` trong `tai_nan`) | Chuyển `Date` theo định dạng `%Y-%m-%d` sang `datetime64`, chuyển `Time` theo `%H:%M` sang `datetime.time` | Đảm bảo trích xuất giờ, phân 4 khung giờ và kiểm tra năm chính xác không lỗi chuỗi |
| Bản ghi trùng khóa (`Accident_Index` / `Accident_Index + Vehicle_Reference`) — **0 dòng trùng** | Kiểm tra và loại bỏ trùng lặp bằng `drop_duplicates(..., keep="first")` ở cả bước nạp và bước làm sạch | Đảm bảo quan hệ `many_to_one` hợp lệ khi ghép bảng và chống lỗi nở dòng khi tổng hợp cấp vụ |
| Khóa không khớp giữa hai nguồn — **118.797 dòng xe năm 2004** & **657.532 vụ thiếu bản ghi xe** | Ghi rõ số dòng không khớp vào `ket_qua/nhat_ky.log` và hợp nhất bằng `inner join` theo `Accident_Index` (`validate="many_to_one"`) | Tránh đưa 118.797 dòng năm 2004 toàn `NaN` ở cột tai nạn vào bảng phân tích 2005–2016 |

### Tổng hợp số liệu `thong_ke_lam_sach` (khớp `ket_qua/tom_tat.json`)

- `gia_tri_thieu`: **9.978.754** ô (`tai_nan`: `4.002.981` = `4.002.944` ở 2 cột bị xóa + `37` ô `Speed_limit` điền mode; `phuong_tien`: `5.975.773` ở 3 cột bị xóa)
- `danh_muc_chuan_hoa`: **3.086.602** ô (`tai_nan`: `861.540`, `phuong_tien`: `2.225.062` nhãn thiếu ẩn/không nhất quán chuyển chuẩn sang `NA`)
- `kieu_sai`: **2** cột (`Date` → `datetime64`, `Time` → `datetime.time` trong `tai_nan`)
- `ban_ghi_trung`: **0** dòng trùng trên khóa chính (bộ dữ liệu gốc không có khóa trùng; đã kiểm tra chủ động bằng `drop_duplicates`)
- Tệp thô trong `data/raw/` được giữ nguyên vẹn từng byte sau khi chạy.

---

## Ket qua chinh

Các con số dưới đây được trích xuất trực tiếp từ `ket_qua/tom_tat.json` sau khi chạy `python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml` trên dữ liệu ghép giai đoạn **2005–2016** (ngưỡng mẫu tối thiểu `30` vụ; tỷ lệ KSI tính ở cấp vụ tai nạn duy nhất, không suy diễn nhân quả):

| Chỉ tiêu phân tích | Kết quả (`ket_qua/tom_tat.json`) | Quy mô mẫu (`so_vu`) |
|---|---|---:|
| Tổng số vụ tai nạn hợp lệ (2005–2016) | **1.389.724 vụ** (`2.058.408` lượt xe) | 1.389.724 |
| Số vụ nghiêm trọng (`Fatal` + `Serious`) & tỷ lệ KSI chung | **205.367 vụ** (**14,7775%**) | 1.389.724 |
| Tổng số người thương vong cấp vụ | **1.916.544 người** | 1.389.724 |
| Nhóm tuổi xe có KSI cao nhất / thấp nhất | **Trên 15 năm: 19,3836%** / **8–11 năm: 13,6188%** | 70.766 / 404.567 |
| Loại đường có KSI cao nhất / thấp nhất | **Đường 1 làn/chiều: 15,7088%** / **Vòng xuyến: 9,2009%** | 1.026.273 / 96.317 |
| **Tổ hợp tuổi xe × loại đường cao nhất (trả lời câu hỏi chính)** | **Trên 15 năm × Đường 1 làn/chiều: 20,3443%** | **54.959** |
| Khung giờ có KSI cao nhất | **Đêm (00–05h): 22,3797%** | 69.724 |
| Điều kiện thời tiết có KSI cao nhất | **Sương mù: 16,8535%** | 7.494 |
| Nhóm phương tiện có KSI cao nhất | **Xe máy: 28,5632%** | 170.835 |

### Các bảng CSV (`ket_qua/bang/`) và biểu đồ PNG 300 dpi (`ket_qua/hinh/`)

- `b1_to_hop_tuoi_xe_va_loai_duong.csv` (`25` dòng) ↔ `h1_to_hop_tuoi_xe_va_loai_duong.png`
- `b2_theo_loai_duong_va_khung_gio.csv` (`20` dòng) ↔ `h2_loai_duong_va_khung_gio.png`
- `b3_theo_nhom_phuong_tien.csv` (`7` dòng) ↔ `h3_nhom_phuong_tien.png`
- `b4_theo_dieu_kien_moi_truong.csv` (`4` dòng) ↔ `h4_dieu_kien_moi_truong.png`
- `b5_xu_huong_theo_nam.csv` (`12` dòng) ↔ `h5_xu_huong_theo_nam.png`

---

## Moi truong

| Thành phần | Phiên bản |
|---|---|
| Python | Python 3.15.0 (tương thích 3.12+) |
| Hệ điều hành | Windows 11 |
| Thư viện lõi | `pandas==3.1.2`, `numpy==2.5.5`, `matplotlib==3.11.2`, `PyYAML==6.0.5`, `pytest==9.2.0` |
| Thời gian chạy toàn bộ (`tat-ca`, 1,35 GB) | ~105 giây (< 5 phút), seed cố định `20262` |

Các thư viện phụ thuộc đầy đủ được ghim phiên bản bằng `==` trong tệp `requirements.txt`.
