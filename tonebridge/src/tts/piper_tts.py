import os

class PiperTTS:
    def __init__(self, use_offline_piper=False):
        """
        Khởi tạo bộ chuyển đổi văn bản thành giọng nói.
        """
        self.use_offline_piper = use_offline_piper
        if self.use_offline_piper:
            print("[TTS] Đang cấu hình Piper offline...")
            # TODO: Nạp model Piper (.onnx) chạy offline tại đây
        else:
            print("[TTS] Đang sử dụng thư viện gTTS online để test luồng...")

    def generate_speech(self, text_vi: str, output_path="output_vi.wav") -> str:
        """
        Nhận vào text tiếng Việt và lưu thành file audio .wav giọng đọc.
        """
        if not text_vi:
            print("[TTS] Không có văn bản để tạo giọng đọc.")
            return ""

        print(f"[TTS] Đang tạo giọng đọc cho câu: '{text_vi}'...")

        if self.use_offline_piper:
            # TODO: Gọi lệnh thực thi Piper offline để xuất file audio[cite: 1]
            # Ví dụ: os.system(f"echo '{text_vi}' | piper --model vi_model.onnx --output_file {output_path}")
            pass
        else:
            # Bản sơ cua chạy online bằng gTTS để test luồng cho cả nhóm nhanh chóng
            try:
                from gtts import gTTS
                tts = gTTS(text=text_vi, lang='vi')
                tts.save(output_path)
            except ImportError:
                print("[TTS] Vui lòng cài đặt gtts để chạy thử nghiệm: pip install gTTS")
                return ""

        print(f"[TTS] Đã xuất file giọng đọc tại: {output_path}")
        return output_path

if __name__ == "__main__":
    tts_module = PiperTTS(use_offline_piper=False)
    tts_module.generate_speech("Xin chào, tôi là trợ lý y tế ToneBridge.")