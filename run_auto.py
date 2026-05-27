import os
import json
import time
from core.harvester import Harvester
from core.processor import Processor
from core.renderer import Renderer
from core.database import Database
from core.miner import Miner

def load_config():
    with open("config.json", "r", encoding="utf-8") as f:
        return json.load(f)

def main():
    config = load_config()
    db = Database()
    harvester = Harvester(download_dir=config["download_dir"], ffmpeg_path=config["ffmpeg_path"])
    processor = Processor(groq_api_key=config["groq_api_key"])
    renderer = Renderer(ffmpeg_path=config["ffmpeg_path"], ffprobe_path=config["ffprobe_path"])
    miner = Miner(api_key=config["pixabay_api_key"])

    print("=== HỆ THỐNG VIDEO AUTOMATION KHỞI ĐỘNG ===")
    
    # 1. Thu hoạch (Harvesting)
    target_channel = input("Nhập URL Kênh đối thủ cần quét: ")
    print(f"Đang quét kênh: {target_channel}...")
    # Lưu ý: Harvester cần được nâng cấp để trả về danh sách video_id đã tải
    harvester.harvest(target_channel, is_channel=True, limit=5)

    # 2. Đồng bộ hóa Harvester với Database (Quét folder downloads)
    print("\n--- Đang đồng bộ hóa kho nhạc với Database ---")
    for channel_folder in os.listdir(config["download_dir"]):
        channel_path = os.path.join(config["download_dir"], channel_folder)
        if not os.path.isdir(channel_path): continue
        for audio_file in os.listdir(channel_path):
            if audio_file.endswith(".mp3"):
                audio_id = os.path.splitext(audio_file)[0]
                db.add_audio(audio_id, audio_id, channel_folder, os.path.join(channel_path, audio_file))

    # 3. Lấy danh sách audio chưa xử lý từ DB
    pending_audios = db.get_pending_audios()
    print(f"\n=== CÒN {len(pending_audios)} VIDEO CHƯA XỬ LÝ ===")

    for audio_id, title, channel, audio_full_path in pending_audios:
        print(f"\n--- Đang xử lý: {audio_id} ---")
        job_dir = os.path.join(config["jobs_dir"], audio_id)
        os.makedirs(job_dir, exist_ok=True)

        # A. AI Metadata
        metadata_path = os.path.join(job_dir, "metadata.json")
        if not os.path.exists(metadata_path):
            print("Đang gọi AI tạo Metadata SEO...")
            metadata = processor.generate_metadata(audio_id, niche=config["niche"])
            if metadata:
                with open(metadata_path, "w", encoding="utf-8") as f:
                    json.dump(metadata, f, ensure_ascii=False, indent=2)
        else:
            with open(metadata_path, "r", encoding="utf-8") as f:
                metadata = json.load(f)

        # B. Miner & Render (Chỉ làm nếu chưa có video thành phẩm)
        output_video = os.path.join(job_dir, "video_final.mp4")
        if not os.path.exists(output_video):
            # Tải ảnh
            search_query = metadata.get('visual_query', config["niche"])
            print(f"Đang lấy ảnh cho: {search_query}")
            hits = miner.fetch_images(search_query, limit=20)
            image_folder, _ = miner.download_images(hits, audio_id)
            
            # Thumbnail
            thumb_path = os.path.join(job_dir, "thumbnail.jpg")
            processor.create_thumbnail(metadata["hook"], os.path.join(image_folder, os.listdir(image_folder)[0]), thumb_path)
            
            # Render
            print("Đang render Video...")
            renderer.render_video(audio_full_path, image_folder, output_video)
        
        # Đánh dấu đã hoàn thành phần sản xuất
        db.update_audio_status(audio_id, 'ready_to_upload')
        print(f"✅ Đã chuẩn bị xong nội dung cho {audio_id}")

if __name__ == "__main__":
    main()
