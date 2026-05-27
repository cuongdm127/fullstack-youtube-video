import os
import requests
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import threading
import time
import json
import re
import random
import shutil
import html
from urllib.parse import urlparse

CONFIG_FILE = "config.json"

class YoolaDownloader:
    def __init__(self, root):
        self.root = root
        self.root.title("Yoola Download - PHIÊN BẢN PIXABAY NÂNG CẤP")
        self.root.geometry("800x880")

        # Pixabay Variables
        self.pixabay_api_key = tk.StringVar()
        self.download_path = tk.StringVar(value=os.getcwd())
        self.orientation = tk.StringVar(value="Tất cả")
        self.media_type = tk.StringVar(value="Ảnh")
        self.min_width = tk.IntVar(value=0)
        self.min_height = tk.IntVar(value=0)
        self.num_images = tk.IntVar(value=20)
        
        # Mixer Variables
        self.mix_source_path = tk.StringVar(value=os.getcwd())
        self.mix_output_path = tk.StringVar(value=os.getcwd())
        self.num_folders_to_create = tk.IntVar(value=100)
        self.imgs_per_folder_min = tk.IntVar(value=5)
        self.imgs_per_folder_max = tk.IntVar(value=10)

        # Maps
        self.orient_map_vn_en = {"Tất cả": "all", "Ảnh ngang": "horizontal", "Ảnh dọc": "vertical"}
        self.orient_map_en_vn = {v: k for k, v in self.orient_map_vn_en.items()}

        self.load_config()
        self.create_widgets()

    def load_config(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, 'r', encoding="utf-8") as f:
                    config = json.load(f)
                    self.pixabay_api_key.set(config.get("pixabay_api_key", ""))
                    self.download_path.set(config.get("download_path", os.getcwd()))
                    
                    en_orient = config.get("orientation", "all")
                    self.orientation.set(self.orient_map_en_vn.get(en_orient, "Tất cả"))
                    
                    self.media_type.set(config.get("media_type", "Ảnh"))
                    self.min_width.set(config.get("min_width", 0))
                    self.min_height.set(config.get("min_height", 0))
                    self.num_images.set(config.get("num_images", 20))
                    self.mix_source_path.set(config.get("mix_source", os.getcwd()))
                    self.mix_output_path.set(config.get("mix_output", os.getcwd()))
            except:
                pass

    def save_config(self):
        config = {
            "pixabay_api_key": self.pixabay_api_key.get(),
            "download_path": self.download_path.get(),
            "orientation": self.orient_map_vn_en.get(self.orient_combo.get(), "all"),
            "media_type": self.media_combo.get(),
            "min_width": self.min_width.get(),
            "min_height": self.min_height.get(),
            "num_images": self.num_images.get(),
            "mix_source": self.mix_source_path.get(),
            "mix_output": self.mix_output_path.get()
        }
        with open(CONFIG_FILE, 'w', encoding="utf-8") as f:
            json.dump(config, f, ensure_ascii=False, indent=2)

    def create_widgets(self):
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)

        # Tab 1: Downloader
        self.tab_download = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_download, text=" Tải Media Pixabay ")
        self.setup_download_tab()

        # Tab 2: Mixer
        self.tab_mix = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_mix, text=" Trộn & Nhân Bản ")
        self.setup_mix_tab()

        # Shared Logs
        log_frame = tk.LabelFrame(self.root, text="Nhật Ký Hệ Thống", font=('Arial', 10, 'bold'))
        log_frame.pack(fill='both', expand=False, padx=15, pady=5)
        log_scroll = tk.Scrollbar(log_frame)
        log_scroll.pack(side='right', fill='y')
        self.log_widget = tk.Text(log_frame, height=10, bg="#f0f0f0", yscrollcommand=log_scroll.set)
        self.log_widget.pack(fill='both', expand=True, padx=5, pady=5)
        log_scroll.config(command=self.log_widget.yview)

    def setup_download_tab(self):
        padding = {'padx': 15, 'pady': 5}
        
        # API Frame
        api_frame = tk.LabelFrame(self.tab_download, text="Cài Đặt API")
        api_frame.pack(fill='x', **padding)
        tk.Label(api_frame, text="Pixabay API Key:").grid(row=0, column=0, sticky='w')
        tk.Entry(api_frame, textvariable=self.pixabay_api_key, width=65).grid(row=0, column=1, padx=5)

        # Settings
        set_frame = tk.LabelFrame(self.tab_download, text="Cấu Hình Tìm Kiếm")
        set_frame.pack(fill='x', **padding)
        
        # Row 0
        tk.Label(set_frame, text="Loại Media:").grid(row=0, column=0, sticky='w')
        self.media_combo = ttk.Combobox(set_frame, textvariable=self.media_type, values=["Ảnh", "Video"], state="readonly", width=10)
        self.media_combo.grid(row=0, column=1, padx=5)

        tk.Label(set_frame, text="Hướng:").grid(row=0, column=2, sticky='w')
        self.orient_combo = ttk.Combobox(set_frame, textvariable=self.orientation, values=list(self.orient_map_vn_en.keys()), state="readonly", width=12)
        self.orient_combo.grid(row=0, column=3, padx=5)

        tk.Label(set_frame, text="Số lượng:").grid(row=0, column=4, sticky='w')
        tk.Entry(set_frame, textvariable=self.num_images, width=5).grid(row=0, column=5, padx=5)

        # Row 1
        tk.Label(set_frame, text="Rộng tối thiểu:").grid(row=1, column=0, sticky='w', pady=5)
        tk.Entry(set_frame, textvariable=self.min_width, width=10).grid(row=1, column=1, padx=5)
        
        tk.Label(set_frame, text="Cao tối thiểu:").grid(row=1, column=2, sticky='w')
        tk.Entry(set_frame, textvariable=self.min_height, width=10).grid(row=1, column=3, padx=5)

        # Row 2
        tk.Label(set_frame, text="Lưu vào:").grid(row=2, column=0, sticky='w')
        tk.Entry(set_frame, textvariable=self.download_path, width=50).grid(row=2, column=1, columnspan=4, pady=5)
        tk.Button(set_frame, text="Chọn Thư Mục", command=lambda: self.browse(self.download_path)).grid(row=2, column=5, padx=5)

        # Queries
        tk.Label(self.tab_download, text="Từ khóa tìm kiếm (Mỗi dòng một từ):").pack(anchor='w', padx=15)
        self.query_text = tk.Text(self.tab_download, height=12)
        self.query_text.pack(fill='both', expand=True, padx=15, pady=5)

        self.btn_download = tk.Button(self.tab_download, text="BẮT ĐẦU TẢI MEDIA PIXABAY", command=self.start_download_thread, bg="#27ae60", fg="white", font=('Arial', 12, 'bold'))
        self.btn_download.pack(fill='x', padx=15, pady=10)
        
        self.progress_dl = ttk.Progressbar(self.tab_download, orient='horizontal', mode='determinate')
        self.progress_dl.pack(fill='x', padx=15, pady=5)

    def setup_mix_tab(self):
        padding = {'padx': 15, 'pady': 10}
        
        instr = "Công cụ giúp trộn ảnh & video ngẫu nhiên để tạo ra hàng nghìn thư mục khác nhau,\nphục vụ việc dựng video hàng loạt một cách nhanh chóng."
        tk.Label(self.tab_mix, text=instr, justify='left', fg="#2980b9").pack(anchor='w', **padding)

        # Source
        src_frame = tk.Frame(self.tab_mix)
        src_frame.pack(fill='x', **padding)
        tk.Label(src_frame, text="Kho nguyên liệu gốc:", width=20, anchor='w').pack(side='left')
        tk.Entry(src_frame, textvariable=self.mix_source_path, width=50).pack(side='left', padx=5)
        tk.Button(src_frame, text="Chọn", command=lambda: self.browse(self.mix_source_path)).pack(side='left')

        # Output
        out_frame = tk.Frame(self.tab_mix)
        out_frame.pack(fill='x', **padding)
        tk.Label(out_frame, text="Thư mục đích:", width=20, anchor='w').pack(side='left')
        tk.Entry(out_frame, textvariable=self.mix_output_path, width=50).pack(side='left', padx=5)
        tk.Button(out_frame, text="Chọn", command=lambda: self.browse(self.mix_output_path)).pack(side='left')

        # Config
        cfg_frame = tk.Frame(self.tab_mix)
        cfg_frame.pack(fill='x', **padding)
        tk.Label(cfg_frame, text="Số thư mục cần tạo:").grid(row=0, column=0, sticky='w')
        tk.Entry(cfg_frame, textvariable=self.num_folders_to_create, width=10).grid(row=0, column=1, padx=5)

        tk.Label(cfg_frame, text="Số lượng file mỗi thư mục: Từ").grid(row=0, column=2, padx=10)
        tk.Entry(cfg_frame, textvariable=self.imgs_per_folder_min, width=5).grid(row=0, column=3)
        tk.Label(cfg_frame, text="đến").grid(row=0, column=4, padx=5)
        tk.Entry(cfg_frame, textvariable=self.imgs_per_folder_max, width=5).grid(row=0, column=5)

        self.btn_mix = tk.Button(self.tab_mix, text="BẮT ĐẦU TRỘN & NHÂN BẢN (ẢNH + VIDEO)", command=self.start_mix_thread, bg="#e67e22", fg="white", font=('Arial', 12, 'bold'), height=2)
        self.btn_mix.pack(fill='x', padx=15, pady=20)
        
        self.progress_mix = ttk.Progressbar(self.tab_mix, orient='horizontal', mode='determinate')
        self.progress_mix.pack(fill='x', padx=15, pady=5)

    def browse(self, var):
        directory = filedialog.askdirectory()
        if directory:
            var.set(directory)

    def log(self, message):
        def _write():
            self.log_widget.insert(tk.END, f"[{time.strftime('%H:%M:%S')}] {message}\n")
            self.log_widget.see(tk.END)
        self.root.after(0, _write)

    # --- Pixabay Downloader Logic ---
    def start_download_thread(self):
        queries = self.query_text.get("1.0", tk.END).strip().split('\n')
        queries = [q.strip() for q in queries if q.strip()]
        api_key = self.pixabay_api_key.get().strip()
        
        if not api_key:
            messagebox.showerror("Lỗi", "Vui lòng nhập Pixabay API Key.")
            return
        if not queries:
            messagebox.showerror("Lỗi", "Bạn chưa nhập từ khóa tìm kiếm.")
            return
            
        self.save_config()
        self.btn_download.config(state='disabled')
        thread = threading.Thread(target=self.run_batch_download, args=(queries, api_key))
        thread.daemon = True
        thread.start()

    def run_batch_download(self, queries, api_key):
        limit = self.num_images.get()
        save_root = self.download_path.get()
        m_type = self.media_combo.get()
        
        session_downloaded_ids = set()

        for query in queries:
            self.log(f"Đang tìm {m_type} Pixabay cho từ khóa: {query}")
            clean_q = re.sub(r'[\\/*?:"<>|]', "", query).strip() or "media"
            query_dir = os.path.join(save_root, clean_q)
            if not os.path.exists(query_dir): os.makedirs(query_dir)

            try:
                hits = self.fetch_pixabay_hits(api_key, query, limit, m_type)
                if not hits:
                    self.log(f"Không tìm thấy {m_type} cho '{query}'.")
                    continue

                self.progress_dl['value'] = 0
                self.progress_dl['maximum'] = len(hits)
                ok_count = 0
                
                existing_files = os.listdir(query_dir)
                
                for i, hit in enumerate(hits):
                    media_id = str(hit.get("id"))
                    
                    # Determine URL based on media type
                    if m_type == "Ảnh":
                        media_url = hit.get("largeImageURL")
                        ext_default = ".jpg"
                    else: # Video
                        videos = hit.get("videos", {})
                        # Try to get highest quality video
                        video_obj = videos.get("large") or videos.get("medium") or videos.get("small")
                        media_url = video_obj.get("url") if video_obj else None
                        ext_default = ".mp4"
                    
                    if not media_url or media_id in session_downloaded_ids:
                        continue
                    
                    is_duplicate = any(media_id in f for f in existing_files)
                    if is_duplicate:
                        self.log(f"Bỏ qua trùng: {media_id}")
                        self.progress_dl['value'] = i + 1
                        continue

                    try:
                        if self.download_media(media_url, query_dir, clean_q, media_id, ext_default):
                            ok_count += 1
                            session_downloaded_ids.add(media_id)
                            self.log(f"[{clean_q}] Đã tải {m_type}: {media_id}")
                    except Exception as e:
                        self.log(f"Lỗi tải {media_id}: {e}")
                    
                    self.progress_dl['value'] = i + 1
                    self.root.update_idletasks()
            except Exception as e:
                self.log(f"Lỗi hệ thống khi xử lý '{query}': {e}")
            
        self.log(f"Hoàn thành! Tổng cộng tải mới {len(session_downloaded_ids)} {m_type}.")
        messagebox.showinfo("Thành công", f"Đã xử lý xong. Tải mới {len(session_downloaded_ids)} file.")
        self.root.after(0, lambda: self.btn_download.config(state='normal'))

    def fetch_pixabay_hits(self, api_key, query, limit, m_type):
        all_hits = []
        page = 1
        per_page = min(limit, 200)
        
        orient = self.orient_map_vn_en.get(self.orient_combo.get(), "all")
        m_width = self.min_width.get()
        m_height = self.min_height.get()

        # Switch endpoint based on type
        base_url = "https://pixabay.com/api/"
        if m_type == "Video":
            base_url = "https://pixabay.com/api/videos/"

        while len(all_hits) < limit:
            params = {
                "key": api_key, "q": query,
                "orientation": orient, "min_width": m_width, "min_height": m_height,
                "per_page": per_page, "page": page, "safesearch": "true"
            }
            if m_type == "Ảnh":
                params["image_type"] = "photo" # Default for reup

            try:
                resp = requests.get(base_url, params=params, timeout=20)
                if resp.status_code != 200:
                    self.log(f"Lỗi API ({resp.status_code})")
                    break
                data = resp.json()
                hits = data.get("hits", [])
                if not hits: break
                all_hits.extend(hits)
                if len(hits) < per_page or len(all_hits) >= limit: break
                page += 1
                time.sleep(0.1)
            except: break
        return all_hits[:limit]

    def download_media(self, url, save_dir, name, media_id, ext_default):
        try:
            resp = requests.get(url, timeout=30, stream=True)
            if resp.status_code == 200:
                ext = ext_default
                path = urlparse(url).path.lower()
                for e in (".png", ".webp", ".gif", ".bmp", ".mp4", ".mov"):
                    if path.endswith(e): ext = e; break
                
                file_path = os.path.join(save_dir, f"{name}_{media_id}{ext}")
                with open(file_path, "wb") as f:
                    for chunk in resp.iter_content(8192): f.write(chunk)
                return True
        except: pass
        return False

    # --- Mixer Logic ---
    def start_mix_thread(self):
        src, out = self.mix_source_path.get(), self.mix_output_path.get()
        if not os.path.exists(src):
            messagebox.showerror("Lỗi", "Thư mục gốc không tồn tại!")
            return
        self.save_config()
        self.btn_mix.config(state='disabled')
        thread = threading.Thread(target=self.run_mixer)
        thread.daemon = True
        thread.start()

    def run_mixer(self):
        src, out = self.mix_source_path.get(), self.mix_output_path.get()
        num_folders = self.num_folders_to_create.get()
        min_img, max_img = self.imgs_per_folder_min.get(), self.imgs_per_folder_max.get()

        all_files = []
        for root_dir, dirs, files in os.walk(src):
            for file in files:
                if file.lower().endswith(('.png', '.jpg', '.jpeg', '.webp', '.bmp', '.mp4', '.mov')):
                    all_files.append(os.path.join(root_dir, file))

        if not all_files:
            self.log("Lỗi: Không tìm thấy file media nào trong thư mục gốc!")
            self.root.after(0, lambda: self.btn_mix.config(state='normal'))
            return

        self.log(f"Tìm thấy {len(all_files)} file gốc. Bắt đầu tạo {num_folders} thư mục...")
        self.progress_mix['value'] = 0
        self.progress_mix['maximum'] = num_folders

        for i in range(num_folders):
            folder_name = f"reup_set_{i+1}_{int(time.time())}"
            target_dir = os.path.join(out, folder_name)
            if not os.path.exists(target_dir): os.makedirs(target_dir)

            count = random.randint(min_img, max_img)
            k = min(count, len(all_files))
            selected_files = random.sample(all_files, k)

            for j, f_path in enumerate(selected_files):
                ext = os.path.splitext(f_path)[1]
                target_f_path = os.path.join(target_dir, f"media_{j+1}{ext}")
                try:
                    shutil.copy2(f_path, target_f_path)
                except Exception as e:
                    self.log(f"Lỗi copy: {e}")

            self.progress_mix['value'] = i + 1
            if (i + 1) % 10 == 0:
                self.log(f"Đã tạo {i+1}/{num_folders} thư mục.")
            self.root.update_idletasks()

        self.log(f"Hoàn thành! Đã tạo {num_folders} thư mục tại {out}")
        messagebox.showinfo("Thành công", f"Đã nhân bản xong {num_folders} thư mục media!")
        self.root.after(0, lambda: self.btn_mix.config(state='normal'))

if __name__ == "__main__":
    root = tk.Tk()
    app = YoolaDownloader(root)
    root.mainloop()
