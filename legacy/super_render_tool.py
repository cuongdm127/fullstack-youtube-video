import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import subprocess
import os
import threading
import tempfile
import shutil
import sys
import math
import time


class FastMP3ImageRenderTool:
    def __init__(self, root):
        self.root = root
        self.root.title("AI AUTO RENDER TOOL - FAST BATCH MODE")
        self.root.geometry("740x930")
        self.root.configure(bg="#f5f6fa")

        self.audio_path = ""
        self.images_folder = ""
        self.batch_folder = ""
        self.output_folder = os.path.join(os.path.expanduser("~"), "Desktop")
        self.intro_path = ""
        self.outro_path = ""
        self.logo_path = ""

        self.batch_mode = tk.BooleanVar(value=False)

        if getattr(sys, "frozen", False):
            self.base_dir = sys._MEIPASS
        else:
            self.base_dir = os.path.dirname(os.path.abspath(__file__))

        self.ffmpeg = os.path.join(self.base_dir, "ffmpeg.exe")
        self.ffprobe = os.path.join(self.base_dir, "ffprobe.exe")

        self.render_start_time = None
        self.create_widgets()

    def create_widgets(self):
        tk.Label(
            self.root,
            text="AI AUTO RENDER TOOL\nFAST MP3 + IMAGE VIDEO + BATCH",
            font=("Arial", 18, "bold"),
            bg="#f5f6fa",
            fg="#2f3640"
        ).pack(pady=12)

        self.frame_audio = tk.LabelFrame(self.root, text=" 1. Chọn file MP3 ", bg="#f5f6fa", padx=10, pady=8)
        self.frame_audio.pack(fill="x", padx=15, pady=4)

        self.btn_audio = tk.Button(
            self.frame_audio,
            text="🎵 Chọn File MP3 / WAV / AAC / M4A",
            command=self.select_audio,
            height=2
        )
        self.btn_audio.pack(fill="x")

        self.lbl_audio = tk.Label(self.frame_audio, text="Chưa chọn audio", fg="red", bg="#f5f6fa")
        self.lbl_audio.pack(anchor="w", pady=4)

        self.frame_images = tk.LabelFrame(self.root, text=" 2. Chọn thư mục ảnh ", bg="#f5f6fa", padx=10, pady=8)
        self.frame_images.pack(fill="x", padx=15, pady=4)

        self.btn_images = tk.Button(
            self.frame_images,
            text="🖼️ Chọn Thư Mục Ảnh",
            command=self.select_images_folder,
            height=2
        )
        self.btn_images.pack(fill="x")

        self.lbl_images = tk.Label(self.frame_images, text="Chưa chọn thư mục ảnh", fg="red", bg="#f5f6fa")
        self.lbl_images.pack(anchor="w", pady=4)

        self.frame_output = tk.LabelFrame(self.root, text=" 3. Chọn thư mục lưu video ", bg="#f5f6fa", padx=10, pady=8)
        self.frame_output.pack(fill="x", padx=15, pady=4)

        tk.Button(
            self.frame_output,
            text="📁 Chọn Thư Mục Lưu Video",
            command=self.select_output_folder,
            height=2
        ).pack(fill="x")

        self.lbl_output = tk.Label(
            self.frame_output,
            text=f"Mặc định: {self.output_folder}",
            fg="green",
            bg="#f5f6fa"
        )
        self.lbl_output.pack(anchor="w", pady=4)

        self.frame_batch = tk.LabelFrame(self.root, text=" 4. Render hàng loạt ", bg="#f5f6fa", padx=10, pady=8)
        self.frame_batch.pack(fill="x", padx=15, pady=4)

        tk.Checkbutton(
            self.frame_batch,
            text="Bật render hàng loạt - bỏ qua bước chọn MP3 và thư mục ảnh",
            variable=self.batch_mode,
            command=self.toggle_batch_mode,
            bg="#f5f6fa"
        ).pack(anchor="w")

        tk.Button(
            self.frame_batch,
            text="📂 Chọn Thư Mục Batch",
            command=self.select_batch_folder,
            height=2
        ).pack(fill="x", pady=4)

        self.lbl_batch = tk.Label(self.frame_batch, text="Chưa chọn thư mục batch", fg="gray", bg="#f5f6fa")
        self.lbl_batch.pack(anchor="w")

        frame_addons = tk.LabelFrame(self.root, text=" 5. Intro / Outro / Logo ", bg="#f5f6fa", padx=10, pady=8)
        frame_addons.pack(fill="x", padx=15, pady=4)

        tk.Button(frame_addons, text="🎬 Chọn Intro Video", command=self.select_intro, width=20).grid(row=0, column=0, pady=4, sticky="w")
        self.lbl_intro = tk.Label(frame_addons, text="Chưa chọn", fg="gray", bg="#f5f6fa")
        self.lbl_intro.grid(row=0, column=1, padx=10, sticky="w")

        tk.Button(frame_addons, text="🎬 Chọn Outro Video", command=self.select_outro, width=20).grid(row=1, column=0, pady=4, sticky="w")
        self.lbl_outro = tk.Label(frame_addons, text="Chưa chọn", fg="gray", bg="#f5f6fa")
        self.lbl_outro.grid(row=1, column=1, padx=10, sticky="w")

        tk.Button(frame_addons, text="🖼️ Chọn Logo PNG", command=self.select_logo, width=20).grid(row=2, column=0, pady=4, sticky="w")
        self.lbl_logo = tk.Label(frame_addons, text="Chưa chọn", fg="gray", bg="#f5f6fa")
        self.lbl_logo.grid(row=2, column=1, padx=10, sticky="w")

        frame_settings = tk.LabelFrame(self.root, text=" 6. Cài đặt render ", bg="#f5f6fa", padx=10, pady=8)
        frame_settings.pack(fill="x", padx=15, pady=4)

        self.chk_auto_fit = tk.BooleanVar(value=True)
        tk.Checkbutton(
            frame_settings,
            text="Tự động kéo ảnh khớp 100% thời lượng MP3",
            variable=self.chk_auto_fit,
            bg="#f5f6fa"
        ).pack(anchor="w")

        self.chk_fast_render = tk.BooleanVar(value=True)
        tk.Checkbutton(
            frame_settings,
            text="Bật render nhanh, nhẹ máy",
            variable=self.chk_fast_render,
            bg="#f5f6fa"
        ).pack(anchor="w")

        self.chk_logo = tk.BooleanVar(value=True)
        tk.Checkbutton(
            frame_settings,
            text="Gắn logo nếu có chọn",
            variable=self.chk_logo,
            bg="#f5f6fa"
        ).pack(anchor="w")

        self.chk_shutdown = tk.BooleanVar(value=False)
        tk.Checkbutton(
            frame_settings,
            text="Tắt máy sau khi render xong",
            variable=self.chk_shutdown,
            bg="#f5f6fa",
            fg="red"
        ).pack(anchor="w")

        row_duration = tk.Frame(frame_settings, bg="#f5f6fa")
        row_duration.pack(anchor="w", pady=6)

        tk.Label(row_duration, text="Nếu tắt auto-fit, mỗi ảnh hiển thị:", bg="#f5f6fa").pack(side="left")
        self.txt_duration = tk.Entry(row_duration, width=6)
        self.txt_duration.insert(0, "5")
        self.txt_duration.pack(side="left", padx=5)
        tk.Label(row_duration, text="giây", bg="#f5f6fa").pack(side="left")

        frame_progress = tk.LabelFrame(self.root, text=" 7. Tiến trình render ", bg="#f5f6fa", padx=10, pady=8)
        frame_progress.pack(fill="x", padx=15, pady=4)

        self.progress_var = tk.DoubleVar(value=0)
        self.progress_bar = ttk.Progressbar(frame_progress, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(fill="x", pady=5)

        self.lbl_progress = tk.Label(
            frame_progress,
            text="Tiến trình: 0%",
            bg="#f5f6fa",
            fg="#2f3640",
            font=("Arial", 10, "bold")
        )
        self.lbl_progress.pack(anchor="w")

        self.lbl_info = tk.Label(
            self.root,
            text="Sẵn sàng render",
            bg="#f5f6fa",
            fg="#2f3640",
            font=("Arial", 10, "bold")
        )
        self.lbl_info.pack(pady=8)

        self.btn_render = tk.Button(
            self.root,
            text="🚀 BẮT ĐẦU RENDER VIDEO",
            bg="#44bd32",
            fg="white",
            font=("Arial", 14, "bold"),
            pady=12,
            command=self.start_render_thread
        )
        self.btn_render.pack(fill="x", padx=15, pady=15)

    def toggle_batch_mode(self):
        if self.batch_mode.get():
            self.frame_audio.pack_forget()
            self.frame_images.pack_forget()
            self.lbl_info.config(
                text="Đang bật render hàng loạt: chỉ cần chọn Batch + thư mục lưu video",
                fg="green"
            )
        else:
            self.frame_audio.pack(fill="x", padx=15, pady=4, before=self.frame_output)
            self.frame_images.pack(fill="x", padx=15, pady=4, before=self.frame_output)
            self.lbl_info.config(
                text="Chế độ render 1 video: cần chọn MP3 + thư mục ảnh",
                fg="#2f3640"
            )

    def select_audio(self):
        file = filedialog.askopenfilename(filetypes=[("Audio Files", "*.mp3 *.wav *.aac *.m4a")])
        if file:
            self.audio_path = file
            self.lbl_audio.config(text=os.path.basename(file), fg="green")

    def select_images_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.images_folder = folder
            count = len(self.get_images(folder))
            self.lbl_images.config(text=f"Tìm thấy {count} ảnh", fg="green")

    def select_output_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.output_folder = folder
            self.lbl_output.config(text=folder, fg="green")

    def select_batch_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.batch_folder = folder
            jobs = self.find_batch_jobs(folder)
            self.lbl_batch.config(text=f"Đã chọn batch: {len(jobs)} video hợp lệ", fg="green")

    def select_intro(self):
        file = filedialog.askopenfilename(filetypes=[("Video Files", "*.mp4 *.mov *.avi *.mkv")])
        if file:
            self.intro_path = file
            self.lbl_intro.config(text=os.path.basename(file), fg="green")

    def select_outro(self):
        file = filedialog.askopenfilename(filetypes=[("Video Files", "*.mp4 *.mov *.avi *.mkv")])
        if file:
            self.outro_path = file
            self.lbl_outro.config(text=os.path.basename(file), fg="green")

    def select_logo(self):
        file = filedialog.askopenfilename(filetypes=[("PNG Image", "*.png")])
        if file:
            self.logo_path = file
            self.lbl_logo.config(text=os.path.basename(file), fg="green")

    def get_images(self, folder):
        exts = (".jpg", ".jpeg", ".png", ".webp")
        files = []

        for root_dir, dirs, filenames in os.walk(folder):
            for filename in filenames:
                if filename.lower().endswith(exts):
                    files.append(os.path.join(root_dir, filename))

        return sorted(files)

    def find_batch_jobs(self, batch_folder):
        jobs = []

        for item in os.listdir(batch_folder):
            subfolder = os.path.join(batch_folder, item)

            if not os.path.isdir(subfolder):
                continue

            audio_files = []
            for root_dir, dirs, filenames in os.walk(subfolder):
                for filename in filenames:
                    if filename.lower().endswith((".mp3", ".wav", ".aac", ".m4a")):
                        audio_files.append(os.path.join(root_dir, filename))

            images = self.get_images(subfolder)

            if audio_files and images:
                jobs.append({
                    "name": item,
                    "folder": subfolder,
                    "audio": sorted(audio_files)[0],
                    "images": subfolder,
                    "image_count": len(images)
                })

        return jobs

    def safe_filename(self, name):
        bad_chars = '<>:"/\\|?*'
        for ch in bad_chars:
            name = name.replace(ch, "_")
        return name.strip().replace(" ", "_")

    def get_preset_crf(self):
        if self.chk_fast_render.get():
            return "ultrafast", "28"
        return "veryfast", "23"

    def set_status(self, text):
        self.root.after(0, lambda: self.lbl_info.config(text=text))

    def update_progress(self, percent, text=""):
        percent = max(0, min(100, percent))

        elapsed_text = ""
        if self.render_start_time:
            elapsed = int(time.time() - self.render_start_time)
            m = elapsed // 60
            s = elapsed % 60
            elapsed_text = f" | Đã chạy: {m:02d}:{s:02d}"

        def update_ui():
            self.progress_var.set(percent)
            self.lbl_progress.config(text=f"Tiến trình: {percent:.1f}% {text}{elapsed_text}")

        self.root.after(0, update_ui)

    def reset_progress(self):
        self.render_start_time = time.time()
        self.update_progress(0, "| Bắt đầu...")

    def run_cmd(self, cmd):
        result = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
        )

        if result.returncode != 0:
            raise Exception(result.stderr)

    def get_audio_duration(self, audio_file):
        cmd = [
            self.ffprobe,
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            audio_file
        ]

        result = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
        )

        if result.returncode != 0:
            raise Exception("Không đọc được thời lượng audio bằng ffprobe.")

        return float(result.stdout.strip())

    def normalize_video(self, input_file, output_file):
        preset, crf = self.get_preset_crf()

        cmd = [
            self.ffmpeg,
            "-y",
            "-i", input_file,
            "-f", "lavfi",
            "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
            "-filter_complex",
            "[0:v]scale=1920:1080:force_original_aspect_ratio=decrease,"
            "pad=1920:1080:(ow-iw)/2:(oh-ih)/2,"
            "setsar=1,fps=25[v]",
            "-map", "[v]",
            "-map", "0:a?",
            "-map", "1:a",
            "-shortest",
            "-c:v", "libx264",
            "-preset", preset,
            "-crf", crf,
            "-pix_fmt", "yuv420p",
            "-c:a", "aac",
            "-b:a", "192k",
            "-ar", "44100",
            "-ac", "2",
            output_file
        ]

        self.run_cmd(cmd)

    def create_image_clip(self, image_path, duration, output_file):
        preset, crf = self.get_preset_crf()

        vf = (
            "scale=1920:1080:force_original_aspect_ratio=decrease,"
            "pad=1920:1080:(ow-iw)/2:(oh-ih)/2,"
            "fps=25,setsar=1"
        )

        cmd = [
            self.ffmpeg,
            "-y",
            "-loop", "1",
            "-i", image_path,
            "-t", str(duration),
            "-vf", vf,
            "-c:v", "libx264",
            "-preset", preset,
            "-crf", crf,
            "-pix_fmt", "yuv420p",
            output_file
        ]

        self.run_cmd(cmd)

    def create_slideshow_video(self, output_file, temp_dir, progress_start=10, progress_end=84, batch_label=""):
        images = self.get_images(self.images_folder)

        if not images:
            raise Exception("Không tìm thấy ảnh trong thư mục.")

        audio_duration = self.get_audio_duration(self.audio_path)

        if self.chk_auto_fit.get():
            sec_per_img = audio_duration / len(images)
        else:
            try:
                sec_per_img = float(self.txt_duration.get())
                if sec_per_img <= 0:
                    sec_per_img = 5
            except Exception:
                sec_per_img = 5

        total_needed = math.ceil(audio_duration / sec_per_img)
        clips = []
        render_range = progress_end - progress_start

        for i in range(total_needed):
            img = images[i % len(images)]
            clip_path = os.path.join(temp_dir, f"clip_{i:05d}.mp4")

            remain = audio_duration - (i * sec_per_img)
            clip_duration = min(sec_per_img, remain)

            percent = progress_start + ((i + 1) / total_needed) * (render_range * 0.75)

            self.set_status(f"{batch_label}Đang render ảnh {i + 1}/{total_needed}...")
            self.update_progress(percent, f"| {batch_label}Ảnh {i + 1}/{total_needed}")

            self.create_image_clip(img, clip_duration, clip_path)
            clips.append(clip_path)

        list_file = os.path.join(temp_dir, "slides.txt")

        with open(list_file, "w", encoding="utf-8") as f:
            for clip in clips:
                safe_path = clip.replace("\\", "/").replace("'", "\\'")
                f.write(f"file '{safe_path}'\n")

        silent_video = os.path.join(temp_dir, "silent_slideshow.mp4")

        self.update_progress(progress_start + render_range * 0.82, f"| {batch_label}Đang ghép ảnh...")

        cmd_concat = [
            self.ffmpeg,
            "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", list_file,
            "-c", "copy",
            silent_video
        ]

        self.run_cmd(cmd_concat)

        self.update_progress(progress_start + render_range * 0.92, f"| {batch_label}Đang ghép MP3...")

        cmd_audio = [
            self.ffmpeg,
            "-y",
            "-i", silent_video,
            "-i", self.audio_path,
            "-map", "0:v",
            "-map", "1:a",
            "-t", str(audio_duration),
            "-c:v", "copy",
            "-c:a", "aac",
            "-b:a", "192k",
            "-ar", "44100",
            "-ac", "2",
            "-shortest",
            output_file
        ]

        self.run_cmd(cmd_audio)

    def add_logo(self, input_file, output_file):
        if not self.logo_path or not self.chk_logo.get():
            shutil.copy(input_file, output_file)
            return

        preset, crf = self.get_preset_crf()

        cmd = [
            self.ffmpeg,
            "-y",
            "-i", input_file,
            "-i", self.logo_path,
            "-filter_complex",
            "[1:v]scale=65:-1[logo];[0:v][logo]overlay=W-w-25:25[v]",
            "-map", "[v]",
            "-map", "0:a?",
            "-c:v", "libx264",
            "-preset", preset,
            "-crf", crf,
            "-pix_fmt", "yuv420p",
            "-c:a", "aac",
            "-b:a", "192k",
            "-ar", "44100",
            "-ac", "2",
            output_file
        ]

        self.run_cmd(cmd)

    def concat_videos(self, files, output_file, temp_dir):
        list_file = os.path.join(temp_dir, "final_concat.txt")

        with open(list_file, "w", encoding="utf-8") as f:
            for file in files:
                safe_path = file.replace("\\", "/").replace("'", "\\'")
                f.write(f"file '{safe_path}'\n")

        cmd = [
            self.ffmpeg,
            "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", list_file,
            "-c", "copy",
            "-movflags", "+faststart",
            output_file
        ]

        self.run_cmd(cmd)

    def render_one_job(self, audio_path, images_folder, output_file, temp_dir, progress_start=0, progress_end=100, batch_label=""):
        old_audio = self.audio_path
        old_images = self.images_folder

        self.audio_path = audio_path
        self.images_folder = images_folder

        try:
            segments = []

            if self.intro_path:
                self.update_progress(progress_start + 5, f"| {batch_label}Intro...")
                intro_fixed = os.path.join(temp_dir, "intro_fixed.mp4")
                self.normalize_video(self.intro_path, intro_fixed)
                segments.append(intro_fixed)

            main_raw = os.path.join(temp_dir, "main_raw.mp4")

            self.create_slideshow_video(
                main_raw,
                temp_dir,
                progress_start=progress_start + 10,
                progress_end=progress_start + ((progress_end - progress_start) * 0.84),
                batch_label=batch_label
            )

            self.update_progress(progress_start + ((progress_end - progress_start) * 0.88), f"| {batch_label}Logo...")

            main_logo = os.path.join(temp_dir, "main_logo.mp4")
            self.add_logo(main_raw, main_logo)
            segments.append(main_logo)

            if self.outro_path:
                self.update_progress(progress_start + ((progress_end - progress_start) * 0.92), f"| {batch_label}Outro...")
                outro_fixed = os.path.join(temp_dir, "outro_fixed.mp4")
                self.normalize_video(self.outro_path, outro_fixed)
                segments.append(outro_fixed)

            self.update_progress(progress_start + ((progress_end - progress_start) * 0.96), f"| {batch_label}Xuất video...")
            self.concat_videos(segments, output_file, temp_dir)

        finally:
            self.audio_path = old_audio
            self.images_folder = old_images

    def shutdown_computer(self):
        if self.chk_shutdown.get():
            messagebox.showwarning(
                "Tắt máy",
                "Render đã hoàn tất.\nMáy tính sẽ tự tắt sau 60 giây.\nMuốn hủy: mở CMD và nhập shutdown /a"
            )

            if os.name == "nt":
                os.system("shutdown /s /t 60")
            else:
                os.system("shutdown -h +1")

    def validate_tools(self):
        if not os.path.exists(self.ffmpeg):
            messagebox.showerror("Lỗi", "Không tìm thấy ffmpeg.exe.")
            return False

        if not os.path.exists(self.ffprobe):
            messagebox.showerror("Lỗi", "Không tìm thấy ffprobe.exe.")
            return False

        return True

    def start_render_thread(self):
        thread = threading.Thread(target=self.start_render)
        thread.daemon = True
        thread.start()

    def start_render(self):
        if not self.validate_tools():
            return

        if self.batch_mode.get():
            self.start_batch_render()
            return

        if not self.audio_path:
            messagebox.showerror("Lỗi", "Vui lòng chọn file MP3 / Audio.")
            return

        if not self.images_folder:
            messagebox.showerror("Lỗi", "Vui lòng chọn thư mục ảnh.")
            return

        self.root.after(
            0,
            lambda: self.btn_render.config(
                text="⚡ ĐANG RENDER...",
                state="disabled",
                bg="#7f8c8d"
            )
        )

        self.reset_progress()

        temp_dir = tempfile.mkdtemp()
        output_file = os.path.join(self.output_folder, "AI_Rendered_Video_Final.mp4")

        try:
            self.set_status("Đang render video...")

            self.render_one_job(
                self.audio_path,
                self.images_folder,
                output_file,
                temp_dir,
                0,
                100,
                ""
            )

            self.update_progress(100, "| Hoàn tất!")
            self.set_status("Render hoàn tất!")

            messagebox.showinfo("Thành công", f"Render xong!\nFile lưu tại:\n{output_file}")
            self.shutdown_computer()

        except Exception as e:
            messagebox.showerror("Lỗi render", str(e))

        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)

            self.root.after(
                0,
                lambda: self.btn_render.config(
                    text="🚀 BẮT ĐẦU RENDER VIDEO",
                    state="normal",
                    bg="#44bd32"
                )
            )

    def start_batch_render(self):
        if not self.batch_folder:
            messagebox.showerror("Lỗi", "Vui lòng chọn thư mục batch.")
            return

        jobs = self.find_batch_jobs(self.batch_folder)

        if not jobs:
            messagebox.showerror(
                "Lỗi",
                "Không tìm thấy job hợp lệ.\nMỗi thư mục con cần có ít nhất 1 file MP3 và ảnh."
            )
            return

        self.root.after(
            0,
            lambda: self.btn_render.config(
                text="⚡ ĐANG RENDER HÀNG LOẠT...",
                state="disabled",
                bg="#7f8c8d"
            )
        )

        self.reset_progress()

        try:
            total_jobs = len(jobs)

            for index, job in enumerate(jobs):
                job_name = job["name"]
                safe_name = self.safe_filename(job_name)
                output_file = os.path.join(self.output_folder, f"{safe_name}_rendered.mp4")
                temp_dir = tempfile.mkdtemp()

                try:
                    start_percent = (index / total_jobs) * 100
                    end_percent = ((index + 1) / total_jobs) * 100

                    label = f"Video {index + 1}/{total_jobs} - {job_name} | "

                    self.set_status(f"Đang render {index + 1}/{total_jobs}: {job_name}")
                    self.update_progress(start_percent, f"| Bắt đầu {label}")

                    self.render_one_job(
                        job["audio"],
                        job["images"],
                        output_file,
                        temp_dir,
                        start_percent,
                        end_percent,
                        label
                    )

                    self.update_progress(end_percent, f"| Xong video {index + 1}/{total_jobs}")

                finally:
                    shutil.rmtree(temp_dir, ignore_errors=True)

            self.update_progress(100, "| Hoàn tất render hàng loạt!")
            self.set_status("Render hàng loạt hoàn tất!")

            messagebox.showinfo(
                "Thành công",
                f"Đã render xong {total_jobs} video.\nFile lưu tại:\n{self.output_folder}"
            )
            self.shutdown_computer()

        except Exception as e:
            messagebox.showerror("Lỗi batch render", str(e))

        finally:
            self.root.after(
                0,
                lambda: self.btn_render.config(
                    text="🚀 BẮT ĐẦU RENDER VIDEO",
                    state="normal",
                    bg="#44bd32"
                )
            )


if __name__ == "__main__":
    root = tk.Tk()
    app = FastMP3ImageRenderTool(root)
    root.mainloop()
