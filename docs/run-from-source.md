<!-- Added by tungbeo12111 in 2026 for AI Editor (based on CapCap by notepower2k1, Apache-2.0). -->
# Chạy AI Editor từ mã nguồn

Bản cài đặt (`AIEditor_Setup.exe` / file zip trong [Releases](https://github.com/tungbeo12111/AI-Editor/releases))
đã có sẵn mọi model và thư viện. Bản clone từ git **không có** các file lớn trong
`bin/` và `models/`, nên cần tải chúng trước khi chạy. Nếu thiếu, AI Editor sẽ dừng
giữa chừng với các lỗi như *Silero VAD model is missing*, *Phát xem trước thất bại*
hoặc *Nemotron runtime is missing*.

## 1. Cài Python 3.12 và thư viện

AI Editor cần **Python 3.12 trở lên**; Python 3.11 báo `SyntaxError` khi mở app.

```powershell
git clone https://github.com/tungbeo12111/AI-Editor.git
cd AI-Editor
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-local.txt
```

Nếu dùng [uv](https://docs.astral.sh/uv/): `uv venv --python 3.12 .venv` rồi
`uv pip install --python .venv\Scripts\python.exe -r requirements-local.txt`.

Lưu ý: `requirements-local.txt` ghim `av<19`. PyAV 19 bỏ tham số
`metadata_errors` mà faster-whisper còn dùng, gây lỗi
`open() got an unexpected keyword argument 'metadata_errors'`.

## 2. Kiểm tra và tải tài nguyên

```powershell
.venv\Scripts\python.exe scripts\setup_resources.py
.venv\Scripts\python.exe scripts\setup_resources.py --download
```

Lệnh đầu chỉ báo cáo. Lệnh thứ hai tải các thành phần bắt buộc:

| Thành phần | Thư mục | Dùng cho | Nguồn |
| --- | --- | --- | --- |
| SenseVoice | `models/sensevoice/` | Chép lời mặc định | `Hacht/CapCapResource` |
| Silero VAD | `bin/silero_vad.onnx` | Cắt âm thanh trước khi chép lời | sherpa-onnx release |
| UVR MDX-NET Inst HQ 3 | `bin/UVR-MDX-NET-Inst_HQ_3.onnx` | Tách giọng / nhạc nền (chế độ Clean) | UVR model repo |
| libmpv-2.dll | `bin/mpv/` | Xem trước video ở chế độ Quality | shinchiro/mpv-winbuild-cmake |

Mỗi file được kiểm tra SHA-256 trước khi cài; bản tải dở dang không bao giờ ghi đè
file đang dùng. Có thể tải thêm phần tuỳ chọn:

```powershell
.venv\Scripts\python.exe scripts\setup_resources.py --download --with voices diarization series
```

| Nhóm | Nội dung |
| --- | --- |
| `voices` | Đủ 25 giọng Piper tiếng Việt (`piper-new.zip`, 1,5 GB). Nếu chỉ có vài giọng, Quản lý tài nguyên hiện *Thiếu một phần*. |
| `voices-en` | Giọng Piper tiếng Anh |
| `diarization` | Model Nemotron-3 và runtime CPU NeMo-Speech.cpp để nhận diện người nói |
| `series` | Model ERes2Net gợi ý cùng nhân vật giữa các tập |
| `gpu` | Gói CUDA 12.8 cho GPU NVIDIA |
| `vieneu` | Model VieNeu-TTS và kiểm tra thư viện `vieneu` |

Tất cả các mục trên cũng có trong app: **Quản lý tài nguyên → Thành phần bắt buộc**.
Trước khi chạy chép lời, AI Editor kiểm tra Silero (và UVR khi chọn Clean) và chỉ đúng
mục cần tải thay vì báo lỗi giữa chừng.

### VieNeu-TTS

Gói `vieneu` yêu cầu `onnxruntime` bản CPU, xung đột với `onnxruntime-gpu`
củan AI Editor, nên phải cài không kèm phụ thuộc:

```powershell
.venv\Scripts\python.exe -m pip install --no-deps vieneu==3.8.7 sea-g2p kaldi-native-fbank
```

## 3. Chạy

```powershell
.\run_local_client.bat
```

`libmpv-2.dll` cần **Microsoft Visual C++ 2015–2022 Redistributable (x64)**
(`installer\vc_redist.x64.exe`). Dịch bằng Gemini/ChatGPT Web cần cài extension
trong `browser_extension/` ([hướng dẫn](../browser_extension/README.md)).

## Kiểm thử

```powershell
.venv\Scripts\python.exe -m pip install pytest
.venv\Scripts\python.exe -m pytest tests\test_runtime_resources.py -q
```
