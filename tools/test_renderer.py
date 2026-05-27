import json
import os
from core.renderer import Renderer

def test_renderer():
    with open("config.json", "r", encoding="utf-8") as f:
        config = json.load(f)
    
    if not os.path.exists(config["background_images_dir"]):
        print(f"❌ LỖI: Thư mục ảnh nền không tồn tại: {config['background_images_dir']}")
        return

    renderer = Renderer(ffmpeg_path=config["ffmpeg_path"], ffprobe_path=config["ffprobe_path"])
    
    # Tìm file MP3 vừa tải từ bước Harvester
    audio_path = None
    for root, dirs, files in os.walk(config["download_dir"]):
        for file in files:
            if file.endswith(".mp3"):
                audio_path = os.path.join(root, file)
                break
    
    if not audio_path:
        print("❌ LỖI: Không tìm thấy file MP3 nào trong thư mục downloads để test render.")
        return

    output_video = "test_output_video.mp4"
    
    print(f"--- BẮT ĐẦU TEST RENDERER ---")
    print(f"Audio: {audio_path}")
    print(f"Ảnh nền từ: {config['background_images_dir']}")
    
    try:
        renderer.render_video(audio_path, config["background_images_dir"], output_video)
        if os.path.exists(output_video):
            print(f"✅ TEST THÀNH CÔNG: Video đã được render tại {output_video}")
        else:
            print("❌ LỖI: Render xong nhưng không thấy file output.")
    except Exception as e:
        print(f"❌ LỖI RENDER: {e}")

if __name__ == "__main__":
    test_renderer()
