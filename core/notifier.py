import requests
from datetime import datetime


def _now():
    return datetime.now().strftime("%d/%m/%Y %H:%M")


def _friendly_error(error: Exception) -> str:
    msg = str(error).lower()
    if "connection" in msg or "network" in msg or "timeout" in msg:
        return "Không thể kết nối internet hoặc server quá tải"
    if "ffmpeg" in msg or "render" in msg or "codec" in msg:
        return "Lỗi khi tạo video, có thể file âm thanh bị hỏng"
    if "no such file" in msg or "not found" in msg or "filenotfounderror" in type(error).__name__.lower():
        return "Không tìm thấy file cần thiết"
    if "groq" in msg or "openai" in msg or "api key" in msg or "401" in msg:
        return "Dịch vụ AI tạm thời gián đoạn hoặc API key không hợp lệ"
    if "pixabay" in msg or "image" in msg:
        return "Không thể tải ảnh từ Pixabay"
    if "quota" in msg or "429" in msg or "rate limit" in msg:
        return "Đã vượt giới hạn quota, cần chờ thêm"
    if "permission" in msg or "access" in msg:
        return "Không có quyền truy cập file hoặc thư mục"
    return f"Lỗi không xác định: {str(error)[:120]}"


class TelegramNotifier:
    def __init__(self, token: str = "", chat_id: str = ""):
        self.token = token
        self.chat_id = chat_id
        self.enabled = bool(token and chat_id)

    def _send(self, text: str):
        if not self.enabled:
            return
        try:
            requests.post(
                f"https://api.telegram.org/bot{self.token}/sendMessage",
                json={"chat_id": self.chat_id, "text": text, "parse_mode": "HTML"},
                timeout=10,
            )
        except Exception as e:
            print(f"[Notifier] Không gửi được Telegram: {e}")

    def production_start(self, count: int):
        self._send(
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"🚀  <code>{_now()}</code>\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"Bắt đầu sản xuất — {count} video"
        )

    def step_ok(self, title: str, step_name: str):
        self._send(f"✅ {step_name}: <i>{title}</i>")

    def step_fail(self, title: str, step_name: str, error: Exception):
        self._send(
            f"❌ <b>{step_name} thất bại</b>\n"
            f"   Video: <i>{title}</i>\n"
            f"   Lý do: {_friendly_error(error)}"
        )

    def upload_start(self, title: str, profile_count: int):
        self._send(
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"📤  <code>{_now()}</code>\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"Bắt đầu upload — <i>{title}</i>\n"
            f"{profile_count} profiles"
        )

    def upload_report(self, title: str, results: list):
        """
        results: [{"profile_id": ..., "name": ..., "ok": bool, "error": str}]
        """
        total = len(results)
        success = sum(1 for r in results if r["ok"])
        pct = round(success / total * 100) if total else 0

        lines = [f"📊 <b>Kết quả upload</b>", f"   Video: <i>{title}</i>", "<pre>"]
        name_w = max((len(r["name"]) for r in results), default=10)
        name_w = max(name_w, 10)

        for r in results:
            name_col = r["name"].ljust(name_w)
            status = "✅ OK" if r["ok"] else f"❌ {r.get('error', 'Thất bại')[:25]}"
            lines.append(f"{name_col}  {status}")

        lines.append("</pre>")
        lines.append(f"<b>{success}/{total} thành công ({pct}%)</b>")

        self._send("\n".join(lines))
