
# Từ điển dữ liệu – UK Road Safety: Traffic Accident Analysis (2005–2017)

> **Mục đích:** mô tả ý nghĩa, đơn vị, kiểu dữ liệu và miền giá trị của các trường trong hai tệp `Accident_Information.csv` và `Vehicle_Information.csv`.
>
> **Phạm vi:** bộ dữ liệu UK Road Safety: Traffic Accidents and Vehicles, khu vực Great Britain. Tệp tai nạn bao phủ giai đoạn 2005–2017; tệp phương tiện trong bản Kaggle được mô tả là 2004–2016. Vì vậy, không mặc định rằng mọi bản ghi phương tiện đều nằm trong cùng khoảng năm với tệp tai nạn.
>

## 1. Tổng quan hai nguồn dữ liệu

| Tệp | Cấp độ bản ghi | Khóa nhận diện | Nội dung chính |
|---|---|---|---|
| `Accident_Information.csv` | Một dòng tương ứng một vụ tai nạn | `Accident_Index` | Thời gian, địa điểm, mức độ nghiêm trọng, loại đường, điều kiện môi trường và số phương tiện/số người bị thương |
| `Vehicle_Information.csv` | Một dòng tương ứng một phương tiện tham gia một vụ tai nạn | `Accident_Index` kết hợp `Vehicle_Reference` | Loại phương tiện, tuổi xe, đặc điểm người lái và tình huống phương tiện |

Hai tệp được liên kết bằng `Accident_Index`. Một vụ tai nạn có thể có nhiều phương tiện, do đó sau khi ghép dữ liệu, một vụ tai nạn có thể xuất hiện trên nhiều dòng. Khi tính số vụ tai nạn hoặc tỷ lệ theo mức độ nghiêm trọng, cần tránh đếm lặp vụ tai nạn do phép ghép một-nhiều.



## 2. Tệp `Accident_Information.csv`

Tệp này chứa thông tin về vụ tai nạn, thời gian, địa điểm, điều kiện đường sá, thời tiết và mức độ nghiêm trọng.

| STT | Tên cột | Ý nghĩa | Kiểu dữ liệu đề xuất | Đơn vị | Miền giá trị / ghi chú |
|---:|---|---|---|---|---|
| 1 | `Accident_Index` | Mã định danh của vụ tai nạn | Chuỗi | — | Mã định danh; không dùng để tính toán số học. Dùng để liên kết với bảng phương tiện. |
| 2 | `1st_Road_Class` | Phân loại của tuyến đường thứ nhất tại vị trí tai nạn | Danh mục | — | Các nhóm phân loại đường theo STATS19, chẳng hạn `Motorway`, `A`, `B`, `C`, `Unclassified`; cần kiểm tra nhãn thực tế. |
| 3 | `1st_Road_Number` | Số hiệu tuyến đường thứ nhất | Chuỗi hoặc số nguyên | — | Số hiệu tuyến đường; có thể có giá trị 0 hoặc giá trị biểu thị không xác định. Nên giữ dạng chuỗi nếu cần bảo toàn định dạng mã. |
| 4 | `2nd_Road_Class` | Phân loại của tuyến đường thứ hai tại nút giao | Danh mục | — | Cùng hệ phân loại với `1st_Road_Class`; có thể không áp dụng nếu không có tuyến đường thứ hai. |
| 5 | `2nd_Road_Number` | Số hiệu tuyến đường thứ hai | Chuỗi hoặc số nguyên | — | Số hiệu tuyến đường thứ hai; có thể không áp dụng hoặc không xác định. |
| 6 | `Accident_Severity` | Mức độ nghiêm trọng của vụ tai nạn | Danh mục | — | Thường gồm `Fatal`, `Serious`, `Slight`. |
| 7 | `Carriageway_Hazards` | Nguy cơ hoặc chướng ngại vật trên phần đường xe chạy | Danh mục | — | Có thể gồm vật thể trên đường, xe chở hàng bị rơi, động vật, người đi bộ hoặc không có nguy cơ được ghi nhận; cần kiểm tra nhãn thực tế. |
| 8 | `Date` | Ngày xảy ra tai nạn | Ngày | ngày | Ngày hợp lệ theo định dạng trong CSV; phạm vi nghiên cứu của dự án là 2005–2017. |
| 9 | `Day_of_Week` | Thứ trong tuần xảy ra tai nạn | Số nguyên hoặc danh mục | — | Mã hoặc nhãn thứ trong tuần; cần đối chiếu quy ước mã của phiên bản dữ liệu trước khi diễn giải. |
| 10 | `Did_Police_Officer_Attend_Scene_of_Accident` | Cho biết cảnh sát có đến hiện trường tai nạn hay không | Danh mục/nhị phân | — | Thường biểu diễn có/không hoặc mã tương ứng; cần kiểm tra các nhãn thực tế. |
| 11 | `Junction_Control` | Hình thức điều khiển tại nút giao | Danh mục | — | Có thể gồm đèn tín hiệu, biển dừng, nhường đường, người điều khiển hoặc không có nút giao; có thể có giá trị không xác định. |
| 12 | `Junction_Detail` | Dạng nút giao tại vị trí tai nạn | Danh mục | — | Có thể gồm vòng xuyến, ngã ba, ngã tư, đường nhánh hoặc không xảy ra tại nút giao; cần kiểm tra nhãn thực tế. |
| 13 | `Latitude` | Vĩ độ vị trí xảy ra tai nạn | Số thực | độ | Thường trong khoảng -90 đến 90; với dữ liệu tại Vương quốc Anh thường là số dương. Có thể thiếu hoặc không hợp lệ. |
| 14 | `Light_Conditions` | Điều kiện ánh sáng tại thời điểm tai nạn | Danh mục | — | Có thể gồm ban ngày, trời tối có đèn đường, trời tối không có đèn đường hoặc tình trạng chiếu sáng không xác định. |
| 15 | `Local_Authority_(District)` | Mã khu vực chính quyền địa phương cấp quận/huyện ghi nhận tai nạn | Chuỗi hoặc số nguyên | — | Mã hành chính; không phải đại lượng đo. Có thể thay đổi theo thời gian hoặc có giá trị không xác định. |
| 16 | `Local_Authority_(Highway)` | Tên hoặc mã cơ quan quản lý đường bộ tại khu vực tai nạn | Chuỗi | — | Tên/mã cơ quan quản lý đường; miền giá trị phụ thuộc khu vực. |
| 17 | `Location_Easting_OSGR` | Tọa độ Easting theo hệ lưới bản đồ Ordnance Survey National Grid | Số | mét | Tọa độ phẳng theo hệ OSGR; có thể thiếu hoặc không hợp lệ. |
| 18 | `Location_Northing_OSGR` | Tọa độ Northing theo hệ lưới bản đồ Ordnance Survey National Grid | Số | mét | Tọa độ phẳng theo hệ OSGR; có thể thiếu hoặc không hợp lệ. |
| 19 | `Longitude` | Kinh độ vị trí xảy ra tai nạn | Số thực | độ | Thường trong khoảng -180 đến 180; với dữ liệu tại Vương quốc Anh thường là số âm. Có thể thiếu hoặc không hợp lệ. |
| 20 | `LSOA_of_Accident_Location` | Mã khu vực thống kê nhỏ LSOA tại vị trí tai nạn | Chuỗi | — | Mã Lower Layer Super Output Area; có thể thiếu hoặc không được gán cho một số vị trí. |
| 21 | `Number_of_Casualties` | Tổng số người thương vong trong vụ tai nạn | Số nguyên | người | Thông thường là số nguyên dương trong tập dữ liệu tai nạn có thương vong; cần kiểm tra giá trị 0 hoặc bất thường. |
| 22 | `Number_of_Vehicles` | Tổng số phương tiện liên quan đến vụ tai nạn | Số nguyên | phương tiện | Thông thường là số nguyên dương; cần kiểm tra giá trị 0 hoặc bất thường. |
| 23 | `Pedestrian_Crossing-Human_Control` | Hình thức điều khiển của con người tại điểm sang đường dành cho người đi bộ | Danh mục | — | Có thể gồm nhân viên tuần tra qua đường học sinh, người được ủy quyền hoặc không có hình thức điều khiển; cần kiểm tra nhãn thực tế. |
| 24 | `Pedestrian_Crossing-Physical_Facilities` | Cơ sở vật chất tại điểm sang đường dành cho người đi bộ | Danh mục | — | Có thể gồm vạch sang đường, đèn tín hiệu dành cho người đi bộ, dải phân cách hoặc không có cơ sở vật chất được ghi nhận. |
| 25 | `Police_Force` | Mã lực lượng cảnh sát ghi nhận vụ tai nạn | Chuỗi hoặc số nguyên | — | Mã phân loại; không phải đại lượng đo. |
| 26 | `Road_Surface_Conditions` | Tình trạng mặt đường tại thời điểm tai nạn | Danh mục | — | Có thể gồm khô, ướt/ẩm, tuyết, băng giá hoặc ngập nước; có thể có giá trị không xác định. |
| 27 | `Road_Type` | Loại hình tuyến đường tại vị trí tai nạn | Danh mục | — | Có thể gồm `Roundabout`, `One way street`, `Dual carriageway`, `Single carriageway`, `Slip road` và `Unknown`. |
| 28 | `Special_Conditions_at_Site` | Điều kiện đặc biệt tại khu vực xảy ra tai nạn | Danh mục | — | Có thể gồm công trình đường bộ, mặt đường hư hỏng, biển báo/vạch kẻ đường bị che khuất hoặc không có điều kiện đặc biệt. |
| 29 | `Speed_limit` | Giới hạn tốc độ áp dụng trên tuyến đường | Số nguyên | dặm/giờ (mph) | Các mức giới hạn tốc độ được ghi nhận trong dữ liệu; thường gặp 20, 30, 40, 50, 60, 70 mph. Cần kiểm tra giá trị ngoài miền. |
| 30 | `Time` | Thời điểm xảy ra tai nạn | Giờ | giờ:phút | Thường có định dạng `HH:MM`; kiểm tra giá trị thiếu hoặc sai định dạng. |
| 31 | `Urban_or_Rural_Area` | Phân loại khu vực xảy ra tai nạn | Danh mục | — | Thường gồm khu vực đô thị (`Urban`), nông thôn (`Rural`) và chưa phân loại (`Unallocated`) hoặc mã tương ứng. |
| 32 | `Weather_Conditions` | Điều kiện thời tiết tại thời điểm tai nạn | Danh mục | — | Có thể gồm thời tiết tốt, mưa, tuyết, gió mạnh, sương mù, điều kiện khác hoặc không xác định. |
| 33 | `Year` | Năm xảy ra tai nạn | Số nguyên | năm | Năm lịch; phạm vi nghiên cứu dự án là 2005–2017. Có thể được trích xuất từ `Date` hoặc cung cấp sẵn trong dữ liệu. |
| 34 | `InScotland` | Cho biết vụ tai nạn có xảy ra tại Scotland hay không | Danh mục/nhị phân | — | Biến chỉ báo khu vực; cần kiểm tra cách mã hóa thực tế (ví dụ 0/1 hoặc nhãn có/không). |

---

## 3. Tệp `Vehicle_Information.csv`

Tệp này chứa thông tin về từng phương tiện tham gia tai nạn, bao gồm đặc điểm phương tiện, người lái và tình huống va chạm.

| STT | Tên cột | Ý nghĩa | Kiểu dữ liệu đề xuất | Đơn vị | Miền giá trị / ghi chú |
|---:|---|---|---|---|---|
| 1 | `Accident_Index` | Mã vụ tai nạn mà phương tiện tham gia | Chuỗi | — | Phải khớp với `Accident_Index` trong `Accident_Information.csv`; dùng để liên kết hai bảng. |
| 2 | `Age_Band_of_Driver` | Nhóm tuổi của người lái | Danh mục | — | Các nhóm tuổi theo quy ước STATS19; cần kiểm tra nhãn/mã cụ thể trong dữ liệu. |
| 3 | `Age_of_Vehicle` | Tuổi của phương tiện tại thời điểm tai nạn | Số nguyên | năm | Số năm sử dụng của phương tiện; giá trị âm hoặc mã đặc biệt như `-1` cần được kiểm tra, không xem là tuổi xe thực. |
| 4 | `Driver_Home_Area_Type` | Loại khu vực nơi cư trú của người lái | Danh mục | — | Phân loại khu vực theo hệ thống thống kê; miền giá trị cụ thể phụ thuộc phiên bản dữ liệu. |
| 5 | `Driver_IMD_Decile` | Nhóm phân vị chỉ số thiếu hụt đa chiều gắn với khu vực cư trú của người lái | Số nguyên hoặc danh mục | nhóm phân vị | Thường từ 1 đến 10 nếu sử dụng thang IMD decile; cần kiểm tra mã không xác định và cách diễn giải của phiên bản dữ liệu. |
| 6 | `Engine_Capacity_.CC.` | Dung tích động cơ của phương tiện | Số nguyên | cc (cm³) | Có thể không áp dụng cho một số phương tiện; cần kiểm tra giá trị 0, âm, mã thiếu hoặc giá trị bất thường. |
| 7 | `Hit_Object_in_Carriageway` | Vật thể trên phần đường xe chạy mà phương tiện va chạm | Danh mục | — | Có thể gồm không va chạm hoặc các loại vật thể/đối tượng trên phần đường; cần kiểm tra nhãn thực tế. |
| 8 | `Hit_Object_off_Carriageway` | Vật thể ngoài phần đường xe chạy mà phương tiện va chạm | Danh mục | — | Có thể gồm cây, cột, biển báo, hàng rào, mương/rãnh hoặc vật thể khác; cần kiểm tra nhãn thực tế. |
| 9 | `Journey_Purpose_of_Driver` | Mục đích chuyến đi của người lái | Danh mục | — | Có thể gồm đi làm, phục vụ công việc, đưa/đón học sinh, đi học, mục đích khác hoặc không xác định. |
| 10 | `Junction_Location` | Vị trí phương tiện so với nút giao tại thời điểm tai nạn | Danh mục | — | Có thể mô tả phương tiện ở xa nút giao, đang tiếp cận, tại nút giao hoặc vừa qua nút giao; cần kiểm tra nhãn thực tế. |
| 11 | `make` | Hãng sản xuất phương tiện | Chuỗi | — | Tên hãng sản xuất; có thể thiếu, không thống nhất cách viết hoặc có giá trị không xác định. |
| 12 | `model` | Mẫu/dòng phương tiện | Chuỗi | — | Tên mẫu xe; có thể thiếu hoặc có nhiều cách viết cho cùng một mẫu. |
| 13 | `Propulsion_Code` | Mã loại nhiên liệu hoặc hệ thống động lực của phương tiện | Danh mục hoặc số nguyên | — | Mã/nhãn loại động lực; cần đối chiếu bảng mã của phiên bản dữ liệu trước khi gán tên nhiên liệu. |
| 14 | `Sex_of_Driver` | Giới tính người lái được ghi nhận | Danh mục | — | Có thể gồm `Male`, `Female`, `Not known` hoặc mã tương ứng. |
| 15 | `Skidding_and_Overturning` | Tình trạng trượt bánh hoặc lật xe | Danh mục | — | Có thể gồm không trượt/lật, trượt, lật hoặc tình trạng kết hợp; cần kiểm tra nhãn thực tế. |
| 16 | `Towing_and_Articulation` | Tình trạng kéo moóc hoặc cấu hình khớp nối của phương tiện | Danh mục | — | Mô tả phương tiện có kéo moóc/rơ-moóc hoặc thuộc cấu hình xe khớp nối; miền giá trị theo STATS19. |
| 17 | `Vehicle_Leaving_Carriageway` | Tình huống phương tiện rời khỏi phần đường xe chạy | Danh mục | — | Có thể gồm không rời đường, rời đường sang trái/phải hoặc tình huống khác; cần kiểm tra nhãn thực tế. |
| 18 | `Vehicle_Location.Restricted_Lane` | Vị trí phương tiện trong làn đường hạn chế hoặc khu vực đường đặc biệt | Danh mục | — | Mã/nhãn vị trí liên quan đến làn đường hạn chế; cần kiểm tra các giá trị thực tế và bảng mã tương ứng. |
| 19 | `Vehicle_Manoeuvre` | Thao tác của phương tiện ngay trước hoặc tại thời điểm tai nạn | Danh mục | — | Có thể gồm đi thẳng, rẽ trái/phải, quay đầu, vượt, chuyển làn, lùi hoặc dừng/đỗ. |
| 20 | `Vehicle_Reference` | Số thứ tự nhận diện phương tiện trong một vụ tai nạn | Số nguyên | — | Số thứ tự trong phạm vi một `Accident_Index`; cần kết hợp hai cột để nhận diện một bản ghi phương tiện. |
| 21 | `Vehicle_Type` | Loại phương tiện tham gia tai nạn | Danh mục | — | Có thể gồm ô tô, mô tô, xe buýt/xe khách, xe chở hàng, taxi, xe đạp và phương tiện khác; nhãn cụ thể theo phiên bản dữ liệu. |
| 22 | `Was_Vehicle_Left_Hand_Drive` | Cho biết phương tiện có tay lái bên trái hay không | Danh mục/nhị phân | — | Giá trị có/không hoặc mã tương ứng; cần kiểm tra giá trị không xác định. |
| 23 | `X1st_Point_of_Impact` | Vị trí đầu tiên trên phương tiện chịu va chạm | Danh mục | — | Có thể mô tả phần trước, sau, bên trái, bên phải hoặc không có va chạm được ghi nhận; cần kiểm tra nhãn thực tế. |
| 24 | `Year` | Năm gắn với bản ghi phương tiện | Số nguyên | năm | Năm lịch; cần kiểm tra phạm vi và cách đồng bộ với `Year` trong `Accident_Information.csv` trước khi ghép hoặc lọc dữ liệu. |
---

## 4. Các cột quan trọng đối với câu hỏi phân tích

Câu hỏi nghiên cứu của dự án xem xét sự thay đổi mức độ nghiêm trọng của tai nạn theo thời gian, loại đường, đặc điểm phương tiện và điều kiện môi trường.

| Câu hỏi phân tích | Cột sử dụng | Tệp |
|---|---|---|
| Mức độ nghiêm trọng có khác nhau theo ngày trong tuần không? | `Accident_Severity`, `Day_of_Week` | Accident |
| Tỷ lệ tai nạn Fatal/Serious thay đổi thế nào từ 2005–2017? | `Accident_Severity`, `Date` | Accident |
| Khung giờ nào thường ghi nhận tai nạn Fatal/Serious? | `Accident_Severity`, `Time` | Accident |
| Loại đường nào có tỷ lệ tai nạn nghiêm trọng cao? | `Accident_Severity`, `Road_Type` | Accident |
| Mức độ nghiêm trọng khác nhau giữa khu vực đô thị và nông thôn không? | `Accident_Severity`, `Urban_or_Rural_Area` | Accident |
| Điều kiện thời tiết/mặt đường liên quan thế nào đến mức độ nghiêm trọng? | `Accident_Severity`, `Weather_Conditions`, `Road_Surface_Conditions` | Accident |
| Mức độ nghiêm trọng khác nhau theo loại phương tiện không? | `Accident_Index`, `Accident_Severity`, `Vehicle_Type` | Cả hai |
| Tuổi phương tiện có liên hệ thế nào với mức độ nghiêm trọng? | `Accident_Index`, `Accident_Severity`, `Age_of_Vehicle` | Cả hai |
| Mối liên hệ giữa tuổi xe và mức độ nghiêm trọng có khác theo loại đường không? | `Accident_Index`, `Accident_Severity`, `Age_of_Vehicle`, `Road_Type` | Cả hai |


## 5. Nguồn tham khảo và giới hạn

- Kaggle – **UK Road Safety: Traffic Accidents and Vehicles**: https://www.kaggle.com/datasets/tsiaras/uk-road-safety-accidents-and-vehicles  
- UK Department for Transport – **Road safety open data**: https://www.gov.uk/government/statistical-data-sets/road-safety-open-data  
  Nguồn dữ liệu STATS19 chính thức và tài liệu hướng dẫn giải mã biến.
- UK Department for Transport – **STATS19 forms and guidance**: https://www.gov.uk/government/publications/stats19-forms-and-guidance  
  Tài liệu mô tả các trường được thu thập trong báo cáo tai nạn.
- Transport Scotland – **Statistics / Road accident Stats 19 form**: https://www.transport.gov.scot/our-approach/statistics/  
  Tài liệu tham chiếu các biến và mã giá trị lịch sử từ năm 2005.

**Giới hạn tài liệu:** miền giá trị của các trường phân loại được ghi theo mô tả STATS19 và các nhãn phổ biến của bộ dữ liệu Kaggle.


