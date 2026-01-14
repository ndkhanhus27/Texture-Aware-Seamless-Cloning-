# Texture-Aware Cloning

Dự án này cài đặt thuật toán **Texture-Aware Cloning** (Ghép ảnh nhận biết kết cấu) và so sánh nó với **Poisson Image Editing** (Ghép ảnh Poisson truyền thống).

Mục tiêu là ghép một vùng đối tượng từ ảnh nguồn (source) sang ảnh đích (target) sao cho vùng ghép hòa trộn tự nhiên với nền của ảnh đích, đồng thời bảo toàn được cấu trúc và chi tiết của ảnh gốc hoặc texture của ảnh nền.

## 🌟 Tính năng

Dự án bao gồm 2 phương pháp chính:

1.  **Poisson Image Editing**:

    - Sử dụng phương trình Poisson để giải bài toán biên.
    - Hòa trộn màu sắc mượt mà nhưng đôi khi làm mất chi tiết hoặc texture của vùng nền nếu vùng ghép quá khác biệt.
    - Tham khảo: _Pérez et al., "Poisson Image Editing", 2003._

2.  **Texture-Aware Cloning**:
    - Cải tiến từ phương pháp Poisson truyền thống.
    - Bảo tồn tốt hơn texture (kết cấu) của ảnh nền tại vùng ghép, giúp kết quả trông tự nhiên hơn khi ghép vào các vùng có chi tiết phức tạp.
    - Quy trình: Làm trơn ảnh đích -> Ghép Poisson -> Cộng lại chi tiết (texture) của ảnh đích vào kết quả.

## 🛠️ Cài đặt

### Yêu cầu tiên quyết

Các thư viện cần thiết được liệt kê trong `requirements.txt`.

### Cài đặt thư viện

Bạn có thể cài đặt các thư viện phụ thuộc bằng pip:

```bash
pip install -r requirements.txt
```

Các thư viện chính bao gồm:

- `numpy`: Xử lý mảng và tính toán ma trận.
- `opencv-python`: Xử lý ảnh (đọc, ghi, biến đổi).
- `scipy`: Giải hệ phương trình tuyến tính thưa (sparse linear equations) cho thuật toán Poisson.
- `matplotlib`: Hỗ trợ hiển thị (nếu cần).

## 🚀 Hướng dẫn sử dụng

Chương trình chính được điều khiển qua file `main.py`.

1.  **Chuẩn bị dữ liệu**:

    - Đặt ảnh nguồn (`source.png`) và ảnh đích (`target.png`) vào thư mục `data/` (hoặc đường dẫn được cấu hình trong `main.py`).

2.  **Chạy chương trình**:

    ```bash
    python main.py
    ```

3.  **Tương tác**:

    - **Bước 1: Chọn vùng trên ảnh nguồn (Mask Painting)**

      - Cửa sổ hiện lên với ảnh nguồn.
      - Dùng chuột để tô/vẽ vùng bạn muốn lấy (vùng màu trắng là vùng chọn).
      - Nhấn phím **`s`** để lưu mask và tiếp tục.

    - **Bước 2: Di chuyển vùng chọn sang ảnh đích (Mask Moving)**
      - Cửa sổ hiện lên với ảnh đích và vùng mask bạn vừa chọn.
      - Dùng chuột kéo thả mask đến vị trí mong muốn trên ảnh đích.
      - Nhấn phím **`s`** để xác nhận vị trí và bắt đầu xử lý.

4.  **Kết quả**:
    - Chương trình sẽ tự động chạy cả 2 thuật toán và lưu kết quả vào thư mục chứa ảnh nguồn (mặc định là `data/`).
    - `result_traditional.png`: Kết quả ghép Poisson Image Editing (truyền thống).
    - `result_texture_aware.png`: Kết quả ghép Texture-Aware Cloning.

## Kết quả minh họa

|     Ảnh nguồn (Source)     |     Ảnh đích (Target)      |
| :------------------------: | :------------------------: |
| ![Source](data/source.png) | ![Target](data/target.png) |

|            Poisson Image Editing            |              Texture-Aware Cloning              |
| :-----------------------------------------: | :---------------------------------------------: |
| ![Traditional](data/result_traditional.png) | ![Texture Aware](data/result_texture_aware.png) |

## 🧐 Nhận xét kết quả

Từ kết quả minh họa trên, ta có thể thấy sự khác biệt rõ rệt giữa hai phương pháp:

- **Poisson Image Editing**: Phương pháp truyền thống làm rất tốt việc hòa trộn màu sắc tại vùng biên, giúp đối tượng không bị "lệch tông" so với nền. Tuy nhiên, nó có xu hướng làm **phẳng** hoặc **làm mờ** các chi tiết bên trong vùng ghép. Nếu nền có kết cấu phức tạp (như vân gỗ, thảm cỏ, mặt nước...), vùng ghép trông sẽ giống như một vết mờ đè lên, thiếu tính chân thực.
- **Texture-Aware Cloning**: Phương pháp này khắc phục được nhược điểm của Poisson truyền thống. Bằng cách tách thành phần cấu trúc (structure) và chi tiết (texture), thuật toán giữ lại được các chi tiết tần số cao của ảnh nền. Kết quả là đối tượng được ghép vào nhưng vẫn **bảo toàn được độ nhám, vân bề mặt** của nền, tạo cảm giác đối tượng thực sự "nằm trên" bề mặt đó một cách tự nhiên hơn.

## 📂 Cấu trúc dự án

```
.
├── data/                       # Thư mục chứa ảnh đầu vào và kết quả
│   ├── source.png
│   ├── target.png
│   └── ...
├── main.py                     # File chính để chạy chương trình
├── paint_mask.py               # Module hỗ trợ vẽ mask trên ảnh nguồn
├── move_mask.py                # Module hỗ trợ di chuyển mask trên ảnh đích
├── poisson_image_editing.py    # Cài đặt thuật toán Poisson Image Editing
├── poisson_texture_aware.py    # Cài đặt thuật toán Texture-Aware Cloning
├── requirements.txt            # Danh sách thư viện cần thiết
└── README.md                   # Tài liệu hướng dẫn
```

## 📝Ghi chú

- Thuật toán sử dụng thư viện `scipy.sparse` để giải hệ phương trình tuyến tính lớn một cách hiệu quả, do việc giải trực tiếp ma trận Laplacian rất tốn kém tài nguyên.
- Để thay đổi ảnh đầu vào, bạn có thể chỉnh sửa đường dẫn `source_path` và `target_path` trong hàm `main()` của file `main.py`.

## 📚 Tài liệu tham khảo

1.  Patrick Pérez, Michel Gangnet, and Andrew Blake. **"Poisson Image Editing"**. _ACM Transactions on Graphics (SIGGRAPH)_, 22(3):313-318, 2003.
2.  Shin Yoshizawa and Hideo Yokota. **"Poisson Image Analogy: Texture-Aware Seamless Cloning"**. _Computer Graphics Forum (Eurographics)_, 32(2):355-364, 2013.

---

_Dự án được thực hiện cho môn Xử lý ảnh và video số._
