import os
import json
import datetime
from core.harvester import Harvester
from core.processor import Processor
from core.renderer import Renderer
from core.database import Database
from core.miner import Miner
from core.notifier import TelegramNotifier

def load_config():
    with open("config.json", "r", encoding="utf-8") as f:
        return json.load(f)

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def main():
    config = load_config()
    db = Database()
    harvester = Harvester(download_dir=config["download_dir"], ffmpeg_path=config["ffmpeg_path"])
    processor = Processor(groq_api_key=config["groq_api_key"])
    renderer = Renderer(ffmpeg_path=config["ffmpeg_path"], ffprobe_path=config["ffprobe_path"])
    miner = Miner(api_key=config["pixabay_api_key"])
    notifier = TelegramNotifier(
        token=config.get("telegram_bot_token", ""),
        chat_id=config.get("telegram_chat_id", ""),
    )

    clear_screen()
    print("================================================")
    print("   HỆ THỐNG SẢN XUẤT VIDEO TỰ ĐỘNG (v2.0)       ")
    print("================================================")
    
    # 1. Nhập URL
    target_channel = input("\n[?] Nhập URL Kênh YouTube đối thủ: ").strip()
    if not target_channel:
        print("[-] URL không hợp lệ. Thoát.")
        return

    limit = input("[?] Số lượng video muốn lấy (mặc định 5): ")
    limit = int(limit) if limit.isdigit() else 5

    print(f"\n[*] Đang quét kênh: {target_channel}...")
    harvester.harvest(target_channel, is_channel=True, limit=limit)

    # 2. Đồng bộ hóa với Database
    print("\n[*] Đang kiểm tra kho nhạc mới...")
    new_count = 0
    for channel_folder in os.listdir(config["download_dir"]):
        channel_path = os.path.join(config["download_dir"], channel_folder)
        if not os.path.isdir(channel_path): continue
        for audio_file in os.listdir(channel_path):
            if audio_file.endswith(".mp3"):
                audio_id = os.path.splitext(audio_file)[0]
                if db.add_audio(audio_id, audio_id, channel_folder, os.path.join(channel_path, audio_file)):
                    new_count += 1
    
    # 3. Xử lý các audio mới (Pending)
    pending_audios = db.get_pending_audios()
    if not pending_audios:
        print("[+] Không có nội dung mới cần xử lý.")
        return

    print(f"[+] Tìm thấy {len(pending_audios)} nội dung mới. Bắt đầu xử lý...")
    notifier.production_start(len(pending_audios))

    for audio_id, title, channel, audio_full_path in pending_audios:
        print(f"\n--- Đang xử lý: {audio_id} ---")
        job_dir = os.path.join(config["jobs_dir"], audio_id)
        os.makedirs(job_dir, exist_ok=True)
        display_title = title or audio_id

        # A. AI Metadata
        metadata_path = os.path.join(job_dir, "metadata.json")
        print("   > Đang gọi AI tạo Metadata SEO...")
        try:
            metadata = processor.generate_metadata(audio_id, niche=config["niche"])
            if not metadata:
                raise ValueError("AI trả về kết quả rỗng")
            with open(metadata_path, "w", encoding="utf-8") as f:
                json.dump(metadata, f, ensure_ascii=False, indent=2)
            display_title = metadata.get("title", display_title)
            notifier.step_ok(display_title, "Tạo Metadata")
        except Exception as e:
            print(f"   [!] Lỗi AI. Bỏ qua video này.")
            notifier.step_fail(display_title, "Tạo Metadata", e)
            continue

        # B. Miner (Tải ảnh)
        search_query = metadata.get('visual_query', config["niche"])
        print(f"   > Đang tải ảnh Pixabay ('{search_query}')...")
        try:
            hits = miner.fetch_images(search_query, limit=20)
            if not hits:
                hits = miner.fetch_images(config["niche"], limit=20)
            image_folder, _ = miner.download_images(hits, audio_id)
            notifier.step_ok(display_title, "Tải ảnh")
        except Exception as e:
            notifier.step_fail(display_title, "Tải ảnh", e)
            continue

        # C. Thumbnail
        print("   > Đang tạo Thumbnail Master...")
        try:
            thumb_path = os.path.join(job_dir, "thumbnail.jpg")
            processor.create_thumbnail(metadata["hook"], os.path.join(image_folder, os.listdir(image_folder)[0]), thumb_path)
            notifier.step_ok(display_title, "Tạo Thumbnail")
        except Exception as e:
            notifier.step_fail(display_title, "Tạo Thumbnail", e)
            continue

        # D. Render Video
        print("   > Đang render Video Master...")
        try:
            output_video = os.path.join(job_dir, "video_master.mp4")
            renderer.render_video(audio_full_path, image_folder, output_video)
            notifier.step_ok(display_title, "Render Video")
        except Exception as e:
            notifier.step_fail(display_title, "Render Video", e)
            continue

        # E. Cập nhật trạng thái và lập lịch phát sóng
        db.update_audio_status(audio_id, 'ready_to_broadcast')
        tomorrow = (datetime.date.today() + datetime.timedelta(days=1)).strftime("%Y-%m-%d")
        db.create_broadcast_job(audio_id, tomorrow)
        print(f"[V] HOÀN TẤT: {audio_id} đã sẵn sàng phát sóng vào ngày {tomorrow}.")

    print("\n================================================")
    print("   TẤT CẢ CÔNG VIỆC ĐÃ HOÀN THÀNH!              ")
    print("================================================")

if __name__ == "__main__":
    main()
