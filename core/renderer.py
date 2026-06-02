import os
import subprocess
import math
import tempfile
import shutil
import random

class Renderer:
    def __init__(self, ffmpeg_path="ffmpeg.exe", ffprobe_path="ffprobe.exe"):
        self.ffmpeg = os.path.abspath(ffmpeg_path)
        self.ffprobe = os.path.abspath(ffprobe_path)

    def get_audio_duration(self, audio_file):
        cmd = [
            self.ffprobe, "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", audio_file
        ]
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        return float(result.stdout.strip())

    def render_video(self, audio_path, image_folder, output_path, logo_path=None, version_seed=None):
        """
        Dựng video slideshow từ Audio và thư mục ảnh.
        version_seed: Nếu được cung cấp, sẽ đảo thứ tự ảnh và thay đổi màu nhẹ để tạo MD5 khác.
        """
        temp_dir = tempfile.mkdtemp()
        try:
            duration = self.get_audio_duration(audio_path)
            images = [os.path.join(image_folder, f) for f in os.listdir(image_folder) if f.lower().endswith(('.jpg', '.png'))]
            
            if not images:
                raise Exception("No images found in folder")

            # --- Logic UNIQUE MD5 ---
            if version_seed is not None:
                random.seed(version_seed)
                random.shuffle(images)
                # Tạo một giá trị gamma ngẫu nhiên cực nhỏ (0.995 đến 1.005)
                gamma = 1.0 + (random.random() - 0.5) * 0.01
                vf_gamma = f",eq=gamma={gamma:.3f}"
            else:
                vf_gamma = ""

            # 1. Tạo danh sách concat
            img_duration = 5 
            num_loops = math.ceil(duration / img_duration)
            
            concat_file = os.path.join(temp_dir, "input.txt")
            with open(concat_file, "w", encoding="utf-8") as f:
                for i in range(num_loops):
                    img = images[i % len(images)]
                    abs_path = os.path.abspath(img).replace("\\", "/")
                    f.write(f"file '{abs_path}'\n")
                    f.write(f"duration {img_duration}\n")

            # 2. Render final
            # Filter: scale, pad, và gamma (nếu có)
            vf = f"scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2,setsar=1{vf_gamma}"
            
            cmd = [
                self.ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", concat_file,
                "-i", audio_path, 
                "-vf", vf,
                "-c:v", "libx264", "-pix_fmt", "yuv420p",
                "-preset", "ultrafast", "-c:a", "aac", "-shortest", output_path
            ]
            
            subprocess.run(cmd, check=True)
            return output_path
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)
