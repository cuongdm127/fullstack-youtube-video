import os
import re
import json
import random
import textwrap
import threading
import requests
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageTk, ImageStat


class TSTThumbnailMakerProAI:
    def __init__(self, root):
        self.root = root
        self.root.title("TST TẠO THUMBNAIL PRO - SMART COLOR")
        self.root.geometry("1120x980")
        self.root.configure(bg="#f5f6fa")

        self.thu_muc_template_tong = ""
        self.thu_muc_anh_nen = ""
        self.duong_dan_logo = ""
        self.thu_muc_luu = os.path.join(os.path.expanduser("~"), "Desktop")
        self.duong_dan_preset = "cai_dat_thumbnail.json"
        self.anh_preview = None
        self.danh_sach_template = []

        self.tao_giao_dien()
        self.tai_cai_dat(silent=True)

    def tao_giao_dien(self):
        tk.Label(
            self.root,
            text="TST TẠO THUMBNAIL PRO - SMART COLOR",
            font=("Arial", 22, "bold"),
            bg="#f5f6fa",
            fg="#2f3640"
        ).pack(pady=10)

        khung_api = tk.LabelFrame(self.root, text=" 1. API GROQ ", bg="#f5f6fa", padx=10, pady=8)
        khung_api.pack(fill="x", padx=15, pady=4)

        self.o_api = tk.Entry(khung_api, show="*", font=("Arial", 11))
        self.o_api.pack(fill="x", pady=4)

        khung_tieu_de = tk.LabelFrame(
            self.root,
            text=" 2. Nhập tiêu đề video - mỗi dòng là 1 tiêu đề ",
            bg="#f5f6fa",
            padx=10,
            pady=8
        )
        khung_tieu_de.pack(fill="x", padx=15, pady=4)

        self.o_tieu_de = tk.Text(khung_tieu_de, height=5, font=("Arial", 10))
        self.o_tieu_de.pack(fill="x")

        khung_template = tk.LabelFrame(
            self.root,
            text=" 3. Quản lý Template kênh ",
            bg="#f5f6fa",
            padx=10,
            pady=8
        )
        khung_template.pack(fill="x", padx=15, pady=4)

        tk.Button(
            khung_template,
            text="📂 Chọn thư mục TEMPLATE tổng",
            command=self.chon_thu_muc_template_tong,
            height=2
        ).grid(row=0, column=0, sticky="ew", padx=5, pady=4)

        tk.Label(khung_template, text="Chọn Template:", bg="#f5f6fa").grid(row=0, column=1, sticky="e", padx=5)

        self.bien_template_folder = tk.StringVar(value="")
        self.combo_template_folder = ttk.Combobox(
            khung_template,
            textvariable=self.bien_template_folder,
            values=[],
            width=28,
            state="readonly"
        )
        self.combo_template_folder.grid(row=0, column=2, sticky="ew", padx=5)
        self.combo_template_folder.bind("<<ComboboxSelected>>", self.ap_dung_template_da_chon)

        tk.Button(
            khung_template,
            text="✅ Áp dụng Template",
            command=self.ap_dung_template_da_chon,
            height=2
        ).grid(row=0, column=3, sticky="ew", padx=5)

        khung_template.grid_columnconfigure(0, weight=1)
        khung_template.grid_columnconfigure(2, weight=1)

        self.lbl_template_tong = tk.Label(khung_template, text="Chưa chọn thư mục template tổng", bg="#f5f6fa", fg="gray")
        self.lbl_template_tong.grid(row=1, column=0, columnspan=4, sticky="w", padx=5)

        khung_duong_dan = tk.LabelFrame(
            self.root,
            text=" 4. Ảnh nền / Logo / Thư mục lưu ",
            bg="#f5f6fa",
            padx=10,
            pady=8
        )
        khung_duong_dan.pack(fill="x", padx=15, pady=4)

        tk.Button(khung_duong_dan, text="🖼️ Chọn thư mục ảnh nền", command=self.chon_thu_muc_anh_nen, height=2).grid(row=0, column=0, sticky="ew", padx=5, pady=4)
        tk.Button(khung_duong_dan, text="🏷️ Chọn Logo PNG", command=self.chon_logo, height=2).grid(row=0, column=1, sticky="ew", padx=5, pady=4)
        tk.Button(khung_duong_dan, text="📁 Chọn thư mục lưu", command=self.chon_thu_muc_luu, height=2).grid(row=0, column=2, sticky="ew", padx=5, pady=4)

        khung_duong_dan.grid_columnconfigure(0, weight=1)
        khung_duong_dan.grid_columnconfigure(1, weight=1)
        khung_duong_dan.grid_columnconfigure(2, weight=1)

        self.lbl_anh_nen = tk.Label(khung_duong_dan, text="Chưa chọn ảnh nền", bg="#f5f6fa", fg="red")
        self.lbl_anh_nen.grid(row=1, column=0, sticky="w", padx=5)

        self.lbl_logo = tk.Label(khung_duong_dan, text="Chưa chọn logo", bg="#f5f6fa", fg="gray")
        self.lbl_logo.grid(row=1, column=1, sticky="w", padx=5)

        self.lbl_luu = tk.Label(khung_duong_dan, text=f"Mặc định: {self.thu_muc_luu}", bg="#f5f6fa", fg="green")
        self.lbl_luu.grid(row=1, column=2, sticky="w", padx=5)

        khung_cai_dat = tk.LabelFrame(
            self.root,
            text=" 5. Cài đặt thumbnail đồng nhất ",
            bg="#f5f6fa",
            padx=10,
            pady=8
        )
        khung_cai_dat.pack(fill="x", padx=15, pady=4)

        dong_1 = tk.Frame(khung_cai_dat, bg="#f5f6fa")
        dong_1.pack(fill="x", pady=3)

        tk.Label(dong_1, text="Model GROQ:", bg="#f5f6fa").pack(side="left")
        self.bien_model = tk.StringVar(value="llama-3.1-8b-instant")
        ttk.Combobox(
            dong_1,
            textvariable=self.bien_model,
            values=["llama-3.1-8b-instant", "llama-3.3-70b-versatile", "gemma2-9b-it"],
            width=25,
            state="readonly"
        ).pack(side="left", padx=8)

        tk.Label(dong_1, text="Chủ đề kênh:", bg="#f5f6fa").pack(side="left", padx=(20, 0))
        self.bien_chu_de = tk.StringVar(value="God Says")
        ttk.Combobox(
            dong_1,
            textvariable=self.bien_chu_de,
            values=[
                "God Says", "Jesus Messages", "Christian Prayer", "Healing Prayer",
                "Morning Prayer", "Night Prayer", "Archangel Michael", "Archangel Messages",
                "Divine Guidance", "Bible Inspiration", "Faith Motivation", "Spiritual"
            ],
            width=22
        ).pack(side="left", padx=8)

        tk.Label(dong_1, text="Style màu:", bg="#f5f6fa").pack(side="left", padx=(20, 0))
        self.bien_template = tk.StringVar(value="God Says Gold")
        ttk.Combobox(
            dong_1,
            textvariable=self.bien_template,
            values=["God Says Gold", "Jesus Light", "Archangel Blue", "Prayer Peace", "Dark Mystery", "Clean White"],
            width=18,
            state="readonly"
        ).pack(side="left", padx=8)

        dong_2 = tk.Frame(khung_cai_dat, bg="#f5f6fa")
        dong_2.pack(fill="x", pady=3)

        tk.Label(dong_2, text="Vị trí chữ:", bg="#f5f6fa").pack(side="left")
        self.bien_vi_tri_chu = tk.StringVar(value="Góc trái dưới")
        ttk.Combobox(
            dong_2,
            textvariable=self.bien_vi_tri_chu,
            values=["Góc trái dưới", "Góc phải dưới", "Giữa ảnh", "Dưới toàn chiều ngang"],
            width=22,
            state="readonly"
        ).pack(side="left", padx=8)

        tk.Label(dong_2, text="Số phiên bản / tiêu đề:", bg="#f5f6fa").pack(side="left", padx=(20, 0))
        self.bien_so_phien_ban = tk.StringVar(value="1")
        ttk.Combobox(dong_2, textvariable=self.bien_so_phien_ban, values=["1", "2", "3"], width=5, state="readonly").pack(side="left", padx=8)

        self.bien_dung_groq = tk.BooleanVar(value=True)
        tk.Checkbutton(dong_2, text="Dùng GROQ viết lại tiêu đề và tạo hook", variable=self.bien_dung_groq, bg="#f5f6fa").pack(side="left", padx=20)

        dong_3 = tk.Frame(khung_cai_dat, bg="#f5f6fa")
        dong_3.pack(fill="x", pady=3)

        self.bien_random_anh = tk.BooleanVar(value=True)
        tk.Checkbutton(dong_3, text="Random ảnh nền, hạn chế trùng", variable=self.bien_random_anh, bg="#f5f6fa").pack(side="left")

        self.bien_gan_logo = tk.BooleanVar(value=True)
        tk.Checkbutton(dong_3, text="Gắn logo nếu có", variable=self.bien_gan_logo, bg="#f5f6fa").pack(side="left", padx=20)

        self.bien_luu_tieu_de_moi = tk.BooleanVar(value=True)
        tk.Checkbutton(dong_3, text="Lưu tiêu đề mới do AI viết lại", variable=self.bien_luu_tieu_de_moi, bg="#f5f6fa").pack(side="left")

        self.bien_mau_chu_thong_minh = tk.BooleanVar(value=True)
        tk.Checkbutton(
            dong_3,
            text="Tự chọn màu chữ thông minh theo ảnh nền",
            variable=self.bien_mau_chu_thong_minh,
            bg="#f5f6fa",
            fg="#c0392b"
        ).pack(side="left", padx=20)

        dong_4 = tk.Frame(khung_cai_dat, bg="#f5f6fa")
        dong_4.pack(fill="x", pady=3)

        tk.Label(dong_4, text="Hook thủ công nếu không dùng AI:", bg="#f5f6fa").pack(side="left")
        self.o_hook_thu_cong = tk.Entry(dong_4, font=("Arial", 10))
        self.o_hook_thu_cong.pack(side="left", fill="x", expand=True, padx=8)

        khung_nut = tk.Frame(self.root, bg="#f5f6fa")
        khung_nut.pack(fill="x", padx=15, pady=6)

        tk.Button(khung_nut, text="👁️ Xem thử ảnh đầu tiên", command=self.xem_thu_anh_dau_tien, bg="#2980b9", fg="white", font=("Arial", 11, "bold"), pady=8).pack(side="left", fill="x", expand=True, padx=5)
        tk.Button(khung_nut, text="💾 Lưu cài đặt", command=self.luu_cai_dat, bg="#8e44ad", fg="white", font=("Arial", 11, "bold"), pady=8).pack(side="left", fill="x", expand=True, padx=5)
        tk.Button(khung_nut, text="📂 Tải cài đặt", command=lambda: self.tai_cai_dat(silent=False), bg="#34495e", fg="white", font=("Arial", 11, "bold"), pady=8).pack(side="left", fill="x", expand=True, padx=5)

        self.nut_tao = tk.Button(
            self.root,
            text="🚀 TẠO THUMBNAIL HÀNG LOẠT",
            command=self.bat_dau_luong_tao,
            bg="#44bd32",
            fg="white",
            font=("Arial", 14, "bold"),
            pady=12
        )
        self.nut_tao.pack(fill="x", padx=15, pady=8)

        khung_preview = tk.LabelFrame(self.root, text=" 6. Xem trước thumbnail ", bg="#f5f6fa", padx=10, pady=8)
        khung_preview.pack(fill="both", expand=True, padx=15, pady=4)

        self.lbl_preview = tk.Label(khung_preview, text="Ảnh xem trước sẽ hiển thị tại đây", bg="#dcdde1", fg="#2f3640")
        self.lbl_preview.pack(fill="both", expand=True)

        khung_log = tk.LabelFrame(self.root, text=" 7. Nhật ký xử lý ", bg="#f5f6fa", padx=10, pady=8)
        khung_log.pack(fill="both", expand=True, padx=15, pady=4)

        self.o_log = tk.Text(khung_log, height=6, font=("Consolas", 9))
        self.o_log.pack(fill="both", expand=True)

    def ghi_log(self, noi_dung):
        self.root.after(0, lambda: self._ghi_log(noi_dung))

    def _ghi_log(self, noi_dung):
        self.o_log.insert(tk.END, noi_dung + "\n")
        self.o_log.see(tk.END)

    def chon_thu_muc_template_tong(self):
        folder = filedialog.askdirectory()
        if folder:
            self.thu_muc_template_tong = folder
            self.cap_nhat_danh_sach_template()
            self.lbl_template_tong.config(text=f"Đã chọn template tổng: {folder}", fg="green")

    def cap_nhat_danh_sach_template(self):
        self.danh_sach_template = []
        if not self.thu_muc_template_tong or not os.path.isdir(self.thu_muc_template_tong):
            return
        for item in os.listdir(self.thu_muc_template_tong):
            path = os.path.join(self.thu_muc_template_tong, item)
            if os.path.isdir(path):
                self.danh_sach_template.append(item)
        self.danh_sach_template.sort()
        self.combo_template_folder["values"] = self.danh_sach_template
        if self.danh_sach_template:
            self.bien_template_folder.set(self.danh_sach_template[0])

    def ap_dung_template_da_chon(self, event=None):
        ten_template = self.bien_template_folder.get().strip()
        if not ten_template:
            messagebox.showerror("Lỗi", "Vui lòng chọn template.")
            return

        folder = os.path.join(self.thu_muc_template_tong, ten_template)
        if not os.path.isdir(folder):
            messagebox.showerror("Lỗi", "Không tìm thấy thư mục template.")
            return

        images_folder = os.path.join(folder, "images")
        self.thu_muc_anh_nen = images_folder if os.path.isdir(images_folder) else folder

        logo_path = os.path.join(folder, "logo.png")
        if os.path.exists(logo_path):
            self.duong_dan_logo = logo_path
            self.lbl_logo.config(text=os.path.basename(logo_path), fg="green")

        preset_path = os.path.join(folder, "preset.json")
        if os.path.exists(preset_path):
            self.ap_dung_preset_template(preset_path)

        count = len(self.lay_danh_sach_anh(self.thu_muc_anh_nen))
        self.lbl_anh_nen.config(text=f"Template {ten_template}: {count} ảnh nền", fg="green")
        self.ghi_log(f"Đã áp dụng template: {ten_template}")

    def ap_dung_preset_template(self, preset_path):
        try:
            with open(preset_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            self.bien_chu_de.set(data.get("chu_de", self.bien_chu_de.get()))
            self.bien_template.set(data.get("style_mau", data.get("template", self.bien_template.get())))
            self.bien_vi_tri_chu.set(data.get("vi_tri_chu", self.bien_vi_tri_chu.get()))
            self.bien_so_phien_ban.set(str(data.get("so_phien_ban", self.bien_so_phien_ban.get())))
            self.bien_random_anh.set(bool(data.get("random_anh", self.bien_random_anh.get())))
            self.bien_gan_logo.set(bool(data.get("gan_logo", self.bien_gan_logo.get())))
            self.bien_mau_chu_thong_minh.set(bool(data.get("mau_chu_thong_minh", self.bien_mau_chu_thong_minh.get())))
            self.ghi_log("Đã nạp preset.json của template.")
        except Exception as e:
            self.ghi_log(f"Lỗi đọc preset template: {e}")

    def chon_thu_muc_anh_nen(self):
        folder = filedialog.askdirectory()
        if folder:
            self.thu_muc_anh_nen = folder
            count = len(self.lay_danh_sach_anh(folder))
            self.lbl_anh_nen.config(text=f"Đã chọn: {count} ảnh nền", fg="green")

    def chon_logo(self):
        file = filedialog.askopenfilename(filetypes=[("Ảnh PNG", "*.png")])
        if file:
            self.duong_dan_logo = file
            self.lbl_logo.config(text=os.path.basename(file), fg="green")

    def chon_thu_muc_luu(self):
        folder = filedialog.askdirectory()
        if folder:
            self.thu_muc_luu = folder
            self.lbl_luu.config(text=folder, fg="green")

    def lay_danh_sach_anh(self, folder):
        exts = (".jpg", ".jpeg", ".png", ".webp")
        files = []
        if not folder:
            return files
        for root_dir, _, filenames in os.walk(folder):
            for fn in filenames:
                if fn.lower().endswith(exts):
                    files.append(os.path.join(root_dir, fn))
        return sorted(files)

    def lay_danh_sach_tieu_de(self):
        raw = self.o_tieu_de.get("1.0", tk.END).strip()
        return [line.strip() for line in raw.splitlines() if line.strip()]

    def lam_sach_ten_file(self, name):
        name = re.sub(r'[<>:"/\\|?*]', "_", name)
        name = re.sub(r"\s+", " ", name).strip()
        return name[:110]

    def tao_hook_khong_ai(self, title):
        stop_words = {"the", "a", "an", "and", "or", "to", "of", "in", "on", "for", "with", "your", "you", "this", "that", "is", "are", "was", "were", "will", "from", "as", "by", "at", "be", "it", "if", "before"}
        title_clean = re.sub(r"[^a-zA-Z0-9\s]", " ", title)
        words = [w.upper() for w in title_clean.split() if w.lower() not in stop_words]
        important = ["GOD", "JESUS", "ARCHANGEL", "MICHAEL", "PRAYER", "MIRACLE", "CHOSEN", "BLESSING", "MESSAGE", "TODAY", "NOW", "HEALING", "ANGEL", "DIVINE", "FAITH", "TIRED", "SLEEP", "PEACE"]
        priority = []
        for key in important:
            if key in words and key not in priority:
                priority.append(key)
        for w in words:
            if w not in priority:
                priority.append(w)
        hook = " ".join(priority[:4])
        if len(hook) < 6:
            hook = title.upper()[:28]
        if len(hook) > 28:
            hook = " ".join(priority[:3])
        return hook.strip()

    def goi_groq_tao_title_hook(self, api_key, title):
        chu_de = self.bien_chu_de.get()
        prompt = f"""
You are a YouTube SEO title expert and thumbnail hook copywriter.

Original video title:
{title}

Channel niche:
{chu_de}

Task:
Rewrite the title into a better English YouTube title and create a short thumbnail hook.

Rules:
- Return JSON only.
- The rewritten title must be natural American English.
- The thumbnail hook must be 2 to 5 words.
- The thumbnail hook must be emotional, clickable, and suitable for a YouTube thumbnail.
- For Christian prayer, God Says, Jesus Messages, Archangel Michael, Divine Guidance:
  keep a respectful, hopeful, faithful tone.
- Avoid fear-based manipulation.
- Avoid extreme claims.

JSON schema:
{{
  "new_title": "rewritten title",
  "thumbnail_hook": "short hook"
}}
"""
        headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
        payload = {
            "model": self.bien_model.get(),
            "messages": [
                {"role": "system", "content": "You write viral but respectful YouTube titles and thumbnail hooks. Return valid JSON only."},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.85,
            "max_tokens": 600
        }
        r = requests.post("https://api.groq.com/openai/v1/chat/completions", headers=headers, json=payload, timeout=60)
        if r.status_code != 200:
            raise Exception(f"Lỗi GROQ API: {r.status_code} - {r.text}")
        content = r.json()["choices"][0]["message"]["content"].strip()
        content = content.replace("```json", "").replace("```", "").strip()
        return json.loads(content)

    def lay_style(self):
        styles = {
            "God Says Gold": {"text_fill": (255, 230, 65), "stroke": (0, 0, 0), "box": (0, 0, 0, 180), "overlay": (0, 0, 0, 75), "accent": (255, 210, 50)},
            "Jesus Light": {"text_fill": (255, 255, 255), "stroke": (80, 55, 20), "box": (70, 45, 15, 150), "overlay": (255, 230, 180, 35), "accent": (255, 215, 120)},
            "Archangel Blue": {"text_fill": (210, 235, 255), "stroke": (0, 20, 70), "box": (0, 15, 60, 170), "overlay": (0, 30, 100, 65), "accent": (80, 180, 255)},
            "Prayer Peace": {"text_fill": (255, 255, 255), "stroke": (20, 55, 45), "box": (10, 65, 55, 150), "overlay": (0, 60, 50, 45), "accent": (170, 255, 220)},
            "Dark Mystery": {"text_fill": (255, 255, 255), "stroke": (0, 0, 0), "box": (0, 0, 0, 190), "overlay": (0, 0, 0, 110), "accent": (255, 60, 60)},
            "Clean White": {"text_fill": (255, 255, 255), "stroke": (0, 0, 0), "box": (0, 0, 0, 130), "overlay": (0, 0, 0, 50), "accent": (255, 255, 255)}
        }
        return styles.get(self.bien_template.get(), styles["God Says Gold"]).copy()

    def lay_font(self, size):
        fonts = ["C:/Windows/Fonts/impact.ttf", "C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/arial.ttf"]
        for fp in fonts:
            if os.path.exists(fp):
                return ImageFont.truetype(fp, size)
        return ImageFont.load_default()

    def chuan_bi_anh_nen(self, bg_path, variant_index):
        img = Image.open(bg_path).convert("RGB")
        w, h = img.size
        target_ratio = 1280 / 720
        current_ratio = w / h
        if current_ratio > target_ratio:
            new_w = int(h * target_ratio)
            max_left = max(0, w - new_w)
            left = int((max_left / 2) + (variant_index - 1) * min(40, max_left / 10))
            left = max(0, min(left, max_left))
            img = img.crop((left, 0, left + new_w, h))
        else:
            new_h = int(w / target_ratio)
            max_top = max(0, h - new_h)
            top = int((max_top / 2) + (variant_index - 1) * min(30, max_top / 10))
            top = max(0, min(top, max_top))
            img = img.crop((0, top, w, top + new_h))
        img = img.resize((1280, 720), Image.LANCZOS)
        if variant_index == 2:
            img = img.filter(ImageFilter.GaussianBlur(0.5))
        elif variant_index == 3:
            img = img.filter(ImageFilter.SHARPEN)
        return img

    def phu_mau_overlay(self, img, style):
        overlay = Image.new("RGBA", img.size, style["overlay"])
        base = img.convert("RGBA")
        base.alpha_composite(overlay)
        return base

    def tinh_vi_tri_hop_chu_theo_kich_thuoc(self, box_w, box_h):
        pos = self.bien_vi_tri_chu.get()
        if pos == "Góc trái dưới":
            return 55, 720 - box_h - 70
        if pos == "Góc phải dưới":
            return 1280 - box_w - 55, 720 - box_h - 70
        if pos == "Giữa ảnh":
            return (1280 - box_w) // 2, (720 - box_h) // 2
        return 45, 720 - box_h - 55

    def do_sang_vung_anh(self, img, box_x, box_y, box_w, box_h):
        rgb = img.convert("RGB")
        crop = rgb.crop((box_x, box_y, min(1280, box_x + box_w), min(720, box_y + box_h))).convert("L")
        stat = ImageStat.Stat(crop)
        return stat.mean[0]

    def cap_nhat_mau_chu_thong_minh(self, img, style, box_x, box_y, box_w, box_h):
        if not self.bien_mau_chu_thong_minh.get():
            return style

        do_sang = self.do_sang_vung_anh(img, box_x, box_y, box_w, box_h)

        if do_sang >= 185:
            style["text_fill"] = (10, 10, 10)
            style["stroke"] = (255, 235, 120)
            style["box"] = (255, 255, 255, 170)
            style["accent"] = (255, 190, 30)
        elif do_sang >= 125:
            style["text_fill"] = (255, 230, 65)
            style["stroke"] = (0, 0, 0)
            style["box"] = (0, 0, 0, 165)
            style["accent"] = (255, 210, 50)
        else:
            style["text_fill"] = (255, 255, 255)
            style["stroke"] = (0, 0, 0)
            style["box"] = (0, 0, 0, 170)
            style["accent"] = (255, 210, 50)

        return style

    def ve_chu_thumbnail(self, img, text, style):
        draw = ImageDraw.Draw(img)
        text = text.upper().strip()
        wrapped = textwrap.wrap(text, width=13)

        font_size = 96 if len(text) <= 18 else 82
        font = self.lay_font(font_size)

        max_width = 0
        line_heights = []
        for line in wrapped:
            bbox = draw.textbbox((0, 0), line, font=font, stroke_width=5)
            w = bbox[2] - bbox[0]
            h = bbox[3] - bbox[1]
            max_width = max(max_width, w)
            line_heights.append(h)

        total_height = sum(line_heights) + (len(wrapped) - 1) * 14
        padding_x = 35
        padding_y = 28

        box_w = min(1190, max_width + padding_x * 2)
        box_h = total_height + padding_y * 2

        if self.bien_vi_tri_chu.get() == "Dưới toàn chiều ngang":
            box_w = 1190

        box_x, box_y = self.tinh_vi_tri_hop_chu_theo_kich_thuoc(box_w, box_h)
        style = self.cap_nhat_mau_chu_thong_minh(img, style, box_x, box_y, box_w, box_h)

        hop = Image.new("RGBA", (box_w, box_h), style["box"])
        img.alpha_composite(hop, (box_x, box_y))

        draw.rounded_rectangle([box_x, box_y - 14, box_x + box_w, box_y - 6], radius=4, fill=style["accent"])

        y = box_y + padding_y - 8
        for line in wrapped:
            bbox = draw.textbbox((0, 0), line, font=font, stroke_width=5)
            line_w = bbox[2] - bbox[0]

            if self.bien_vi_tri_chu.get() in ["Giữa ảnh", "Dưới toàn chiều ngang"]:
                x = box_x + (box_w - line_w) // 2
            else:
                x = box_x + padding_x

            draw.text((x, y), line, font=font, fill=style["text_fill"], stroke_width=5, stroke_fill=style["stroke"])
            y += font_size + 8

        return img

    def gan_logo(self, img):
        if not self.duong_dan_logo or not self.bien_gan_logo.get():
            return img
        try:
            logo = Image.open(self.duong_dan_logo).convert("RGBA")
            logo.thumbnail((120, 120), Image.LANCZOS)
            x = 1280 - logo.width - 35
            y = 35
            img.alpha_composite(logo, (x, y))
        except Exception as e:
            self.ghi_log(f"Lỗi logo: {e}")
        return img

    def tao_thumbnail(self, hook, bg_path, output_path, variant_index=1):
        style = self.lay_style()
        img = self.chuan_bi_anh_nen(bg_path, variant_index)
        img = self.phu_mau_overlay(img, style)
        img = self.ve_chu_thumbnail(img, hook, style)
        img = self.gan_logo(img)
        img = img.convert("RGB")
        img.save(output_path, quality=95)
        return img

    def chon_anh_nen(self, images, total_needed):
        if not images:
            return []
        if self.bien_random_anh.get():
            result = []
            while len(result) < total_needed:
                temp = images[:]
                random.shuffle(temp)
                result.extend(temp)
            return result[:total_needed]
        result = []
        while len(result) < total_needed:
            result.extend(images)
        return result[:total_needed]

    def xu_ly_title_hook(self, title):
        api_key = self.o_api.get().strip()
        if self.bien_dung_groq.get():
            if not api_key:
                raise Exception("Bạn đã bật GROQ nhưng chưa nhập API KEY.")
            data = self.goi_groq_tao_title_hook(api_key, title)
            new_title = data.get("new_title", title).strip()
            hook = data.get("thumbnail_hook", "").strip()
            if not hook:
                hook = self.tao_hook_khong_ai(new_title)
            return new_title, hook

        manual = self.o_hook_thu_cong.get().strip()
        if manual:
            return title, manual
        return title, self.tao_hook_khong_ai(title)

    def xem_thu_anh_dau_tien(self):
        titles = self.lay_danh_sach_tieu_de()
        images = self.lay_danh_sach_anh(self.thu_muc_anh_nen) if self.thu_muc_anh_nen else []
        if not titles:
            messagebox.showerror("Lỗi", "Vui lòng nhập ít nhất 1 tiêu đề.")
            return
        if not images:
            messagebox.showerror("Lỗi", "Vui lòng chọn thư mục ảnh nền hoặc áp dụng template.")
            return
        try:
            new_title, hook = self.xu_ly_title_hook(titles[0])
            preview_path = os.path.join(self.thu_muc_luu, "_preview_temp.jpg")
            img = self.tao_thumbnail(hook, images[0], preview_path, 1)
            preview = img.resize((640, 360), Image.LANCZOS)
            self.anh_preview = ImageTk.PhotoImage(preview)
            self.lbl_preview.config(image=self.anh_preview, text="")
            self.ghi_log(f"Preview hook: {hook}")
            self.ghi_log(f"Tiêu đề mới: {new_title}")
        except Exception as e:
            messagebox.showerror("Lỗi preview", str(e))

    def luu_cai_dat(self):
        data = {
            "thu_muc_template_tong": self.thu_muc_template_tong,
            "template_folder": self.bien_template_folder.get(),
            "thu_muc_anh_nen": self.thu_muc_anh_nen,
            "duong_dan_logo": self.duong_dan_logo,
            "thu_muc_luu": self.thu_muc_luu,
            "model": self.bien_model.get(),
            "chu_de": self.bien_chu_de.get(),
            "template": self.bien_template.get(),
            "vi_tri_chu": self.bien_vi_tri_chu.get(),
            "so_phien_ban": self.bien_so_phien_ban.get(),
            "dung_groq": self.bien_dung_groq.get(),
            "random_anh": self.bien_random_anh.get(),
            "gan_logo": self.bien_gan_logo.get(),
            "luu_tieu_de_moi": self.bien_luu_tieu_de_moi.get(),
            "mau_chu_thong_minh": self.bien_mau_chu_thong_minh.get(),
            "hook_thu_cong": self.o_hook_thu_cong.get().strip()
        }
        with open(self.duong_dan_preset, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        messagebox.showinfo("Đã lưu", "Đã lưu cài đặt thành công.")

    def tai_cai_dat(self, silent=False):
        if not os.path.exists(self.duong_dan_preset):
            return
        try:
            with open(self.duong_dan_preset, "r", encoding="utf-8") as f:
                data = json.load(f)

            self.thu_muc_template_tong = data.get("thu_muc_template_tong", "")
            self.thu_muc_anh_nen = data.get("thu_muc_anh_nen", "")
            self.duong_dan_logo = data.get("duong_dan_logo", "")
            self.thu_muc_luu = data.get("thu_muc_luu", self.thu_muc_luu)

            if self.thu_muc_template_tong:
                self.lbl_template_tong.config(text=f"Đã chọn template tổng: {self.thu_muc_template_tong}", fg="green")
                self.cap_nhat_danh_sach_template()
                old_template = data.get("template_folder", "")
                if old_template in self.danh_sach_template:
                    self.bien_template_folder.set(old_template)

            if self.thu_muc_anh_nen:
                count = len(self.lay_danh_sach_anh(self.thu_muc_anh_nen))
                self.lbl_anh_nen.config(text=f"Đã chọn: {count} ảnh nền", fg="green")

            if self.duong_dan_logo:
                self.lbl_logo.config(text=os.path.basename(self.duong_dan_logo), fg="green")

            self.lbl_luu.config(text=self.thu_muc_luu, fg="green")
            self.bien_model.set(data.get("model", "llama-3.1-8b-instant"))
            self.bien_chu_de.set(data.get("chu_de", "God Says"))
            self.bien_template.set(data.get("template", "God Says Gold"))
            self.bien_vi_tri_chu.set(data.get("vi_tri_chu", "Góc trái dưới"))
            self.bien_so_phien_ban.set(data.get("so_phien_ban", "1"))
            self.bien_dung_groq.set(data.get("dung_groq", True))
            self.bien_random_anh.set(data.get("random_anh", True))
            self.bien_gan_logo.set(data.get("gan_logo", True))
            self.bien_luu_tieu_de_moi.set(data.get("luu_tieu_de_moi", True))
            self.bien_mau_chu_thong_minh.set(data.get("mau_chu_thong_minh", True))

            self.o_hook_thu_cong.delete(0, tk.END)
            self.o_hook_thu_cong.insert(0, data.get("hook_thu_cong", ""))

            if not silent:
                messagebox.showinfo("Đã tải", "Đã tải cài đặt thành công.")
        except Exception as e:
            if not silent:
                messagebox.showerror("Lỗi cài đặt", str(e))

    def bat_dau_luong_tao(self):
        thread = threading.Thread(target=self.tao_hang_loat)
        thread.daemon = True
        thread.start()

    def tao_hang_loat(self):
        titles = self.lay_danh_sach_tieu_de()
        images = self.lay_danh_sach_anh(self.thu_muc_anh_nen) if self.thu_muc_anh_nen else []
        if not titles:
            messagebox.showerror("Lỗi", "Vui lòng nhập ít nhất 1 tiêu đề.")
            return
        if not images:
            messagebox.showerror("Lỗi", "Vui lòng chọn thư mục ảnh nền hoặc áp dụng template.")
            return
        try:
            variants = int(self.bien_so_phien_ban.get())
        except Exception:
            variants = 1

        total = len(titles) * variants
        chosen_bgs = self.chon_anh_nen(images, total)
        self.root.after(0, lambda: self.nut_tao.config(state="disabled", text="⚡ ĐANG TẠO THUMBNAIL..."))

        try:
            os.makedirs(self.thu_muc_luu, exist_ok=True)
            file_titles_path = os.path.join(self.thu_muc_luu, "tieu_de_moi_do_ai_viet.txt")
            file_hooks_path = os.path.join(self.thu_muc_luu, "hook_thumbnail.txt")

            if os.path.exists(file_titles_path):
                os.remove(file_titles_path)
            if os.path.exists(file_hooks_path):
                os.remove(file_hooks_path)

            self.ghi_log("Bắt đầu tạo thumbnail hàng loạt...")
            index = 0

            for title_i, title in enumerate(titles, start=1):
                self.ghi_log(f"Đang xử lý tiêu đề {title_i}/{len(titles)}...")
                new_title, hook = self.xu_ly_title_hook(title)

                if self.bien_luu_tieu_de_moi.get():
                    with open(file_titles_path, "a", encoding="utf-8") as f:
                        f.write(f"{title_i}. {new_title}\n")

                with open(file_hooks_path, "a", encoding="utf-8") as f:
                    f.write(f"{title_i}. {hook}\n")

                for variant in range(1, variants + 1):
                    bg_path = chosen_bgs[index]
                    safe_title = self.lam_sach_ten_file(new_title)
                    filename = f"{title_i:03d}_{safe_title}_v{variant}.jpg"
                    output_path = os.path.join(self.thu_muc_luu, filename)
                    self.tao_thumbnail(hook, bg_path, output_path, variant)
                    self.ghi_log(f"✅ Đã tạo: {filename}")
                    index += 1

            messagebox.showinfo("Thành công", f"Đã tạo xong {total} thumbnail.\nLưu tại:\n{self.thu_muc_luu}")
            self.ghi_log("Hoàn tất.")
        except Exception as e:
            messagebox.showerror("Lỗi", str(e))
            self.ghi_log(f"❌ Lỗi: {e}")
        finally:
            self.root.after(0, lambda: self.nut_tao.config(state="normal", text="🚀 TẠO THUMBNAIL HÀNG LOẠT"))


if __name__ == "__main__":
    root = tk.Tk()
    app = TSTThumbnailMakerProAI(root)
    root.mainloop()
