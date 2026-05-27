import os
import re
import json
import requests
import textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageStat

class Processor:
    def __init__(self, groq_api_key=None, model="llama-3.1-8b-instant"):
        self.api_key = groq_api_key
        self.model = model
        self.styles = {
            "God Says Gold": {"text_fill": (255, 230, 65), "stroke": (0, 0, 0), "box": (0, 0, 0, 180), "overlay": (0, 0, 0, 75), "accent": (255, 210, 50)},
            "Jesus Light": {"text_fill": (255, 255, 255), "stroke": (80, 55, 20), "box": (70, 45, 15, 150), "overlay": (255, 230, 180, 35), "accent": (255, 215, 120)},
            "Archangel Blue": {"text_fill": (210, 235, 255), "stroke": (0, 20, 70), "box": (0, 15, 60, 170), "overlay": (0, 30, 100, 65), "accent": (80, 180, 255)},
        }

    def generate_metadata(self, original_title, niche="God Says"):
        """
        Sử dụng Groq AI để tạo bộ SEO Metadata đầy đủ.
        """
        if not self.api_key:
            return {
                "title": original_title,
                "description": f"Content about {original_title}",
                "tags": niche,
                "hook": original_title[:25]
            }

        prompt = f"""
        You are a YouTube SEO expert. 
        Topic: {original_title}
        Niche: {niche}
        
        Task:
        1. Rewrite into a viral Title.
        2. Create a 2-5 word emotional Thumbnail Hook.
        3. Write a compelling Description (include keywords/hashtags).
        4. Generate relevant SEO Tags (comma-separated).
        5. Provide a simple 2-3 word "visual_query" for finding background images on Pixabay (e.g., "starry sky", "calm forest", "jesus praying").
        
        Return JSON only:
        {{
          "title": "...",
          "hook": "...",
          "description": "...",
          "tags": "...",
          "visual_query": "..."
        }}
        """
        
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.8
        }
        
        try:
            r = requests.post("https://api.groq.com/openai/v1/chat/completions", headers=headers, json=payload, timeout=30)
            res = r.json()["choices"][0]["message"]["content"]
            # Clean JSON if AI returns markdown blocks
            res = res.replace("```json", "").replace("```", "").strip()
            return json.loads(res)
        except Exception as e:
            print(f"AI Error: {e}")
            return None

    def create_thumbnail(self, hook, bg_path, output_path, logo_path=None, style_name="God Says Gold"):
        """
        Thiết kế Thumbnail chuyên nghiệp với logic Smart Color.
        """
        style = self.styles.get(style_name, self.styles["God Says Gold"]).copy()
        
        # 1. Prepare Background
        img = Image.open(bg_path).convert("RGBA")
        img = img.resize((1280, 720), Image.LANCZOS)
        
        # 2. Overlay
        overlay = Image.new("RGBA", img.size, style["overlay"])
        img.alpha_composite(overlay)
        
        # 3. Draw Text
        draw = ImageDraw.Draw(img)
        text = hook.upper()
        wrapped = textwrap.wrap(text, width=15)
        
        # Font (Cần đảm bảo đường dẫn font đúng trên Windows)
        try:
            font = ImageFont.truetype("C:/Windows/Fonts/impact.ttf", 100)
        except:
            font = ImageFont.load_default()

        # Logic vị trí và vẽ (rút gọn từ bản gốc)
        y_text = 450
        for line in wrapped:
            bbox = draw.textbbox((0, 0), line, font=font)
            w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
            # Vẽ hộp nền chữ
            draw.rectangle([50, y_text, 50 + w + 20, y_text + h + 20], fill=style["box"])
            # Vẽ chữ
            draw.text((60, y_text), line, font=font, fill=style["text_fill"], stroke_width=4, stroke_fill=style["stroke"])
            y_text += h + 30

        # 4. Add Logo
        if logo_path and os.path.exists(logo_path):
            logo = Image.open(logo_path).convert("RGBA")
            logo.thumbnail((150, 150))
            img.alpha_composite(logo, (1280 - logo.width - 30, 30))

        img.convert("RGB").save(output_path, quality=95)
        return output_path
