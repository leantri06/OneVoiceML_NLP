Nhánh A (**Meaning**) được thiết kế với mục tiêu cao nhất là: **Đảm bảo độ chính xác tối đa của nội dung dịch thuật (intelligibility/accuracy)**.

Vì môi trường phòng cấp cứu (ER) cực kỳ ồn ào (tiếng còi, tiếng máy đo nhịp tim, tiếng người nói xen lẫn), nếu đưa trực tiếp âm thanh thô vào model dịch, AI sẽ bị "loạn" và dịch sai lệch hoàn toàn. Do đó, nhánh A sẽ đi theo một quy trình xử lý cực kỳ nghiêm ngặt và "bạo lực" về mặt âm thanh để lọc sạch tạp âm trước khi dịch.

Dưới đây là chi tiết từng nhiệm vụ (tương ứng với từng block trong sơ đồ kiến trúc) mà nhóm ML/NLP của bạn cần thực hiện cho Nhánh A:

---

## 📋 Chi tiết các nhiệm vụ trong Nhánh A

### 1. Phối hợp nhận luồng âm thanh "Denoise bạo lực" (Aggressive Denoising)

* **Nhiệm vụ:** Nhánh A sử dụng một bộ lọc nhiễu cực mạnh (như NAFNet-style denoiser chạy trên NPU Hexagon). Bộ lọc này do nhóm **Sound & Speech** phát triển và tối ưu phần thuật toán.
* **Vai trò của bạn:** Bạn cần làm việc với nhóm Speech để nhận file âm thanh đầu ra đã được lọc sạch bong tạp âm này.
* **Lưu ý:** Bộ lọc mạnh này sẽ làm méo tiếng bệnh nhân, làm mất đi cảm xúc (prosody), nhưng điều đó không quan trọng ở Nhánh A. Ở đây, chúng ta chỉ cần **chữ sạch** để dịch cho đúng.

---

### 2. Nhận diện giọng nói (ASR - Automatic Speech Recognition)

* **Nhiệm vụ:** Chuyển đổi file âm thanh đã lọc sạch ở trên thành văn bản tiếng Anh.
* **Model sử dụng:** **Whisper-small** (được tối ưu hóa/quantize về dạng INT8/INT4 để chạy trên NPU Snapdragon).
* **Thử thách ML/NLP:** Giọng nói của bệnh nhân trong phòng cấp cứu có thể bị ngọng, run rẩy, đứt hơi hoặc khó phát âm (dysarthria). Bạn cần cấu hình và đánh giá sai số (WER/CER - Word/Character Error Rate) của Whisper trên các tập dữ liệu giọng nói khó này để đảm bảo model không nhận diện sai từ khóa y tế.

---

### 3. Dịch máy chuyên ngành Y tế (NMT - Neural Machine Translation)

* **Nhiệm vụ:** Dịch đoạn văn bản tiếng Anh vừa nhận diện được sang tiếng Việt (EN $\rightarrow$ VN).
* **Model sử dụng:** **Opus-MT** (phiên bản `Helsinki-NLP/opus-mt-en-vi`) chạy trên NPU.
* **Tích hợp Từ điển lâm sàng (Clinical Glossary):** Đây là nhiệm vụ thuần NLP của bạn. Bạn phải viết code để ép model dịch đúng các thuật ngữ y tế quan trọng (như dịch đúng tên triệu chứng, tên bệnh) thay vì dịch word-by-word một cách ngớ ngẩn.

---

### 4. Chuyển văn bản thành giọng nói (TTS - Text-to-Speech)

* **Nhiệm vụ:** Chuyển văn bản tiếng Việt đã dịch thành file âm thanh phát ra loa.
* **Model sử dụng:** **Piper** (bản chạy trên NPU Hexagon).
* **Điểm mấu chốt:** File âm thanh này ban đầu sẽ ở dạng giọng đọc trung tính (flat/robot). Sau đó, nó sẽ được chuyển qua cho nhóm **Sound & Speech** để họ "áp" phần cảm xúc (prosody envelope) lấy từ Nhánh B vào. Kết quả cuối cùng là một câu tiếng Việt được phát ra bằng **giọng đọc có tông điệu lo lắng/khẩn cấp y hệt như bệnh nhân nói ban đầu**!

---

## 🛠️ Phân chia công việc cụ thể cho 3 thành viên ML/NLP

Để dự án chạy nhanh nhất, các bạn nên chia việc như sau:

| Thành viên | Nhiệm vụ chính | Output cần đạt |
| --- | --- | --- |
| **Thành viên 1** | **ASR (Whisper-small)** | Viết script nhận audio `.wav` $\rightarrow$ trả ra text tiếng Anh. Tìm hiểu cách test WER/CER. |
| **Thành viên 2** | **NMT (Opus-MT) & Glossary** | Viết script nhận text EN $\rightarrow$ trả ra text VN chuẩn y tế. Xây dựng file JSON chứa từ điển thuật ngữ. |
| **Thành viên 3** | **TTS (Piper)** | Chạy thử nghiệm Piper phát ra tiếng Việt từ text. Chuẩn bị sẵn cổng kết nối để truyền giọng đọc này cho nhóm Speech lồng cảm xúc. |

> 💡 **Cả 3 thành viên** sau khi làm xong phần code chạy được trên máy tính (local) sẽ cùng nhau nghiên cứu công cụ **Qualcomm AI Hub** để nén (quantize) và biên dịch (compile) model của mình lên NPU. Đây là phần "ăn điểm" nhất của cuộc thi nên cả nhóm cần tập trung hỗ trợ nhau!