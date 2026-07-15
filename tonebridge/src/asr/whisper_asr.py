import os
from transformers import pipeline

class WhisperASR:
    def __init__(self, model_id="openai/whisper-small"):
        """
        Khởi tạo model Whisper ASR. 
        Giai đoạn đầu dùng whisper-small từ Hugging Face cho nhẹ.
        """
        print(f"[ASR] Đang tải model {model_id}...")
        # TODO: Sau này cấu hình chạy trên NPU thông qua ONNX/QNN ở đây
        self.pipe = pipeline("automatic-speech-recognition", model=model_id)
        print("[ASR] Tải model thành công!")

    def transcribe(self, audio_path: str) -> str:
        """
        Nhận vào đường dẫn file audio (.wav) và trả về văn bản tiếng Anh.
        """
        if not os.path.exists(audio_path):
            raise FileNotFoundError(f"Không tìm thấy file audio tại: {audio_path}")
            
        print(f"[ASR] Đang xử lý file: {audio_path}...")
        
        # Thực hiện nhận diện
        result = self.pipe(audio_path)
        text_en = result.get("text", "").strip()
        
        print(f"[ASR] Kết quả nhận diện: '{text_en}'")
        return text_en

# Đoạn code chạy test nhanh độc lập cho Thành viên 1
if __name__ == "__main__":
    # Test nhanh bằng cách chạy trực tiếp file này
    asr_module = WhisperASR()
    # Thử thế đường dẫn bằng file audio test của bạn
    # text = asr_module.transcribe("tests/dummy_audio.wav")