import os
import json
import asyncio
import datetime
import logging
import random
from core.database import Database
from core.omnilogin import OmniloginClient
from core.renderer import Renderer
from core.uploader import YouTubeUploader
from core.notifier import TelegramNotifier
from core.processor import Processor

# Thiết lập logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def main():
    # 1. Load Cấu hình
    with open("config.json", "r", encoding="utf-8") as f:
        config = json.load(f)

    db = Database()
    omni = OmniloginClient()
    processor = Processor(groq_api_key=config["groq_api_key"])
    renderer = Renderer(ffmpeg_path=config["ffmpeg_path"], ffprobe_path=config["ffprobe_path"])
    notifier = TelegramNotifier(token=config.get("telegram_bot_token", ""), chat_id=config.get("telegram_chat_id", ""))

    logger.info("=== HỆ THỐNG SCHEDULER UPLOADER KHỞI ĐỘNG (Render On-the-fly) ===")

    # 2. Đồng bộ Profile Omnilogin
    logger.info("[*] Đang đồng bộ danh sách Profile từ Omnilogin...")
    omni.sync_profiles(db)
    active_profiles = db.get_active_profiles() 
    
    if not active_profiles:
        logger.error("[-] Không có profile active nào!")
        return

    # 3. Lấy Job của ngày hôm nay
    today = datetime.date.today().strftime("%Y-%m-%d")
    jobs = db.get_jobs_for_today(today)

    if not jobs:
        logger.info(f"[+] Không có video nào được lập lịch cho ngày hôm nay ({today}).")
        return

    for job_id, audio_id in jobs:
        # Lấy thông tin video gốc
        job_dir = os.path.join(config["jobs_dir"], audio_id)
        metadata_path = os.path.join(job_dir, "metadata.json")
        
        if not os.path.exists(metadata_path):
            logger.warning(f"[!] Không tìm thấy metadata cho {audio_id}. Bỏ qua.")
            continue

        with open(metadata_path, "r", encoding="utf-8") as f:
            base_meta = json.load(f)

        logger.info(f"\n🚀 BẮT ĐẦU BROADCASTING: {base_meta['title']}")
        notifier.upload_start(base_meta['title'], len(active_profiles))

        results = []

        # 4. Vòng lặp Phủ sóng (Broadcasting)
        for profile_id, profile_name in active_profiles:
            # A. Kiểm tra đã up chưa
            if db.is_already_uploaded(audio_id, profile_id):
                logger.info(f"   [skip] Profile {profile_name} đã up video này rồi.")
                continue

            logger.info(f"   [*] Đang xử lý cho Kênh: {profile_name} (ID: {profile_id})")
            
            # Khai báo file video và thumbnail tạm cho profile này
            seo_base_name = os.path.splitext(base_meta.get("file_name", f"{audio_id}.mp4"))[0]
            unique_video_path = os.path.join(job_dir, f"{seo_base_name}.mp4")
            unique_thumb_path = os.path.join(job_dir, f"{seo_base_name}.jpg")

            try:
                # B1. Tạo Metadata biến thể độc nhất
                logger.info(f"      - Đang tạo Metadata độc nhất cho {profile_name}...")
                variant_meta = processor.generate_metadata_variant(base_meta, profile_name=profile_name)
                
                # B2. Tạo Thumbnail độc nhất
                logger.info(f"      - Đang tạo Thumbnail độc nhất...")
                image_folder = os.path.join(job_dir, "backgrounds")
                if not os.path.exists(image_folder):
                    image_folder = os.path.join("temp_assets", audio_id)
                
                bg_images = [f for f in os.listdir(image_folder) if f.lower().endswith(('.jpg', '.png'))]
                if bg_images:
                    random.seed(profile_name)
                    bg_choice = os.path.join(image_folder, random.choice(bg_images))
                    processor.create_thumbnail(variant_meta["hook"], bg_choice, unique_thumb_path)

                # B3. Render Gối Đầu (Unique MD5)
                audio_path = ""
                for root, dirs, files in os.walk(config["download_dir"]):
                    for f_name in files:
                        if audio_id in f_name and f_name.endswith(".mp3"):
                            audio_path = os.path.join(root, f_name)
                            break
                
                if not audio_path or not os.path.exists(image_folder):
                    raise Exception("Thiếu nguyên liệu để render.")

                logger.info(f"      - Đang render bản video độc nhất...")
                renderer.render_video(audio_path, image_folder, unique_video_path, version_seed=profile_name)

                # C. Mở trình duyệt và Upload
                logger.info(f"      - Đang mở trình duyệt Omnilogin và Upload...")
                open_resp = omni.open_profile(profile_id)
                ws_url = open_resp.get("web_socket_debugger_url")
                
                if ws_url:
                    uploader = YouTubeUploader(ws_url)
                    video_data = {
                        "title": variant_meta["title"],
                        "description": variant_meta["description"],
                        "tags": variant_meta.get("tags", ""),
                        "video_path": os.path.abspath(unique_video_path),
                        "thumb_path": os.path.abspath(unique_thumb_path)
                    }
                    
                    success = await uploader.upload(video_data)
                    
                    if success:
                        db.mark_as_uploaded(audio_id, profile_id, status="success")
                        results.append({"name": profile_name, "ok": True})
                        logger.info(f"      ✅ THÀNH CÔNG trên {profile_name}")
                    else:
                        raise Exception("Robot Playwright báo lỗi upload.")
                else:
                    raise Exception("Không kết nối được API Omnilogin.")

            except Exception as e:
                logger.error(f"      ❌ THẤT BẠI: {str(e)}")
                results.append({"name": profile_name, "ok": False, "error": str(e)})
            
            finally:
                # D. Dọn dẹp
                omni.close_profile(profile_id)
                for tmp_file in [unique_video_path, unique_thumb_path]:
                    if os.path.exists(tmp_file):
                        try: os.remove(tmp_file)
                        except: pass
                await asyncio.sleep(5) 

        # 5. Kết thúc Video Job
        notifier.upload_report(base_meta['title'], results)
        db.update_audio_status(audio_id, 'fully_broadcasted')
        logger.info(f"✅ Hoàn thành phát sóng video: {base_meta['title']}")

if __name__ == "__main__":
    asyncio.run(main())
