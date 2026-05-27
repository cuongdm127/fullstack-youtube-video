import json
from core.processor import Processor

def test_processor():
    # Load config để lấy API Key
    with open("config.json", "r", encoding="utf-8") as f:
        config = json.load(f)
    
    if config["groq_api_key"] == "YOUR_GROQ_API_KEY":
        print("❌ LỖI: Bạn chưa điền Groq API Key vào config.json")
        return

    processor = Processor(groq_api_key=config["groq_api_key"])
    
    # Giả lập tiêu đề từ video chúng ta vừa tải
    test_title = "PRAYER FOR THE SICK - HEALING PRAYER"
    
    print(f"--- BẮT ĐẦU TEST PROCESSOR (AI) ---")
    print(f"Chủ đề test: {test_title}")
    
    metadata = processor.generate_metadata(test_title, niche="Christian Prayer")
    
    if metadata:
        print("\n✅ AI ĐÃ TẠO METADATA THÀNH CÔNG:")
        print(json.dumps(metadata, indent=4, ensure_ascii=False))
    else:
        print("\n❌ LỖI: Không nhận được phản hồi từ Groq AI.")

if __name__ == "__main__":
    test_processor()
