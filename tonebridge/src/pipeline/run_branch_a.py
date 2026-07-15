import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from src.asr.whisper_asr import WhisperASR
from src.nmt.translation import MedicalTranslator
from src.tts.piper_tts import PiperTTS

def run_bidirectional_pipeline(audio_input_path: str, audio_output_path: str, direction: str = "en-vi"):
    """
    Chạy pipeline dịch 2 chiều.
    - direction = "en-vi": Input audio giọng Anh -> Output audio giọng Việt
    - direction = "vi-en": Input audio giọng Việt -> Output audio giọng Anh
    """
    print(f"\n=== KHỞI CHẠY PIPELINE TONEBRIDGE [{direction.upper()}] ===")
    
    # Khởi tạo các module
    asr = WhisperASR()
    translator = MedicalTranslator()
    
    # Cấu hình ngôn ngữ cho TTS dựa trên chiều dịch đầu ra
    output_lang = "vi" if direction == "en-vi" else "en"
    tts = PiperTTS(use_offline_piper=False) 
    
    print("-" * 50)
    
    # 1. Nhận diện giọng nói (ASR)
    # Whisper sẽ tự nhận diện ngôn ngữ của file audio đầu vào
    input_text = asr.transcribe(audio_input_path) 
    
    # 2. Dịch máy chuyên ngành (NMT)
    translated_text = translator.translate(input_text, direction=direction)
    
    # 3. Chuyển văn bản đã dịch thành giọng đọc (TTS)
    # Cần cập nhật hàm generate_speech nhận thêm tham số lang để đổi giọng đọc tương ứng
    final_audio_path = tts.generate_speech(translated_text, output_path=audio_output_path)
    
    print("-" * 50)
    print(f"=== ĐÃ XỬ LÝ XONG [{direction.upper()}] ===")
    print(f"File kết quả: {final_audio_path}\n")

if __name__ == "__main__":
    # Test Chiều 1: Anh -> Việt
    # run_bidirectional_pipeline("tests/english_cough.wav", "output_vi.wav", direction="en-vi")
    
    # Test Chiều 2: Việt -> Anh
    # run_bidirectional_pipeline("tests/vietnamese_pain.wav", "output_en.wav", direction="vi-en")
    pass