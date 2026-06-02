# Kiến Trúc Hệ Thống Video Automation (Harvesting & Broadcasting)

Hệ thống được thiết kế chuyên dụng để khai thác nội dung (Reup Audio) và phân phối hàng loạt lên mạng lưới kênh YouTube an toàn qua Omnilogin.

## 1. Cấu Trúc Luồng Công Việc

### Luồng 1: Production Tool GUI (Sản xuất nguyên liệu)
Dành cho người dùng thao tác qua giao diện đồ họa (Tkinter) để tạo ra kho "nguyên liệu sạch".
1.  **Harvester:** Quét kênh đối thủ, tải MP3 chất lượng cao.
2.  **Processor (AI):** Gọi Groq Cloud (Llama 3) để viết lại Metadata chuẩn SEO bản gốc.
3.  **SEO Filenaming:** Tự động sinh tên file vật lý chuẩn SEO dạng `slug-ten-video.mp4`.
4.  **Miner:** Tải tự động 20-30 ảnh nền từ Pixabay ném vào folder `backgrounds` của Job.
5.  **Database:** Lưu thông tin, tự động lập lịch phát sóng và chống trùng lặp Job.

### Luồng 2: Scheduler Uploader (Phân phối đa kênh đa biến)
Chạy tự động hàng ngày để phủ sóng nội dung lên mạng lưới Profile Omnilogin.
1.  **Selection:** Chọn Job có trạng thái `ready_to_broadcast` từ Database.
2.  **Multi-Variant Generation (On-the-fly):** Với mỗi Profile, hệ thống tạo ra các biến thể độc nhất:
    *   **Metadata Morphing:** Gọi AI viết lại Title/Description riêng cho từng kênh (không kênh nào trùng văn bản).
    *   **Unique Thumbnail:** Tự động chọn ảnh nền khác và render Thumbnail mới cho từng kênh.
    *   **Unique Video:** Render video với mã **MD5 độc nhất** (Shuffle ảnh + Color Filter).
3.  **Playwright Uploader:** 
    *   Mở trình duyệt Omnilogin sạch.
    *   Tự động tắt popup, ESC hashtag gợi ý.
    *   Điền Metadata biến thể và upload video/thumbnail với tên file khớp nhau.
    *   Xác thực kết quả qua `aria-checked` và đóng trình duyệt.
4.  **Cleanup:** Xóa toàn bộ file tạm sau khi upload thành công để tiết kiệm bộ nhớ.

## 2. Quản Lý Trạng Thái (Database 4 Bảng)
*   `audios`: Kho nhạc gốc và trạng thái sản xuất.
*   `profiles`: Danh sách kênh đồng bộ từ Omnilogin API.
*   `broadcast_jobs`: Kế hoạch đăng bài, chống lập lịch trùng lặp.
*   `upload_history`: Nhật ký chi tiết Video X đã up lên Profile Y, đảm bảo mỗi kênh chỉ up video đó 1 lần.

## 3. Công Nghệ Sử Dụng
*   **Ngôn ngữ:** Python 3.11+
*   **Điều khiển trình duyệt:** Playwright (Chromium over CDP).
*   **AI:** Groq API (Llama 3.1 8B).
*   **Media:** FFmpeg, Pillow.
