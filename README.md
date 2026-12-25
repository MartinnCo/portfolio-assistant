# Portfolio assistant

Backend cho ô "Ask about my work" trên https://martinnco.github.io. Nhận câu hỏi tiếng Anh, tìm trong nội dung portfolio và trả về trích đoạn kèm link. Không dùng LLM, không gọi API ngoài, không lưu câu hỏi.

## Cách hoạt động

1. `scripts/export_kb.py` đọc `src/content/` của Portfolio Website, ghi ra `kb/source/`. Phần bổ sung viết tay nằm ở `kb/source/extra/`.
2. `scripts/build_index.py` chia đoạn, tính vector, ghi `kb/build/`. Gặp từ cấm hoặc mẫu số điện thoại thì dừng.
3. Lúc chạy, `retrieval/everyday.py` nhận các câu đời thường ("Who is Huy?", "What are his strengths?") và trả thẳng mục có sẵn; "Martin" được hiểu là Huy. Các câu khác đi tiếp: `retrieval/relevance.py` loại câu không liên quan tới Huy, công việc, kỹ năng, dự án, học vấn hay liên hệ. Phần còn lại được xếp hạng bằng BM25 và vector (model2vec `potion-base-8M`, giấy phép MIT, nằm sẵn trong `models/`), gộp bằng Reciprocal Rank Fusion. Điểm thấp thì trả câu fallback.

## Quét từ cấm

`python scripts/scan_terms.py` quét mọi file git theo dõi, chạy trước mỗi commit. `build_index.py` quét riêng `kb/source/`.

Chỉ một ngoại lệ: `models/**/tokenizer.json`. Đây là từ điển công khai của model (29.528 mục, bên thứ ba soạn) nên có chứa từ thông thường trùng danh sách. Mọi file khác, kể cả file khác trong `models/`, vẫn bị quét.

## Chạy ở máy

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
$env:ASSISTANT_DEV = "1"
.venv\Scripts\python -m flask --app wsgi run --port 5000
```

`ASSISTANT_DEV=1` cho phép gọi từ `http://localhost:4321`. Không đặt biến này trên server.

## Cập nhật kiến thức

Portfolio Website phải nằm cạnh thư mục này (hoặc dùng `--site`, `--terms`).

```powershell
.venv\Scripts\python scripts\export_kb.py
.venv\Scripts\python scripts\build_index.py
.venv\Scripts\python scripts\eval.py
.venv\Scripts\python -m pytest
```

## API

`POST /api/ask` với `{"q": "..."}` (JSON, tối đa 300 ký tự), trả `{"answers": [{"title", "section", "url", "excerpt", "matches"}], "suggestions": [...], "fallback": false}`. `GET /health` để kiểm tra server.

Giới hạn 10 câu mỗi phút và 100 câu mỗi ngày cho mỗi địa chỉ, chỉ đếm trong bộ nhớ.

| Biến môi trường    | Việc                                                                                        |
| ------------------ | ------------------------------------------------------------------------------------------- |
| `ASSISTANT_DEV`    | `1` để cho phép localhost khi phát triển                                                    |
| `CLIENT_IP_HEADER` | Header chứa địa chỉ người xem do chính nơi host đặt, ví dụ `X-Real-IP`. Để trống khi chạy ở máy |

## Deploy lên PythonAnywhere (giai đoạn 5, tự làm)

Làm sau khi repo này đã có trên GitHub (kèm thư mục `models/`). Thay `<user>` bằng tên tài khoản PythonAnywhere.

1. Tạo tài khoản miễn phí tại https://www.pythonanywhere.com. Gói miễn phí có 1 web app, 512 MB ổ đĩa.
2. Mở **Consoles → Bash**, chạy từng dòng. Chọn Python 3.13 (hoặc bản mới nhất có sẵn, từ 3.12 trở lên):

   ```bash
   git clone https://github.com/MartinnCo/portfolio-assistant.git
   cd portfolio-assistant
   python3.13 -m venv .venv
   .venv/bin/pip install --no-cache-dir -r requirements.txt
   du -sh ~
   ```

   Chỉ cài `requirements.txt`; `requirements-dev.txt` dành cho máy cá nhân.

3. Mở **Web → Add a new web app → Manual configuration**, chọn đúng bản Python ở bước 2.
4. Trong trang **Web**, điền **Source code** `/home/<user>/portfolio-assistant` và **Virtualenv** `/home/<user>/portfolio-assistant/.venv`.
5. Bấm vào file **WSGI configuration file**, xóa hết và dán:

   ```python
   import os
   import sys

   os.environ["CLIENT_IP_HEADER"] = "X-Real-IP"
   os.environ["OPENBLAS_NUM_THREADS"] = "1"
   sys.path.insert(0, "/home/<user>/portfolio-assistant")

   from wsgi import application
   ```

6. Bấm **Reload**, rồi thử:

   ```bash
   curl https://<user>.pythonanywhere.com/health
   curl -X POST https://<user>.pythonanywhere.com/api/ask -H "Content-Type: application/json" -d '{"q": "Has he used Power BI?"}'
   ```

7. Ở Portfolio Website, đặt `PUBLIC_ASSISTANT_URL=https://<user>.pythonanywhere.com` (GitHub: **Settings → Secrets and variables → Actions → Secrets**), rồi chạy lại workflow deploy.

**Gia hạn mỗi tháng.** Web app miễn phí hết hạn sau 1 tháng. Đặt lịch nhắc vào trang **Web** để gia hạn. Khi hết hạn, widget báo "offline" và hiện email.

**Khi nội dung site đổi:** làm mục "Cập nhật kiến thức" ở trên, commit, push, rồi trên PythonAnywhere chạy `git pull` và bấm **Reload**.

Nguồn: [Free Accounts Features](https://help.pythonanywhere.com/pages/FreeAccountsFeatures/), [Disk Quota](https://help.pythonanywhere.com/pages/DiskQuota/). Header `X-Real-IP` lấy từ [diễn đàn PythonAnywhere](https://www.pythonanywhere.com/forums/topic/1917/); sau khi deploy nên hỏi nhanh 11 câu để chắc giới hạn theo từng người vẫn chạy.
