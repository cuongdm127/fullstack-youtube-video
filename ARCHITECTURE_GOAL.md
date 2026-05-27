# Kiến Trúc Hệ Thống: Production & Multi-Channel Distribution

Hệ thống được chia làm 2 tầng độc lập để tối ưu hóa nhân sự và tài nguyên máy tính.

## 1. Luồng Sản Xuất (Production Tool) - Dành cho User
- **Mục tiêu:** Tạo ra "Nguyên liệu thô chuyên nghiệp".
- **Quy trình:**
    1. **Harvesting:** Quét kênh đối thủ, tải MP3 (yt-dlp).
    2. **AI Analysis:** Viết Metadata chuẩn SEO, trích xuất Visual Keywords (Groq Cloud).
    3. **Asset Mining:** Tải kho ảnh nền từ Pixabay dựa trên từ khóa AI.
    4. **Master Rendering:** Dựng 1 video bản Master để người dùng kiểm tra chất lượng.
- **Kết quả:** Thư mục `jobs/{video_id}` chứa đầy đủ Audio, Ảnh, Metadata. Trạng thái DB: `ready_to_broadcast`.

## 2. Luồng Phân Phối (Scheduler Uploader) - Tự động 100%
- **Mục tiêu:** Phủ sóng 1 video lên N kênh mỗi ngày với mã MD5 độc nhất.
- **Quy trình (Mỗi 24h):**
    1. **Selection:** Tự động chọn 1 Video ID có trạng thái `ready_to_broadcast`.
    2. **Profile Sync:** Lấy danh sách Profile đang hoạt động từ Omnilogin API.
    3. **On-the-fly Broadcast Loop (Duyệt từng Profile):**
        - **Unique Rendering:** Render 1 bản video độc nhất (Shuffle ảnh + Color Filter) dành riêng cho Profile đó.
        - **API Trigger:** Gửi POST tới `/ai-app/{id}/run` hoặc `/automation/workflow/start`.
        - **Data Payload:** Truyền dữ liệu Title, Desc, Video Path từ `metadata.json` vào robot Omnilogin.
        - **Logging:** Lưu lịch sử upload để tránh trùng lặp.
        - **Cleanup:** Xóa bản render tạm sau khi upload xong để tiết kiệm bộ nhớ.
    4. **Finalize:** Sau khi up đủ N Profile, đổi trạng thái Video thành `fully_broadcasted`.

## 3. Quản lý Trạng thái (Database Schema - SQLite)

### Bảng `audios` (Kho nội dung gốc)
- `id` (PK): Video ID gốc.
- `title`, `source_channel`, `file_path`.
- `status`: `pending`, `ready_to_broadcast`, `fully_broadcasted`.

### Bảng `profiles` (Danh sách kênh)
- `id` (PK): Profile ID từ Omnilogin.
- `name`: Tên kênh/profile.
- `status`: `active`, `disabled`.

### Bảng `broadcast_jobs` (Lập lịch hàng ngày)
- `id` (PK).
- `audio_id` (FK).
- `scheduled_date`: Ngày dự định đăng bài.
- `status`: `waiting`, `running`, `completed`.

### Bảng `upload_history` (Chống trùng lặp tuyệt đối)
- `audio_id` (FK).
- `profile_id` (FK).
- `upload_time`, `youtube_url`, `status`.
- *Khóa chính (PK) là cặp [audio_id + profile_id].*
