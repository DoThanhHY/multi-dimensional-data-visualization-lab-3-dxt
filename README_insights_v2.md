# 📊 README Insights — Multi-dimensional Climate & Hydrology Visualization

> Tài liệu này mô tả chi tiết **quy trình tiền xử lý dữ liệu** và **nhận xét khoa học**
> được rút ra từ từng biểu đồ trong assignment CMP_SC-8630.

---

## 1. 🌡️ Heatmap — Nhiệt độ trung bình hàng tháng theo thành phố

### 1.1 Tiền xử lý dữ liệu (`weather_data.csv`)

| Bước | Thao tác | Lý do |
|------|----------|-------|
| **Đọc dữ liệu** | `pd.read_csv()` | File có header chuẩn, không cần skiprows |
| **Kiểm tra null** | `.isnull().sum()` | Phát hiện `low_wind` thiếu 1 326 giá trị (36%), `events` thiếu 2 217 giá trị (61%) |
| **Chọn cột** | Chỉ dùng `city`, `month`, `avg_temp` | Hai cột null trên không ảnh hưởng heatmap này |
| **Tổng hợp** | `groupby(['city','month'])['avg_temp'].mean()` | Từ 3 655 dòng hàng ngày → 60 ô (5 thành phố × 12 tháng) |
| **Pivot** | `.pivot(index='city', columns='month', values='avg_temp')` | Chuyển sang dạng ma trận 2D để vẽ heatmap |
| **Sắp xếp cột** | `.sort_index(axis=1)` | Đảm bảo tháng 1→12 theo đúng thứ tự lịch |

**Kết quả sau tiền xử lý:** Ma trận 5 × 12, không có giá trị thiếu.

### 1.2 Nhận xét khoa học

> **Hiệu ứng lục địa (Continentality) khuếch đại biên độ nhiệt theo mùa.**

Heatmap cho thấy Beijing (84 °F) và Chicago (83 °F) có **biên độ nhiệt năm lớn gấp ~2.7 lần**
so với Auckland (31 °F) và San Diego (34 °F). Điều này phù hợp với lý thuyết khí hậu học:
nhiệt dung riêng của đất liền (~800 J/kg·K) thấp hơn nhiều so với nước biển (~4 200 J/kg·K),
khiến các thành phố nội địa hấp thụ và tỏa nhiệt nhanh hơn — dẫn đến mùa hè nóng hơn
và mùa đông lạnh hơn đáng kể. Ngược lại, Auckland nằm trên đảo giữa Thái Bình Dương
được đại dương điều hòa nhiệt quanh năm, tạo ra dải nhiệt độ hẹp (43–74 °F).

Đặc biệt, Auckland là thành phố **duy nhất ở Nam bán cầu** trong dataset:
đỉnh nhiệt vào tháng 1–2 (mùa hè Nam bán cầu) và đáy nhiệt vào tháng 6–7
(mùa đông Nam bán cầu) — **đảo ngược hoàn toàn** so với 4 thành phố còn lại,
thể hiện rõ qua gradient màu ngược chiều trên heatmap.

---

## 2. 💧 Scatter Plot — Nhiệt độ vs Độ ẩm × Lượng mưa

### 2.1 Tiền xử lý dữ liệu (`weather_data.csv`)

| Bước | Thao tác | Lý do |
|------|----------|-------|
| **Phát hiện kiểu dữ liệu** | `df['precip'].dtype` → `object` (string) | Cột lượng mưa bị lưu dạng chuỗi ký tự, không phải số |
| **Xử lý giá trị `T`** | `pd.to_numeric(..., errors='coerce')` | `T` = trace precipitation (mưa vết < 0.005 inch), không thể chuyển thành số → thành `NaN` |
| **Điền giá trị thiếu** | `.fillna(0.0)` | 183 giá trị `T` + NaN khác được gán = 0 để tính toán định lượng |
| **Giữ nguyên outlier** | Không loại bỏ | Mumbai 12.68 inch/ngày là sự kiện thực tế (mưa gió mùa), không phải lỗi đo |
| **Mã hóa đa chiều** | `hue='city'`, `size='precip'`, `sizes=(20,300)` | Biểu diễn 4 biến (humidity, temp, precip, city) trong 1 không gian 2D |
| **Tách legend** | Vẽ thủ công 2 legend riêng | Tránh legend mặc định của seaborn bị chồng lên nhau khi có cả `hue` và `size` |

**Lưu ý quan trọng:** 183 quan trắc có giá trị `T` (chiếm ~5% tổng số ngày),
tập trung chủ yếu ở Auckland và San Diego — hai thành phố có mùa khô rõ rệt.

### 2.2 Nhận xét khoa học

> **Mối tương quan humidity–temperature đảo chiều theo chế độ khí hậu.**

Phân tích tương quan Pearson theo từng thành phố cho thấy kết quả trái chiều nhau:

| Thành phố | r (humidity vs temp) | Chế độ khí hậu |
|-----------|---------------------|----------------|
| Beijing   | **+0.372**          | Lục địa: hè nóng ẩm, đông lạnh khô |
| Mumbai    | **+0.263**          | Nhiệt đới gió mùa: mùa mưa = nóng + ẩm |
| Auckland  | **−0.171**          | Hải dương: ấm = ít mây = ít ẩm |
| Chicago   | **−0.109**          | Lục địa ven hồ: đông lạnh nhưng hơi ẩm từ Great Lakes |
| San Diego | **+0.024**          | Địa Trung Hải: hầu như không có tương quan |

Tương quan dương ở Beijing và Mumbai phản ánh **chu trình gió mùa**:
không khí ấm bốc lên kéo theo hơi ẩm từ đại dương, gây mưa lớn đúng vào
mùa nóng nhất. Tương quan âm ở Auckland phản ánh **hiệu ứng föhn**:
những ngày nắng ấm thường đi kèm với gió khô từ lục địa, giảm độ ẩm.
Đây là bằng chứng cho thấy cùng một cặp biến (nhiệt độ, độ ẩm) có thể
có mối quan hệ ngược chiều tùy thuộc vào cơ chế khí hậu địa phương.

---

## 3. 🔥 Heatmap — Dị thường nhiệt độ toàn cầu NASA GISTEMP

### 3.1 Tiền xử lý dữ liệu (`global_temp.csv`)

| Bước | Thao tác | Lý do |
|------|----------|-------|
| **Bỏ dòng mô tả** | `pd.read_csv(..., skiprows=1)` | Dòng đầu tiên là tiêu đề mô tả "Land-Ocean: Global Means", không phải header cột |
| **Thay `***`** | `.replace('***', pd.NA)` | NASA dùng `***` để đánh dấu dữ liệu chưa đủ để tính (thường ở cuối năm hiện tại). Tổng cộng **9 ô** bị thiếu |
| **Ép kiểu số** | `pd.to_numeric(..., errors='coerce')` | Sau bước trên, các cột vẫn là `object` — cần chuyển sang `float64` |
| **Lọc cột tháng** | Chỉ giữ `Jan`–`Dec`, bỏ `J-D`, `D-N`, `DJF`, `MAM`, `JJA`, `SON` | Các cột tổng hợp theo mùa/năm sẽ gây trùng thông tin trên heatmap |
| **Melt wide→long** | `pd.melt(id_vars='Year', value_vars=months)` | Chuyển từ 146 × 12 sang dạng dài để pivot lại theo đúng thứ tự |
| **Map tháng→số** | `{'Jan':1, 'Feb':2, ...}` | Đảm bảo sắp xếp tháng theo thứ tự lịch khi pivot |
| **Sort index** | `.sort_index()` | Sắp xếp năm tăng dần (1880 → 2025) từ trên xuống |

**Kết quả sau tiền xử lý:** Ma trận 146 × 12, còn 9 ô `NaN` hiển thị trắng trên heatmap.

### 3.2 Nhận xét khoa học

> **Tốc độ ấm lên toàn cầu tăng phi tuyến tính, với mùa đông ấm lên nhanh hơn mùa hè.**

Phân tích theo thập kỷ cho thấy tốc độ ấm lên **tăng tốc rõ rệt** từ sau 1980:

| Thập kỷ | Dị thường TB (°C) |
|---------|-------------------|
| 1880–1889 | ~ −0.30 |
| 1940–1949 | +0.04 |
| 1980–1989 | +0.25 |
| 2000–2009 | +0.59 |
| 2010–2019 | +0.81 |
| 2020–2025 | **+1.06** |

Quan trọng hơn, phân tích theo tháng cho thấy **mùa đông ấm lên nhanh hơn mùa hè**:

| Tháng | Mức tăng (post-1980 so với pre-1950) |
|-------|--------------------------------------|
| Jan–Mar (đông–xuân) | **+0.83–0.87 °C** |
| Jul–Sep (hè–thu) | +0.74–0.76 °C |

Chênh lệch ~0.1 °C này nhất quán với hiện tượng **Arctic Amplification**:
băng biển Bắc Cực thu hẹp làm giảm albedo (phản xạ nhiệt) vào mùa đông,
khiến Bắc Cực và các vùng vĩ độ cao hấp thụ thêm nhiệt lượng —
tác động mạnh nhất vào các tháng có bức xạ mặt trời yếu nhất (mùa đông).
Đây là cơ chế được ghi nhận trong báo cáo IPCC AR6 (2021) và có thể
quan sát trực tiếp trên heatmap qua màu đỏ đậm hơn ở các cột tháng 1–3
so với tháng 7–9 trong những năm gần đây.

---

## 4. 🌧️ Line Chart — Lượng mưa hàng tháng Minnesota (1927–1936)

### 4.1 Tiền xử lý dữ liệu (`minnesota_weather.csv`)

| Bước | Thao tác | Lý do |
|------|----------|-------|
| **Kiểm tra null** | `.isnull().sum()` | Không có giá trị null — nhưng có **1 hàng bị thiếu** (719 thay vì 720 dự kiến) |
| **Xác định hàng thiếu** | Đếm theo site: Duluth = 119, các site còn lại = 120 | Duluth thiếu 1 quan trắc (tháng 12/1931) |
| **Tạo cột datetime** | `pd.to_datetime(year + '-' + mo + '-01')` | Kết hợp `year` và `mo` thành ngày đầu tháng để vẽ trục thời gian liên tục |
| **Không interpolate** | Giữ nguyên giá trị thiếu | Đường Duluth sẽ có khoảng ngắt tự nhiên — phản ánh thực tế dữ liệu lịch sử |
| **Vẽ theo `hue='site'`** | `sns.lineplot(hue='site')` | seaborn tự động nhóm và tô màu theo địa điểm |
| **Legend ngoài vùng vẽ** | `bbox_to_anchor=(1.05, 1)` | Tránh che khuất các đường dữ liệu |

**Lưu ý:** Cột `mo` là số nguyên 1–12, không phải tên tháng
→ cần tạo `date` trước khi vẽ để trục x hiển thị theo thời gian thực, không theo số.

### 4.2 Nhận xét khoa học

> **Lượng mưa mùa hè gấp 4 lần mùa đông, và gradient Bắc–Nam phản ánh ảnh hưởng của hơi ẩm Vịnh Mexico.**

Tính toán từ dữ liệu cho thấy:
- **Mùa hè (tháng 6–8):** trung bình **3.01 inch/tháng**
- **Mùa đông (tháng 12–2):** trung bình **0.75 inch/tháng**
- **Tỷ lệ:** mùa hè mưa nhiều **gấp 4.0 lần** mùa đông

Đây là đặc trưng của **khí hậu lục địa ẩm phía đông (Dfa/Dfb)** vùng Trung Tây Hoa Kỳ:
vào mùa hè, hệ thống áp thấp kéo hơi ẩm từ Vịnh Mexico lên phía Bắc theo hướng Nam–Bắc,
gây mưa giông đối lưu mạnh. Vào mùa đông, khối không khí lạnh Canada (Canadian High)
thống trị, đẩy độ ẩm ra khỏi khu vực.

Gradient **Bắc–Nam** được thể hiện rõ qua lượng mưa trung bình:
Crookston (phía Bắc, giáp Canada, 1.37 inch/tháng) thấp hơn 40% so với
Duluth và Waseca (phía Nam và Đông, ~2.2 inch/tháng). Điều này nhất quán với
mô hình khí hậu: dòng ẩm từ Vịnh Mexico suy yếu dần khi di chuyển lên vĩ độ cao,
khiến các địa điểm phía Bắc nhận được ít mưa hơn đáng kể trong mùa sinh trưởng —
yếu tố quan trọng ảnh hưởng đến năng suất lúa mạch trong thử nghiệm nông nghiệp này.

Ngoài ra, tương quan Pearson giữa lượng mưa và nhiệt độ tối đa tại tất cả 6 địa điểm
đều **dương và mạnh** (r = 0.46–0.61), xác nhận rằng mưa chủ yếu đến từ
giông đối lưu nhiệt mùa hè, không phải mưa front lạnh mùa đông.

---

## 🔗 Kết nối ba bộ dữ liệu

Ba bộ dữ liệu phản ánh **cùng một hệ thống khí hậu ở ba quy mô khác nhau**:

```
GISTEMP (toàn cầu, 145 năm)
    └─► Ấm lên toàn cầu → tăng cường bốc hơi → thay đổi vòng tuần hoàn nước
            └─► Weather Data (5 thành phố, 2 năm)
                    └─► Mưa cực đoan tăng (Mumbai 12.68 inch/ngày)
            └─► Minnesota (khu vực, 10 năm)
                    └─► Lượng mưa mùa hè biến động mạnh → ảnh hưởng năng suất nông nghiệp
```

---

## 🛠️ Tóm tắt các vấn đề tiền xử lý quan trọng nhất

| Dataset | Vấn đề chính | Cách xử lý |
|---------|-------------|------------|
| `weather_data.csv` | Cột `precip` kiểu string, chứa `T` (trace) | `pd.to_numeric(errors='coerce').fillna(0.0)` |
| `weather_data.csv` | `events` thiếu 61% giá trị | Không dùng cột này trong visualization |
| `global_temp.csv` | Dòng đầu là mô tả, không phải header | `skiprows=1` |
| `global_temp.csv` | `***` thay cho dữ liệu thiếu | `.replace('***', pd.NA)` rồi `pd.to_numeric()` |
| `global_temp.csv` | Cột dạng wide (Jan–Dec) cần reshape | `melt()` → map tháng → `pivot()` |
| `minnesota_weather.csv` | Thiếu 1 hàng (Duluth tháng 12/1931) | Giữ nguyên, không nội suy |
| `minnesota_weather.csv` | `mo` là số nguyên, không phải datetime | Tạo cột `date` mới bằng `pd.to_datetime()` |

---

*Phân tích thực hiện trên Python 3 với pandas, matplotlib, seaborn và numpy.*  
*Nguồn dữ liệu: mosaicData (CRAN R), NASA GISTEMP v4, agridat (CRAN R).*
