import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import threading
import os
import sys
import yt_dlp


class YouTubeMP3Downloader:
    def __init__(self, root):
        self.root = root
        self.root.title("TST YOUTUBE MP3 DOWNLOADER")
        self.root.geometry("780x760")
        self.root.configure(bg="#f5f6fa")

        self.output_folder = os.path.join(os.path.expanduser("~"), "Desktop")
        self.stop_download = False
        self.is_downloading = False

        if getattr(sys, "frozen", False):
            self.base_dir = sys._MEIPASS
        else:
            self.base_dir = os.path.dirname(os.path.abspath(__file__))

        self.ffmpeg_path = os.path.join(self.base_dir, "ffmpeg.exe")

        self.create_widgets()

    def create_widgets(self):
        title = tk.Label(
            self.root,
            text="TST YOUTUBE MP3 DOWNLOADER",
            font=("Arial", 20, "bold"),
            bg="#f5f6fa",
            fg="#2f3640"
        )
        title.pack(pady=12)

        frame_links = tk.LabelFrame(
            self.root,
            text=" 1. Dán link YouTube / Playlist / Channel ",
            bg="#f5f6fa",
            padx=10,
            pady=10
        )
        frame_links.pack(fill="both", padx=15, pady=5)

        self.txt_links = tk.Text(frame_links, height=8, font=("Arial", 10))
        self.txt_links.pack(fill="both", expand=True)

        tk.Label(
            frame_links,
            text="Mỗi dòng 1 link. Hỗ trợ video, playlist, channel, @handle.",
            bg="#f5f6fa",
            fg="#555"
        ).pack(anchor="w", pady=4)

        frame_output = tk.LabelFrame(
            self.root,
            text=" 2. Thư mục lưu MP3 ",
            bg="#f5f6fa",
            padx=10,
            pady=10
        )
        frame_output.pack(fill="x", padx=15, pady=5)

        tk.Button(
            frame_output,
            text="📁 Chọn thư mục lưu",
            command=self.select_output_folder,
            height=2
        ).pack(fill="x")

        self.lbl_output = tk.Label(
            frame_output,
            text=f"Mặc định: {self.output_folder}",
            bg="#f5f6fa",
            fg="green"
        )
        self.lbl_output.pack(anchor="w", pady=4)

        frame_settings = tk.LabelFrame(
            self.root,
            text=" 3. Cài đặt tải ",
            bg="#f5f6fa",
            padx=10,
            pady=10
        )
        frame_settings.pack(fill="x", padx=15, pady=5)

        row1 = tk.Frame(frame_settings, bg="#f5f6fa")
        row1.pack(fill="x", pady=4)

        tk.Label(row1, text="Bitrate MP3:", bg="#f5f6fa").pack(side="left")
        self.bitrate_var = tk.StringVar(value="192")
        self.combo_bitrate = ttk.Combobox(
            row1,
            textvariable=self.bitrate_var,
            values=["128", "192", "256", "320"],
            width=8,
            state="readonly"
        )
        self.combo_bitrate.pack(side="left", padx=8)

        tk.Label(row1, text="Giới hạn số video:", bg="#f5f6fa").pack(side="left", padx=(20, 0))
        self.txt_limit = tk.Entry(row1, width=8)
        self.txt_limit.insert(0, "0")
        self.txt_limit.pack(side="left", padx=8)

        tk.Label(
            row1,
            text="0 = tải tất cả",
            bg="#f5f6fa",
            fg="#666"
        ).pack(side="left")

        self.create_channel_folder = tk.BooleanVar(value=True)
        tk.Checkbutton(
            frame_settings,
            text="Tự tạo thư mục theo tên kênh",
            variable=self.create_channel_folder,
            bg="#f5f6fa"
        ).pack(anchor="w")

        self.skip_existing = tk.BooleanVar(value=True)
        tk.Checkbutton(
            frame_settings,
            text="Bỏ qua file đã tải trước đó",
            variable=self.skip_existing,
            bg="#f5f6fa"
        ).pack(anchor="w")

        self.download_playlist = tk.BooleanVar(value=True)
        tk.Checkbutton(
            frame_settings,
            text="Cho phép tải playlist / toàn bộ kênh",
            variable=self.download_playlist,
            bg="#f5f6fa"
        ).pack(anchor="w")

        frame_progress = tk.LabelFrame(
            self.root,
            text=" 4. Tiến trình ",
            bg="#f5f6fa",
            padx=10,
            pady=10
        )
        frame_progress.pack(fill="x", padx=15, pady=5)

        self.progress_var = tk.DoubleVar(value=0)
        self.progress_bar = ttk.Progressbar(
            frame_progress,
            variable=self.progress_var,
            maximum=100
        )
        self.progress_bar.pack(fill="x", pady=5)

        self.lbl_progress = tk.Label(
            frame_progress,
            text="Sẵn sàng tải",
            bg="#f5f6fa",
            fg="#2f3640",
            font=("Arial", 10, "bold")
        )
        self.lbl_progress.pack(anchor="w")

        frame_log = tk.LabelFrame(
            self.root,
            text=" 5. Nhật ký tải ",
            bg="#f5f6fa",
            padx=10,
            pady=10
        )
        frame_log.pack(fill="both", expand=True, padx=15, pady=5)

        self.txt_log = tk.Text(frame_log, height=10, font=("Consolas", 9))
        self.txt_log.pack(fill="both", expand=True)

        frame_buttons = tk.Frame(self.root, bg="#f5f6fa")
        frame_buttons.pack(fill="x", padx=15, pady=12)

        self.btn_download = tk.Button(
            frame_buttons,
            text="⬇️ BẮT ĐẦU TẢI MP3",
            command=self.start_download_thread,
            bg="#44bd32",
            fg="white",
            font=("Arial", 13, "bold"),
            pady=12
        )
        self.btn_download.pack(side="left", fill="x", expand=True, padx=(0, 5))

        self.btn_stop = tk.Button(
            frame_buttons,
            text="⛔ DỪNG",
            command=self.stop,
            bg="#c0392b",
            fg="white",
            font=("Arial", 13, "bold"),
            pady=12,
            state="disabled"
        )
        self.btn_stop.pack(side="left", fill="x", expand=True, padx=(5, 0))

    def select_output_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.output_folder = folder
            self.lbl_output.config(text=folder, fg="green")

    def log(self, text):
        def update():
            self.txt_log.insert(tk.END, text + "\n")
            self.txt_log.see(tk.END)

        self.root.after(0, update)

    def set_progress(self, percent, text):
        def update():
            self.progress_var.set(percent)
            self.lbl_progress.config(text=text)

        self.root.after(0, update)

    def stop(self):
        self.stop_download = True
        self.log("⛔ Đang yêu cầu dừng tải...")

    def get_links(self):
        raw = self.txt_links.get("1.0", tk.END).strip()
        links = [line.strip() for line in raw.splitlines() if line.strip()]
        return links

    def get_limit(self):
        try:
            value = int(self.txt_limit.get().strip())
            return value if value > 0 else None
        except Exception:
            return None

    def progress_hook(self, d):
        if self.stop_download:
            raise Exception("Người dùng đã dừng tải.")

        status = d.get("status")

        if status == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate")
            downloaded = d.get("downloaded_bytes", 0)

            if total:
                percent = downloaded / total * 100
                speed = d.get("speed", 0)
                speed_mb = speed / 1024 / 1024 if speed else 0
                self.set_progress(
                    percent,
                    f"Đang tải: {percent:.1f}% | Tốc độ: {speed_mb:.2f} MB/s"
                )
            else:
                self.set_progress(0, "Đang tải...")

        elif status == "finished":
            self.set_progress(100, "Đã tải xong, đang chuyển sang MP3...")
            filename = d.get("filename", "")
            self.log(f"✅ Đã tải xong: {os.path.basename(filename)}")

    def build_ydl_options(self):
        bitrate = self.bitrate_var.get()
        limit = self.get_limit()

        if self.create_channel_folder.get():
            outtmpl = os.path.join(
                self.output_folder,
                "%(uploader|Unknown_Channel)s",
                "%(title).180s.%(ext)s"
            )
        else:
            outtmpl = os.path.join(
                self.output_folder,
                "%(title).180s.%(ext)s"
            )

        options = {
            "format": "bestaudio/best",
            "outtmpl": outtmpl,
            "noplaylist": not self.download_playlist.get(),
            "ignoreerrors": True,
            "continuedl": True,
            "overwrites": not self.skip_existing.get(),
            "windowsfilenames": True,
            "restrictfilenames": False,
            "quiet": True,
            "no_warnings": True,
            "progress_hooks": [self.progress_hook],
            "postprocessors": [
                {
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "mp3",
                    "preferredquality": bitrate,
                }
            ],
        }

        if os.path.exists(self.ffmpeg_path):
            options["ffmpeg_location"] = self.base_dir

        if limit:
            options["playlistend"] = limit

        return options

    def start_download_thread(self):
        thread = threading.Thread(target=self.start_download)
        thread.daemon = True
        thread.start()

    def start_download(self):
        if self.is_downloading:
            return

        links = self.get_links()

        if not links:
            messagebox.showerror("Lỗi", "Vui lòng dán ít nhất 1 link YouTube.")
            return

        self.stop_download = False
        self.is_downloading = True

        self.root.after(0, lambda: self.btn_download.config(state="disabled", text="⚡ ĐANG TẢI..."))
        self.root.after(0, lambda: self.btn_stop.config(state="normal"))

        self.log("====================================")
        self.log("🚀 Bắt đầu tải MP3...")
        self.log(f"📁 Thư mục lưu: {self.output_folder}")
        self.log("====================================")

        try:
            ydl_opts = self.build_ydl_options()

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                for index, link in enumerate(links, start=1):
                    if self.stop_download:
                        break

                    self.log(f"🔗 Link {index}/{len(links)}: {link}")
                    self.set_progress(0, f"Đang xử lý link {index}/{len(links)}...")

                    try:
                        ydl.download([link])
                    except Exception as e:
                        self.log(f"❌ Lỗi link: {link}")
                        self.log(str(e))

            if self.stop_download:
                self.set_progress(0, "Đã dừng tải.")
                self.log("⛔ Đã dừng tải theo yêu cầu.")
            else:
                self.set_progress(100, "Hoàn tất tải MP3.")
                self.log("✅ Hoàn tất toàn bộ.")

                messagebox.showinfo(
                    "Thành công",
                    f"Đã tải xong MP3.\nFile lưu tại:\n{self.output_folder}"
                )

        except Exception as e:
            messagebox.showerror("Lỗi", str(e))
            self.log(f"❌ Lỗi hệ thống: {e}")

        finally:
            self.is_downloading = False
            self.root.after(0, lambda: self.btn_download.config(state="normal", text="⬇️ BẮT ĐẦU TẢI MP3"))
            self.root.after(0, lambda: self.btn_stop.config(state="disabled"))


if __name__ == "__main__":
    root = tk.Tk()
    app = YouTubeMP3Downloader(root)
    root.mainloop()
