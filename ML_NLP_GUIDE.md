# 📘 CẨM NANG HƯỚNG DẪN PHÁT TRIỂN NHÓM ML/NLP — TONEBRIDGE

Tài liệu này hướng dẫn chi tiết sơ đồ phân công công việc, cấu trúc thư mục, chức năng từng file và cách phối hợp giữa 3 thành viên nhóm ML/NLP để hiện thực hóa **Nhánh A (Meaning)** dịch thuật 2 chiều ($EN \leftrightarrow VN$) trên dự án ToneBridge.

---

## 🗺️ Sơ Đồ Luồng Dữ Liệu 2 Chiều (Nhánh A)


```

[Chiều EN -> VI]:  [Audio tiếng Anh sạch] ──(ASR: Whisper)──> [Văn bản EN] ──(NMT + Glossary)──> [Văn bản VI] ──(TTS: Piper)──> [Audio tiếng Việt chuẩn]
[Chiều VI -> EN]:  [Audio tiếng Việt sạch] ──(ASR: Whisper)──> [Văn bản VI] ──(NMT + Glossary)──> [Văn bản EN] ──(TTS: Piper)──> [Audio tiếng Anh chuẩn]

```

---

## 📁 Cấu Trúc Thư Mục Phân Việc

```text
tonebridge/
├── src/
│   ├── asr/
│   │   ├── __init__.py
│   │   └── whisper_asr.py        <--- 👤 THÀNH VIÊN 1 (ASR)
│   ├── nmt/
│   │   ├── __init__.py
│   │   ├── clinical_glossary.py  <--- 👤 THÀNH VIÊN 2 (NMT & Glossary)
│   │   └── translation.py        <--- 👤 THÀNH VIÊN 2 (NMT & Glossary)
│   ├── tts/
│   │   ├── __init__.py
│   │   └── piper_tts.py          <--- 👤 THÀNH VIÊN 3 (TTS)
│   └── pipeline/
│       ├── __init__.py
│       └── run_branch_a.py       <--- 🤝 CẢ NHÓM (Hợp nhất & Test chung)
└── tests/
    ├── english_cough.wav         <--- File audio tiếng Anh để test
    └── vietnamese_pain.wav       <--- File audio tiếng Việt để test

```

---

## 👥 Phân Công Nhiệm Vụ & Hướng Dẫn Chi Tiết

### 👤 THÀNH VIÊN 1: Chuyên Gia ASR (Automatic Speech Recognition)

* **File phụ trách:** `src/asr/whisper_asr.py`
* **Nhiệm vụ cốt lõi:** Nhận diện giọng nói từ file âm thanh đầu vào (đã được lọc nhiễu bởi nhóm Sound/Speech) thành văn bản.
* **Chức năng file `whisper_asr.py`:**
* Khởi tạo model Whisper (mặc định dùng bản siêu nhẹ `openai/whisper-small` để sau này dễ tối ưu hóa lên NPU).
* Viết hàm nhận diện đa ngôn ngữ: Tự động nhận diện hoặc ép ngôn ngữ (tiếng Anh/tiếng Việt) để xuất ra text chính xác.


* **Mã nguồn cung cấp sẵn:**
```python
import os
from transformers import pipeline

class WhisperASR:
    def __init__(self, model_id="openai/whisper-small"):
        print(f"[ASR] Đang tải model {model_id}...")
        # pipeline tự động cấu hình nhận diện đa ngôn ngữ
        self.pipe = pipeline("automatic-speech-recognition", model=model_id)
        print("[ASR] Tải model Whisper thành công!")

    def transcribe(self, audio_path: str) -> str:
        if not os.path.exists(audio_path):
            raise FileNotFoundError(f"Không tìm thấy file audio tại: {audio_path}")

        print(f"[ASR] Đang nhận diện file: {audio_path}...")
        result = self.pipe(audio_path)
        text_output = result.get("text", "").strip()
        print(f"[ASR] Kết quả nhận diện: '{text_output}'")
        return text_output

```



---

### 👤 THÀNH VIÊN 2: Chuyên Gia NMT & Clinical Glossary (Dịch Thuật Song Phương)

* **File phụ trách:** `src/nmt/clinical_glossary.py` và `src/nmt/translation.py`
* **Nhiệm vụ cốt lõi:** Dịch văn bản 2 chiều giữa tiếng Anh và tiếng Việt, đồng thời ép model sử dụng đúng thuật ngữ y khoa (Glossary) để tránh sai sót chuyên môn khi cấp cứu.
* **Chức năng các file:**
* `clinical_glossary.py`: Chứa từ điển thuật ngữ y tế song ngữ (Anh-Việt, Việt-Anh) và hàm lọc/hậu xử lý đè chữ dịch sai của mô hình dịch thông thường.
* `translation.py`: Quản lý 2 pipeline dịch máy (`Helsinki-NLP/opus-mt-en-vi` và `Helsinki-NLP/opus-mt-vi-en`), điều phối dịch theo hướng (`direction`) được yêu cầu.


* **Mã nguồn cung cấp sẵn:**
**`src/nmt/clinical_glossary.py`:**
```python
# Từ điển y khoa 2 chiều cốt lõi
GLOSSARY_EN_TO_VI = {
    "dyspnea": "khó thở",
    "chest pain": "đau ngực",
    "cardiac arrest": "ngưng tim",
    "triage": "phân loại bệnh nhân cấp cứu",
    "stroke": "đột quỵ"
}

GLOSSARY_VI_TO_EN = {
    "khó thở": "dyspnea",
    "đau ngực": "chest pain",
    "ngưng tim": "cardiac arrest",
    "phân loại bệnh nhân": "triage",
    "đột quỵ": "stroke"
}

def apply_glossary_post_processing(translated_text: str, direction: str) -> str:
    processed_text = translated_text.lower()

    if direction == "en-vi":
        for en_term, vi_term in GLOSSARY_EN_TO_VI.items():
            processed_text = processed_text.replace(en_term, vi_term)
    elif direction == "vi-en":
        for vi_term, en_term in GLOSSARY_VI_TO_EN.items():
            processed_text = processed_text.replace(vi_term, en_term)

    return processed_text.capitalize()

```


**`src/nmt/translation.py`:**
```python
from transformers import pipeline
from src.nmt.clinical_glossary import apply_glossary_post_processing

class MedicalTranslator:
    def __init__(self):
        print("[NMT] Đang nạp hệ thống dịch 2 chiều...")
        self.translator_en_vi = pipeline("translation", model="Helsinki-NLP/opus-mt-en-vi")
        self.translator_vi_en = pipeline("translation", model="Helsinki-NLP/opus-mt-vi-en")
        print("[NMT] Hệ thống dịch song phương đã sẵn sàng!")

    def translate(self, text: str, direction: str = "en-vi") -> str:
        if not text:
            return ""

        if direction == "en-vi":
            raw_translation = self.translator_en_vi(text)[0]['translation_text']
        elif direction == "vi-en":
            raw_translation = self.translator_vi_en(text)[0]['translation_text']
        else:
            raise ValueError("Vui lòng chọn direction là 'en-vi' hoặc 'vi-en'")

        final_translation = apply_glossary_post_processing(raw_translation, direction)
        return final_translation

```



---

### 👤 THÀNH VIÊN 3: Chuyên Gia TTS (Text-To-Speech / Piper)

* **File phụ trách:** `src/tts/piper_tts.py`
* **Nhiệm vụ cốt lõi:** Nhận văn bản đã dịch (tiếng Anh hoặc tiếng Việt) và tổng hợp thành file âm thanh giọng đọc chuẩn tương ứng.
* **Chức năng file `piper_tts.py`:**
* Quản lý giọng đọc TTS. Giai đoạn PoC ban đầu sử dụng thư viện `gtts` (Google TTS) để kiểm tra tính thông suốt của pipeline.
* Thiết lập cấu trúc sẵn sàng cho model **Piper** chạy offline (sẽ nạp các file model `.onnx` tiếng Anh và tiếng Việt được tối ưu hóa cho NPU ở giai đoạn sau).


* **Mã nguồn cung cấp sẵn:**
```python
import os

class PiperTTS:
    def __init__(self, use_offline_piper=False):
        self.use_offline_piper = use_offline_piper
        if self.use_offline_piper:
            print("[TTS] Đang cấu hình Piper offline (Sẵn sàng cho NPU)...")
        else:
            print("[TTS] Đang chạy chế độ test online với gTTS...")

    def generate_speech(self, text: str, lang: str = "vi", output_path="output.wav") -> str:
        if not text:
            return ""

        print(f"[TTS] Đang tạo giọng đọc [{lang.upper()}]: '{text}'")

        if self.use_offline_piper:
            # TODO: Khi deploy offline, viết code gọi model Piper thực tế ở đây
            pass
        else:
            # Chạy test luồng online nhanh không cần cài đặt phức tạp
            from gtts import gTTS
            tts = gTTS(text=text, lang=lang)
            tts.save(output_path)

        print(f"[TTS] Xuất file audio thành công tại: {output_path}")
        return output_path

```



---

## 🤝 Hướng Dẫn Hợp Nhất Hệ Thống (Pipeline Integration)

Sau khi cả 3 thành viên viết xong và kiểm tra chạy độc lập trên máy của mình thành công, nhóm trưởng (hoặc cả 3 cùng họp) sẽ mở file **`src/pipeline/run_branch_a.py`** để ráp nối toàn bộ luồng xử lý lại.

**Nội dung file ráp nối `src/pipeline/run_branch_a.py`:**

```python
import os
import sys

# Đảm bảo Python nhận diện đúng thư mục src
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from src.asr.whisper_asr import WhisperASR
from src.nmt.translation import MedicalTranslator
from src.tts.piper_tts import PiperTTS

def run_tonebridge_branch_a(audio_input_path: str, audio_output_path: str, direction: str = "en-vi"):
    print(f"\n⚡ HỆ THỐNG TONEBRIDGE KHỞI ĐỘNG — HƯỚNG DỊCH: [{direction.upper()}] ⚡")
    print("=" * 60)
    
    # Bước 1: Khởi tạo tất cả các module của 3 thành viên
    asr = WhisperASR()
    translator = MedicalTranslator()
    tts = PiperTTS(use_offline_piper=False)
    
    # Xác định ngôn ngữ đích cho giọng đọc TTS dựa trên chiều dịch
    target_lang = "vi" if direction == "en-vi" else "en"
    
    print("-" * 60)
    
    # Bước 2: Chạy nhận diện giọng nói (Thành viên 1)
    input_text = asr.transcribe(audio_input_path)
    
    # Bước 3: Dịch máy chuyên ngành y khoa 2 chiều (Thành viên 2)
    translated_text = translator.translate(input_text, direction=direction)
    
    # Bước 4: Chuyển văn bản dịch thành giọng đọc (Thành viên 3)
    final_audio_path = tts.generate_speech(translated_text, lang=target_lang, output_path=audio_output_path)
    
    print("-" * 60)
    print("🎉 KHỞI CHẠY PIPELINE NHÁNH A THÀNH CÔNG!")
    print(f"📍 File âm thanh kết quả lưu tại: {final_audio_path}")
    print("=" * 60 + "\n")

if __name__ == "__main__":
    # Test mẫu chiều 1: Anh -> Việt
    # run_tonebridge_branch_a("tests/english_cough.wav", "output_vi.wav", direction="en-vi")
    
    # Test mẫu chiều 2: Việt -> Anh
    # run_tonebridge_branch_a("tests/vietnamese_pain.wav", "output_en.wav", direction="vi-en")
    pass

```

---

## 🚀 Kế Hoạch 3 Ngày Đầu Tiên Cho Nhóm

1. **Ngày 1:** Một bạn tạo Repo Git, copy cấu trúc thư mục này lên branch `main`.
2. **Ngày 2:** Cả 3 người kéo về máy cá nhân, checkout sang branch riêng của mình (`feature/asr`, `feature/nmt`, `feature/tts`) và hoàn thành phần code của mình dựa trên sườn sẵn có.
3. **Ngày 3:** Tạo Pull Request, merge toàn bộ code của 3 thành viên vào `main`. Chạy thử file `run_branch_a.py` để nghe thử file âm thanh được dịch ra.

*Sau khi bước này chạy thông suốt, cả nhóm sẽ cùng tiến hành bước tiếp theo là tối ưu lượng tử hóa (Quantization) và đẩy lên **Qualcomm AI Hub** để chạy trên NPU!*

```

```