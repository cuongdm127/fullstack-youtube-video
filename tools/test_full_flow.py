import json
import os
import shutil
from core.harvester import Harvester
from core.processor import Processor
from core.renderer import Renderer
from core.database import Database
from core.miner import Miner

def test_full_flow():
    # 1. Load Config
    with open("config.json", "r", encoding="utf-8") as f:
        config = json.load(f)

    # Kiểm tra FFmpeg
    if not os.path.exists(config["ffmpeg_path"]):
        print(f"❌ CẢNH BÁO: Không tìm thấy {config['ffmpeg_path']} trong thư mục gốc.")
        print("Vui lòng đảm bảo ffmpeg.exe và ffprobe.exe đã được đặt trong thư mục dự án.")
        return

    # 2. Khởi tạo các module
    db = Database()
    harvester = Harvester(download_dir=config["download_dir"], ffmpeg_path=config["ffmpeg_path"])
    processor = Processor(groq_api_key=config["groq_api_key"])
    renderer = Renderer(ffmpeg_path=config["ffmpeg_path"], ffprobe_path=config["ffprobe_path"])
    miner = Miner(api_key=config["pixabay_api_key"])

    # 3. Chọn 1 video mẫu từ kênh
    test_video_url = "https://www.youtube.com/watch?v=BjEfyElK2Wc" 
    video_id = "BjEfyElK2Wc"
    
    print(f"=== BẮT ĐẦU KIỂM THỬ TOÀN TRÌNH (FULL-FLOW) ===")
    print(f"Mục tiêu: {test_video_url}\n")

    # BƯỚC 1: Tải nhạc (Harvester)
    print("[1/5] Kiểm tra hoặc tải âm thanh...")
    audio_file = os.path.join(config["download_dir"], "Prayer Today", f"{video_id}.mp3")
    
    if os.path.exists(audio_file):
        print(f"   > Đã tìm thấy file âm thanh tại chỗ: {audio_file}")
    else:
        print("   > Không thấy file sẵn có, đang tiến hành tải...")
        success = harvester.harvest(test_video_url, is_channel=False)
        if not success:
            print("❌ Lỗi ở bước Harvester.")
            return

        # Xác định lại đường dẫn sau khi tải
        if not os.path.exists(audio_file):
            for root, dirs, files in os.walk(config["download_dir"]):
                for f in files:
                    if video_id in f and f.endswith(".mp3"):
                        audio_file = os.path.join(root, f)
                        break

    # BƯỚC 2: Gọi AI (Processor)
    print("[2/5] Đang gọi AI Groq tạo nội dung SEO...")
    metadata = processor.generate_metadata("PRAYER FOR THE SICK - HEALING PRAYER", niche=config["niche"])
    if not metadata:
        print("❌ Lỗi ở bước AI Processor.")
        return
    print(f"   > Tiêu đề AI: {metadata['title']}")

    # BƯỚC 3: Tải ảnh (Miner)
    search_query = metadata.get('visual_query', config["niche"])
    print(f"[3/5] Đang tải ảnh từ Pixabay cho từ khóa: {search_query}...")
    hits = miner.fetch_images(search_query, limit=10)
    if not hits:
        print(f"   > Không tìm thấy ảnh cho '{search_query}', dùng niche '{config['niche']}'...")
        hits = miner.fetch_images(config["niche"], limit=10)
    
    image_folder, _ = miner.download_images(hits, video_id)
    print(f"   > Đã tải ảnh vào: {image_folder}")

    # BƯỚC 4: Thiết kế Thumbnail (Processor)
    print("[4/5] Đang thiết kế Thumbnail...")
    job_dir = os.path.join(config["jobs_dir"], video_id)
    os.makedirs(job_dir, exist_ok=True)
    
    bg_images = [os.path.join(image_folder, f) for f in os.listdir(image_folder)]
    thumb_path = os.path.join(job_dir, "thumbnail.jpg")
    processor.create_thumbnail(metadata["hook"], bg_images[0], thumb_path)
    print(f"   > Thumbnail: {thumb_path}")

    # BƯỚC 5: Render Video (Renderer)
    print("[5/5] Đang render Video hoàn chỉnh...")
    output_video = os.path.join(job_dir, "video_final.mp4")
    renderer.render_video(audio_file, image_folder, output_video)
    
    # Lưu metadata.json
    with open(os.path.join(job_dir, "metadata.json"), "w", encoding="utf-8") as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)

    print(f"\n✅ CHÚC MỪNG! KIỂM THỬ TOÀN TRÌNH THÀNH CÔNG.")
    print(f"📍 Kết quả lưu tại: {job_dir}")

if __name__ == "__main__":
    test_full_flow()
