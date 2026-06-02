# HƯỚNG DẪN SỬ DỤNG HỆ THỐNG VIDEO AUTOMATION v2.0

## 1. Cấu Trúc Thư Mục
*   `core/`: Chứa các "bánh răng" của hệ thống (Module logic).
*   `downloads/`: Nơi lưu trữ file âm thanh gốc.
*   `jobs/`: Nơi lưu trữ Metadata, Ảnh và Video thành phẩm.
*   `tools/`: Các script kiểm thử từng phần.
*   `legacy/`: Lưu trữ các bản tool cũ.

## 2. Cài Đặt (Lần đầu)
1.  **Cài đặt thư viện:** Chạy lệnh sau để cài các gói cần thiết:
    ```powershell
    pip install -r requirements.txt
    ```
2.  **Cài đặt Browser cho Robot:**
    ```powershell
    playwright install chromium
    ```
3.  **Cấu hình FFmpeg:**
    *   Tải `ffmpeg.exe` và `ffprobe.exe`.
    *   Đặt cả 2 file vào thư mục gốc của dự án.
4.  **Thiết lập Omnilogin:**
    *   Đảm bảo App Omnilogin đang mở (Port mặc định 35353).
    *   Các Profile YouTube phải được đăng nhập sẵn.
5.  **Cấu hình API (`config.json`):**
    *   Copy từ `config.json.example` thành `config.json`.
    *   Điền `groq_api_key` (Lấy từ Groq Cloud).
    *   Điền `pixabay_api_key` (Lấy từ Pixabay).
    *   (Tùy chọn) Điền thông tin Telegram để nhận báo cáo.

## 3. Quy Trình Vận Hành

### Bước 1: Sản xuất video (Dành cho User)
Chạy lệnh:
```powershell
python production_tool_gui.py
```
*   **Giao diện:** Một cửa sổ Tkinter sẽ hiện ra.
*   **Thao tác:** 
    1. Dán URL kênh đối thủ (Ví dụ: `https://www.youtube.com/@prayer_today/videos`).
    2. Chọn số lượng video muốn lấy.
    3. Bấm **🚀 BẮT ĐẦU SẢN XUẤT**.
*   **Kết quả:** Máy sẽ tự động thực hiện toàn bộ quy trình: Tải nhạc -> AI SEO -> Tải ảnh Pixabay -> Render Video & Thumbnail. 
*   Video sau khi sản xuất sẽ được tự động đưa vào danh sách **Chờ phát sóng** trong Database.

### Bước 2: Phân phối đa kênh (Tự động)
Chạy lệnh:
```powershell
$env:PYTHONPATH='.'; python scheduler_uploader.py
```
*   Hệ thống sẽ tự động: Quét lịch -> Render video độc nhất cho từng kênh -> Mở Omnilogin -> Tự động Upload và báo cáo Telegram.

## 4. Lưu Ý Quan Trọng
*   **Đăng nhập:** Đảm bảo các Profile trong Omnilogin đã đăng nhập sẵn YouTube.
*   **Popup:** Robot đã có cơ chế tự tắt popup, nhưng nếu gặp popup lạ quá sếp hãy báo để tôi cập nhật "vân tay" nút bấm.
*   **Database:** Không xóa file `status.db` vì đây là nơi lưu lịch sử để tránh upload trùng video lên cùng một kênh.
