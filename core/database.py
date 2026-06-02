import sqlite3
import os

class Database:
    def __init__(self, db_path="status.db"):
        self.db_path = db_path
        self.init_db()

    def get_connection(self):
        return sqlite3.connect(self.db_path)

    def init_db(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # 1. Bảng lưu trữ âm thanh đã tải (Kho nội dung gốc)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS audios (
                    id TEXT PRIMARY KEY,
                    title TEXT,
                    source_channel TEXT,
                    file_path TEXT,
                    status TEXT DEFAULT 'pending' 
                )
            ''')
            # Trạng thái status: 'pending', 'ready_to_broadcast', 'fully_broadcasted'
            
            # 2. Bảng lưu trữ profile Omnilogin (Đội quân kênh)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS profiles (
                    id TEXT PRIMARY KEY,
                    name TEXT,
                    status TEXT DEFAULT 'active'
                )
            ''')
            
            # 3. Bảng kế hoạch phát sóng hàng ngày
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS broadcast_jobs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    audio_id TEXT,
                    scheduled_date TEXT,
                    status TEXT DEFAULT 'waiting',
                    FOREIGN KEY (audio_id) REFERENCES audios(id)
                )
            ''')
            # status: 'waiting', 'running', 'completed'
            
            # 4. Bảng lịch sử upload (Chống trùng lặp tuyệt đối)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS upload_history (
                    audio_id TEXT,
                    profile_id TEXT,
                    youtube_url TEXT,
                    upload_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    status TEXT,
                    PRIMARY KEY (audio_id, profile_id),
                    FOREIGN KEY (audio_id) REFERENCES audios(id),
                    FOREIGN KEY (profile_id) REFERENCES profiles(id)
                )
            ''')
            conn.commit()

    # --- Methods cho bảng Audios ---
    def add_audio(self, audio_id, title, channel, file_path):
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT OR IGNORE INTO audios (id, title, source_channel, file_path) VALUES (?, ?, ?, ?)",
                    (audio_id, title, channel, file_path)
                )
                conn.commit()
                return True
        except Exception as e:
            print(f"DB Error (add_audio): {e}")
            return False

    def update_audio_status(self, audio_id, status):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE audios SET status = ? WHERE id = ?", (status, audio_id))
            conn.commit()

    def get_pending_audios(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, title, source_channel, file_path FROM audios WHERE status = 'pending'")
            return cursor.fetchall()

    # --- Methods cho bảng Profiles ---
    def add_profile(self, profile_id, name):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("INSERT OR REPLACE INTO profiles (id, name, status) VALUES (?, ?, 'active')", (profile_id, name))
            conn.commit()

    def get_active_profiles(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, name FROM profiles WHERE status = 'active'")
            return cursor.fetchall()

    # --- Methods cho bảng Broadcast Jobs ---
    def create_broadcast_job(self, audio_id, scheduled_date):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            # Kiểm tra xem đã có job nào đang chờ cho audio này chưa
            cursor.execute("SELECT id FROM broadcast_jobs WHERE audio_id = ? AND status = 'waiting'", (audio_id,))
            if cursor.fetchone():
                return False # Đã có job, không tạo thêm
                
            cursor.execute(
                "INSERT INTO broadcast_jobs (audio_id, scheduled_date) VALUES (?, ?)",
                (audio_id, scheduled_date)
            )
            conn.commit()
            return True

    def get_jobs_for_today(self, date_str):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, audio_id FROM broadcast_jobs WHERE scheduled_date = ? AND status = 'waiting'",
                (date_str,)
            )
            return cursor.fetchall()

    # --- Methods cho bảng Upload History ---
    def mark_as_uploaded(self, audio_id, profile_id, youtube_url="", status="success"):
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT OR REPLACE INTO upload_history (audio_id, profile_id, youtube_url, status) VALUES (?, ?, ?, ?)",
                    (audio_id, profile_id, youtube_url, status)
                )
                conn.commit()
                return True
        except Exception as e:
            print(f"DB Error (mark_as_uploaded): {e}")
            return False

    def is_already_uploaded(self, audio_id, profile_id):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT status FROM upload_history WHERE audio_id = ? AND profile_id = ? AND status = 'success'",
                (audio_id, profile_id)
            )
            return cursor.fetchone() is not None

    def deactivate_profiles_not_in(self, active_ids):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            if active_ids:
                placeholders = ','.join('?' * len(active_ids))
                cursor.execute(
                    f"UPDATE profiles SET status = 'inactive' WHERE id NOT IN ({placeholders})",
                    active_ids
                )
            else:
                cursor.execute("UPDATE profiles SET status = 'inactive'")
            conn.commit()
            return cursor.rowcount
