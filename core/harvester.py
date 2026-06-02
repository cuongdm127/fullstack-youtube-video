import os
import yt_dlp
import logging

# Thiết lập logging cơ bản
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class Harvester:
    def __init__(self, download_dir="downloads", ffmpeg_path=None):
        self.download_dir = download_dir
        self.ffmpeg_path = ffmpeg_path
        if not os.path.exists(self.download_dir):
            os.makedirs(self.download_dir)

    def progress_hook(self, d):
        if d['status'] == 'downloading':
            p = d.get('_percent_str', '0%')
            s = d.get('_speed_str', 'N/A')
            t = d.get('_eta_str', 'N/A')
            logger.info(f"Downloading: {p} | Speed: {s} | ETA: {t}")
        elif d['status'] == 'finished':
            logger.info(f"Finished downloading: {d.get('filename')}")

    def get_ydl_opts(self, output_template):
        opts = {
            'format': 'bestaudio/best',
            'outtmpl': output_template,
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }],
            'logger': logger,
            'progress_hooks': [self.progress_hook],
            'ignoreerrors': True,
            'windowsfilenames': True,
            'quiet': True,
            'no_warnings': True,
        }
        
        ffmpeg_abs = os.path.abspath(self.ffmpeg_path) if self.ffmpeg_path else None
        if ffmpeg_abs and os.path.exists(ffmpeg_abs):
            opts['ffmpeg_location'] = ffmpeg_abs
            
        return opts

    def harvest(self, url, is_channel=False, limit=None):
        """
        Tải âm thanh từ 1 video hoặc toàn bộ Channel.
        """
        logger.info(f"Starting harvest for: {url}")
        
        # Template: downloads/{channel_name}/{video_id}.mp3
        output_template = os.path.join(
            self.download_dir, 
            '%(uploader)s', 
            '%(id)s.%(ext)s'
        )
        
        ydl_opts = self.get_ydl_opts(output_template)
        
        if not is_channel:
            ydl_opts['noplaylist'] = True
        
        if limit:
            ydl_opts['playlistend'] = limit

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            try:
                # Trích xuất thông tin trước để có thể xử lý logic (nếu cần)
                info = ydl.extract_info(url, download=True)
                if 'entries' in info:
                    logger.info(f"Harvested {len(info['entries'])} items from channel/playlist.")
                else:
                    logger.info(f"Harvested video: {info.get('title')}")
                return True
            except Exception as e:
                logger.error(f"Error harvesting {url}: {e}")
                return False

if __name__ == "__main__":
    # Test nhanh (Cần thay đổi ffmpeg_path cho đúng môi trường của bạn)
    harvester = Harvester(ffmpeg_path="ffmpeg.exe")
    # harvester.harvest("https://www.youtube.com/watch?v=dQw4w9WgXcQ") # Single video
    # harvester.harvest("https://www.youtube.com/channel/UC-9-kyTW8ZkZNDHQJ6FgpwQ", is_channel=True) # Channel
