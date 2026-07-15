from transformers import pipeline
from src.nmt.clinical_glossary import apply_glossary_post_processing

class MedicalTranslator:
    def __init__(self):
        """
        Khởi tạo song song cả 2 model dịch để sẵn sàng chuyển đổi 2 chiều.
        """
        print("[NMT] Đang tải các model dịch 2 chiều...")
        self.translator_en_vi = pipeline("translation", model="Helsinki-NLP/opus-mt-en-vi")
        self.translator_vi_en = pipeline("translation", model="Helsinki-NLP/opus-mt-vi-en")
        print("[NMT] Đã tải xong hệ thống dịch 2 chiều!")

    def translate(self, text: str, direction: str = "en-vi") -> str:
        """
        Dịch văn bản theo chiều được chỉ định.
        direction: 'en-vi' (Anh -> Việt) hoặc 'vi-en' (Việt -> Anh)
        """
        if not text:
            return ""
            
        print(f"[NMT] Dịch ({direction}): '{text}'")
        
        # 1. Chọn model tương ứng với chiều dịch
        if direction == "en-vi":
            raw_translation = self.translator_en_vi(text)[0]['translation_text']
        elif direction == "vi-en":
            raw_translation = self.translator_vi_en(text)[0]['translation_text']
        else:
            raise ValueError("Direction không hợp lệ. Chỉ chọn 'en-vi' hoặc 'vi-en'")
        
        # 2. Áp dụng Glossary chuẩn hóa y khoa
        final_translation = apply_glossary_post_processing(raw_translation, direction)
        
        print(f"[NMT] Kết quả: '{final_translation}'")
        return final_translation