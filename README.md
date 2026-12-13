<!-- Modified by tungbeo12111 in 2026 for AI Editor (based on CapCap by notepower2k1, Apache-2.0). -->
# <img src="assets/ai_editor_icon.png" style="width: 5%; height: auto;"> AI Editor

[English](README_en.md) | [Tiếng Việt](README.md)

> **AI Editor** là bản phái sinh (fork) của [CapCap](https://github.com/notepower2k1/CapCap) do notepower2k1 phát triển, phát hành theo Apache License 2.0. AI Editor không liên kết và không được tác giả CapCap bảo trợ. Danh sách thay đổi so với bản gốc nằm trong [NOTICE](NOTICE).

<p align="center">
  <a href="https://github.com/tungbeo12111/AI-Editor/releases"><img src="https://img.shields.io/github/v/release/tungbeo12111/AI-Editor?style=flat-square&color=blue" alt="Latest Release"></a>
  <a href="https://github.com/tungbeo12111/AI-Editor/releases"><img src="https://img.shields.io/github/downloads/tungbeo12111/AI-Editor/total?style=flat-square&logo=github&color=2ea44f" alt="Downloads"></a>
  <a href="https://github.com/tungbeo12111/AI-Editor/stargazers"><img src="https://img.shields.io/github/stars/tungbeo12111/AI-Editor?style=flat-square&color=gold" alt="Stars"></a>
  <a href="https://github.com/tungbeo12111/AI-Editor/issues"><img src="https://img.shields.io/github/issues/tungbeo12111/AI-Editor?style=flat-square&color=orange" alt="Open Issues"></a>
  <a href="https://github.com/tungbeo12111/AI-Editor/issues?q=is%3Aissue+is%3Aclosed"><img src="https://img.shields.io/github/issues-closed/tungbeo12111/AI-Editor?style=flat-square&color=purple" alt="Closed Issues"></a>
  <a href="https://github.com/tungbeo12111/AI-Editor/blob/main/LICENSE"><img src="https://img.shields.io/github/license/tungbeo12111/AI-Editor?style=flat-square" alt="License"></a>
</p>

**AI Editor** là ứng dụng biên tập và bản địa hóa video tất-cả-trong-một dành cho Windows. Giúp tự động hóa toàn bộ quy trình: nhận diện giọng nói, dịch thuật AI, lồng tiếng tự nhiên, chỉnh sửa lớp phủ và xuất video hoàn chỉnh.

---

## ✨ Điểm nổi bật

* **[Bố cục video](docs/video-layout.md):** Hook + phụ đề, tiêu đề + part, khung điện ảnh; nền màu/ảnh/nền mờ, bo góc và đổ bóng, lưu theo project.
* **[Bộ nhớ series](docs/series-memory.md):** Dùng lại hồ sơ nhân vật, xưng hô và thuật ngữ giữa các tập; gợi ý nhân vật theo giọng để kiểm tra và xác nhận.

* 🔄 **Quy trình 5 bước trực quan:** Chuẩn bị → Chép lời (STT / OCR) → Dịch AI → Lồng tiếng (TTS) → Xuất video.
* 🗂️ **Quality / Performance:** Chọn editor đầy đủ hoặc giao diện frame tĩnh cho video dài. Performance có hàng đợi chạy tuần tự, lưu cấu hình từng video và cho phép xuất video riêng khi cần hoặc tự xuất sau xử lý.
* 📱 **Giao diện tự thích ứng (16:9 & 9:16):** Tự động nhận diện và tối ưu bố cục chuyên biệt cho video ngang (YouTube, Phim) hoặc video dọc (TikTok, Shorts, Reels).
* 🧠 **Dịch thuật AI chuẩn ngữ cảnh & xưng hô:** Tích hợp Gemini 2.5, GPT-4o, DeepSeek, Ollama (offline) cùng Google/Bing Dịch. Tự động phân tích quan hệ nhân vật và cho phép góp ý xưng hô bằng lời.
* 🎙️ **Lồng tiếng & Tách nhạc nền thông minh:** Hỗ trợ ElevenLabs TTS (chất lượng phòng thu), Piper (offline), Edge TTS, CapCut TTS và VieNeu TTS (nhân bản giọng). Tự động tách giọng gốc và giữ trọn nhạc nền (BGM).
* 🎬 **Biên tập Timeline đa tầng chuyên nghiệp:** Chỉnh sửa phụ đề trực quan, thêm Logo, Làm mờ (Blur), Mặt nạ (Mask), Văn bản (Text). Cho phép tạo lại giọng đọc tức thì cho từng câu vừa sửa.
* ⚡ **Xuất video siêu tốc:** Tự chọn bộ mã hóa phù hợp NVIDIA NVENC, Intel Quick Sync, AMD AMF hoặc CPU; hỗ trợ xuất riêng file âm thanh (Voice, BGM, Mix) hoặc xuất sang dự án **CapCut Draft** để dựng tiếp.

---

## 📚 Tài liệu chi tiết

* 📖 [Hướng dẫn sử dụng](docs/how-to-use.md)
* 🗂️ [Quality, Performance và hàng đợi video](docs/performance-mode.md)
* 💻 [Yêu cầu hệ thống và tài nguyên](docs/requirements.md)
* 🛠️ [Chạy từ mã nguồn](docs/run-from-source.md)
* ⚙️ [Công nghệ sử dụng](docs/technical-stack.md)
* 📁 [Cấu trúc dự án](docs/project-structure.md)
* 📋 [Ghi chú phát hành (Release Notes)](release.md)
* 🎙️ [Chọn CapCut Web / PC cho STT và TTS](docs/capcut-web-pc.md)
* 💬 [Chế độ phụ đề video và song ngữ](docs/subtitle-presentation.md)
* 🧠 [Bộ nhớ series và gợi ý nhân vật](docs/series-memory.md)
* 🔄 [Tiếp tục dịch](docs/translation-recovery.md) và [khôi phục tạo giọng](docs/tts-recovery.md)

---

### 🛠️ Chạy từ mã nguồn

Bản clone từ git không có model và thư viện trong `bin/`, `models/`. Cần Python 3.12+, sau đó chạy `scripts\setup_resources.py --download` để tải và kiểm tra đủ thành phần bắt buộc. Xem [hướng dẫn chạy từ mã nguồn](docs/run-from-source.md).

---

### 💡 Khắc phục sự cố trình phát xem trước video (MPV)

Chế độ **Quality** sử dụng **libmpv** để xem trước video mượt mà và chuẩn xác từng khung hình. **Performance** dùng frame tĩnh, không khởi tạo trình phát MPV:
* **Yêu cầu Visual C++:** `libmpv-2.dll` yêu cầu **Microsoft Visual C++ 2015–2022 Redistributable (x64)** (phiên bản >= 14.20).
* **Nếu MPV không khởi động được:** Chạy file cài đặt có sẵn tại `installer\vc_redist.x64.exe` hoặc tải trực tiếp từ [Microsoft Visual C++ Redistributable (x64)](https://aka.ms/vs/17/release/vc_redist.x64.exe).

---

## 💬 Hỗ trợ & Phản hồi

Nếu bạn gặp lỗi hoặc có ý tưởng cải tiến tính năng mới:
- 🐛 **Báo lỗi:** Mở một [Issue mới](https://github.com/tungbeo12111/AI-Editor/issues/new) và kèm theo ảnh chụp màn hình/log lỗi.
- 💡 **Đóng góp ý tưởng:** Thảo luận tại mục [Discussions](https://github.com/tungbeo12111/AI-Editor/discussions) hoặc tạo feature request.
- ⭐ **Ủng hộ dự án:** Đừng quên để lại **1 Star** nếu công cụ này hữu ích với bạn!


## 📄 Giấy phép

AI Editor được phát hành theo **Apache License 2.0**. Xem chi tiết tại [LICENSE](LICENSE).
Bản quyền thư viện và thành phần bên thứ ba (FFmpeg, MPV, Piper, …): [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md).
