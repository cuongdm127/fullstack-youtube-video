from core.harvester import Harvester
import os

def test_channel_harvest():
    # Khởi tạo harvester
    harvester = Harvester(download_dir="downloads", ffmpeg_path="ffmpeg.exe")
    
    # URL kênh bạn cung cấp
    channel_url = "https://www.youtube.com/@prayer_today/videos"
    
    print(f"--- BẮT ĐẦU TEST HARVESTER TRÊN KÊNH THỰC TẾ ---")
    print(f"Đang quét video mới nhất từ: {channel_url}")
    
    # Quét kênh và chỉ tải 1 video mới nhất (limit=1)
    success = harvester.harvest(channel_url, is_channel=True, limit=1)
    
    if success:
        print("\n✅ TEST THÀNH CÔNG: Đã quét kênh và tải MP3 video mới nhất.")
        # Kiểm tra file vật lý
        for root, dirs, files in os.walk("downloads"):
            for file in files:
                if file.endswith(".mp3"):
                    print(f"📍 File đã lưu tại: {os.path.join(root, file)}")
    else:
        print("\n❌ TEST THẤT BẠI: Vui lòng kiểm tra kết nối mạng hoặc ffmpeg_path.")

if __name__ == "__main__":
    test_channel_harvest()
