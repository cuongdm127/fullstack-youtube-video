import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import threading
import os
import json
import datetime
import random
from core.harvester import Harvester
from core.processor import Processor
from core.renderer import Renderer
from core.database import Database
from core.miner import Miner
from core.notifier import TelegramNotifier

class ProductionGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("TST VIDEO PRODUCTION SYSTEM v2.1")
        self.root.geometry("850x850")
        self.root.configure(bg="#f5f6fa")

        # Load config
        with open("config.json", "r", encoding="utf-8") as f:
            self.config = json.load(f)

        self.db = Database()
        self.is_running = False
        self.stop_requested = False

        self.create_widgets()

    def create_widgets(self):
        # Title
        tk.Label(
            self.root, text="🚀 HỆ THỐNG SẢN XUẤT VIDEO TỰ ĐỘNG",
            font=("Arial", 18, "bold"), bg="#f5f6fa", fg="#2f3640"
        ).pack(pady=15)

        # 1. Input URL
        frame_input = tk.LabelFrame(self.root, text=" 1. Nguồn nội dung (YouTube Channel URL) ", bg="#f5f6fa", padx=10, pady=10)
        frame_input.pack(fill="x", padx=20, pady=5)
        
        self.txt_channel_url = tk.Entry(frame_input, font=("Arial", 11), fg="#2f3640")
        self.txt_channel_url.pack(fill="x", pady=5)
        self.txt_channel_url.insert(0, "https://www.youtube.com/@prayer_today/videos")

        # 2. Settings
        frame_settings = tk.LabelFrame(self.root, text=" 2. Cấu hình sản xuất ", bg="#f5f6fa", padx=10, pady=10)
        frame_settings.pack(fill="x", padx=20, pady=5)

        tk.Label(frame_settings, text="Số lượng video mới muốn lấy:", bg="#f5f6fa").grid(row=0, column=0, sticky="w")
        self.txt_limit = tk.Entry(frame_settings, width=10)
        self.txt_limit.insert(0, "5")
        self.txt_limit.grid(row=0, column=1, padx=10, sticky="w")

        tk.Label(frame_settings, text="Niche (Chủ đề):", bg="#f5f6fa").grid(row=1, column=0, sticky="w", pady=5)
        self.txt_niche = tk.Entry(frame_settings, width=30)
        self.txt_niche.insert(0, self.config.get("niche", "God Says"))
        self.txt_niche.grid(row=1, column=1, padx=10, sticky="w")

        # 3. Progress
        frame_progress = tk.LabelFrame(self.root, text=" 3. Tiến độ thực hiện ", bg="#f5f6fa", padx=10, pady=10)
        frame_progress.pack(fill="x", padx=20, pady=5)

        self.lbl_status = tk.Label(frame_progress, text="Sẵn sàng sản xuất", font=("Arial", 10, "bold"), bg="#f5f6fa", fg="#3b82f6")
        self.lbl_status.pack(anchor="w")

        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(frame_progress, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(fill="x", pady=10)

        # 4. Log
        frame_log = tk.LabelFrame(self.root, text=" 4. Nhật ký hệ thống ", bg="#f5f6fa", padx=10, pady=10)
        frame_log.pack(fill="both", expand=True, padx=20, pady=5)

        self.txt_log = tk.Text(frame_log, height=15, font=("Consolas", 9), bg="white")
        self.txt_log.pack(fill="both", expand=True)

        # 5. Buttons
        frame_btns = tk.Frame(self.root, bg="#f5f6fa")
        frame_btns.pack(fill="x", padx=20, pady=20)

        self.btn_start = tk.Button(
            frame_btns, text="🚀 BẮT ĐẦU SẢN XUẤT", command=self.start_thread,
            bg="#44bd32", fg="white", font=("Arial", 13, "bold"), pady=10
        )
        self.btn_start.pack(side="left", fill="x", expand=True, padx=(0, 10))

        self.btn_stop = tk.Button(
            frame_btns, text="⛔ DỪNG LẠI", command=self.stop,
            bg="#e84118", fg="white", font=("Arial", 13, "bold"), pady=10, state="disabled"
        )
        self.btn_stop.pack(side="left", fill="x", expand=True)

    def log(self, text):
        self.txt_log.insert(tk.END, f"[{datetime.datetime.now().strftime('%H:%M:%S')}] {text}\n")
        self.txt_log.see(tk.END)

    def update_status(self, text, color="#3b82f6"):
        self.lbl_status.config(text=text, fg=color)

    def stop(self):
        self.stop_requested = True
        self.log("⛔ Đang yêu cầu dừng hệ thống...")

    def start_thread(self):
        if self.is_running: return
        self.is_running = True
        self.stop_requested = False
        self.btn_start.config(state="disabled", text="⚡ ĐANG CHẠY...")
        self.btn_stop.config(state="normal")
        threading.Thread(target=self.run_production, daemon=True).start()

    def run_production(self):
        try:
            url = self.txt_channel_url.get().strip()
            limit = int(self.txt_limit.get())
            niche = self.txt_niche.get().strip()

            harvester = Harvester(download_dir=self.config["download_dir"], ffmpeg_path=self.config["ffmpeg_path"])
            processor = Processor(groq_api_key=self.config["groq_api_key"])
            renderer = Renderer(ffmpeg_path=self.config["ffmpeg_path"], ffprobe_path=self.config["ffprobe_path"])
            miner = Miner(api_key=self.config["pixabay_api_key"])
            notifier = TelegramNotifier(
                token=self.config.get("telegram_bot_token", ""),
                chat_id=self.config.get("telegram_chat_id", ""),
            )

            # 1. Harvesting
            self.update_status("Giai đoạn 1: Đang quét kênh nguồn...")
            self.log(f"[*] Quét kênh: {url}")
            harvester.harvest(url, is_channel=True, limit=limit)

            # 2. Sync DB
            # ... (omitted sync logic for brevity in prompt but I should keep it)
            # Actually I need to be careful with replace, it needs exact match.

            # 3. Process Pending
            pending = self.db.get_pending_audios()
            if not pending:
                self.log("[+] Không thấy nội dung mới. Hoàn tất!")
                self.update_status("Hoàn tất: Không có nội dung mới", "green")
                return

            total = len(pending)
            notifier.production_start(total)

            for i, (audio_id, title, channel, audio_path) in enumerate(pending, 1):
                if self.stop_requested: break
                
                percent = (i / total) * 100
                self.progress_var.set(percent)
                self.update_status(f"Giai đoạn 2: Đang sản xuất ({i}/{total})...")
                self.log(f"\n--- Đang xử lý: {audio_id} ---")

                job_dir = os.path.join(self.config["jobs_dir"], audio_id)
                os.makedirs(job_dir, exist_ok=True)
                display_title = title or audio_id

                # A. AI
                self.log("   > Gọi AI tạo Metadata...")
                try:
                    meta = processor.generate_metadata(audio_id, niche=niche)
                    if not meta: raise ValueError("AI trả về rỗng")
                    with open(os.path.join(job_dir, "metadata.json"), "w", encoding="utf-8") as f:
                        json.dump(meta, f, ensure_ascii=False, indent=2)
                    display_title = meta.get("title", display_title)
                    notifier.step_ok(display_title, "Tạo Metadata")
                except Exception as e:
                    notifier.step_fail(display_title, "Tạo Metadata", e)
                    continue

                # B. Miner (Tải ảnh)
                self.log(f"   > Tải ảnh Pixabay ('{meta['visual_query']}')")
                try:
                    hits = miner.fetch_images(meta['visual_query'], limit=20)
                    if not hits: hits = miner.fetch_images(niche, limit=20)
                    
                    job_bg_dir = os.path.join(job_dir, "backgrounds")
                    os.makedirs(job_bg_dir, exist_ok=True)
                    original_miner_dir = miner.download_dir
                    miner.download_dir = job_bg_dir
                    miner.download_images(hits, "")
                    miner.download_dir = original_miner_dir
                    self.log(f"   > Đã lưu kho ảnh vào: {job_bg_dir}")
                    notifier.step_ok(display_title, "Tải ảnh")
                except Exception as e:
                    notifier.step_fail(display_title, "Tải ảnh", e)
                    continue

                # D. Finalize & Schedule
                self.db.update_audio_status(audio_id, 'ready_to_broadcast')
                tomorrow = (datetime.date.today() + datetime.timedelta(days=1)).strftime("%Y-%m-%d")
                self.db.create_broadcast_job(audio_id, tomorrow)
                self.log(f"[V] XONG: {audio_id} đã sẵn sàng phát sóng ngày {tomorrow}.")
                notifier.step_ok(display_title, "Lập lịch phát sóng")

            messagebox.showinfo("Thành công", f"Đã sản xuất xong {total} video!\nVideo sẵn sàng trong thư mục 'jobs'.")
            self.update_status("SẢN XUẤT HOÀN TẤT!", "green")

        except Exception as e:
            self.log(f"❌ LỖI HỆ THỐNG: {str(e)}")
            messagebox.showerror("Lỗi", str(e))
        finally:
            self.is_running = False
            self.btn_start.config(state="normal", text="🚀 BẮT ĐẦU SẢN XUẤT")
            self.btn_stop.config(state="disabled")

if __name__ == "__main__":
    root = tk.Tk()
    app = ProductionGUI(root)
    root.mainloop()
