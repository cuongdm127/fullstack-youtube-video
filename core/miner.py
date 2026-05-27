import os
import requests
import time
import re
from urllib.parse import urlparse

class Miner:
    def __init__(self, api_key, download_dir="temp_assets"):
        self.api_key = api_key
        self.download_dir = download_dir
        if not os.path.exists(self.download_dir):
            os.makedirs(self.download_dir)

    def fetch_images(self, query, limit=30, orientation="horizontal"):
        """
        Tìm kiếm ảnh trên Pixabay.
        """
        base_url = "https://pixabay.com/api/"
        params = {
            "key": self.api_key,
            "q": query,
            "image_type": "photo",
            "orientation": orientation,
            "per_page": limit,
            "safesearch": "true"
        }
        
        try:
            resp = requests.get(base_url, params=params, timeout=20)
            if resp.status_code == 200:
                return resp.json().get("hits", [])
            return []
        except Exception as e:
            print(f"Pixabay API Error: {e}")
            return []

    def download_images(self, hits, folder_name):
        """
        Tải danh sách ảnh về thư mục cụ thể.
        """
        save_path = os.path.join(self.download_dir, re.sub(r'[\\/*?:"<>|]', "", folder_name))
        if not os.path.exists(save_path):
            os.makedirs(save_path)
            
        downloaded_files = []
        for i, hit in enumerate(hits):
            url = hit.get("largeImageURL")
            if not url: continue
            
            try:
                ext = os.path.splitext(urlparse(url).path)[1] or ".jpg"
                file_name = f"bg_{i+1}{ext}"
                full_file_path = os.path.join(save_path, file_name)
                
                resp = requests.get(url, timeout=30, stream=True)
                if resp.status_code == 200:
                    with open(full_file_path, "wb") as f:
                        for chunk in resp.iter_content(8192):
                            f.write(chunk)
                    downloaded_files.append(full_file_path)
            except Exception as e:
                print(f"Failed to download {url}: {e}")
                
        return save_path, downloaded_files
