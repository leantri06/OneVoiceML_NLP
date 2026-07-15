# Từ điển 2 chiều để chuẩn hóa thuật ngữ y tế
GLOSSARY_EN_TO_VI = {
    "dyspnea": "khó thở",
    "chest pain": "đau ngực",
    "cardiac arrest": "ngưng tim",
    "triage": "phân loại bệnh nhân",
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
    """
    Hậu xử lý text sau khi dịch để ép từ điển chuyên ngành.
    direction: 'en-vi' hoặc 'vi-en'
    """
    processed_text = translated_text.lower()
    
    if direction == "en-vi":
        for en_term, vi_term in GLOSSARY_EN_TO_VI.items():
            processed_text = processed_text.replace(en_term, vi_term)
    elif direction == "vi-en":
        for vi_term, en_term in GLOSSARY_VI_TO_EN.items():
            processed_text = processed_text.replace(vi_term, en_term)
            
    return processed_text.capitalize()