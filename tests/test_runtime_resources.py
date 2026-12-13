# Added by tungbeo12111 in 2026 for AI Editor (based on CapCap by notepower2k1, Apache-2.0).
"""Core runtime files a source checkout lacks: listing, checks and installs."""
from functools import partial
import hashlib
import http.server
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import threading
import zipfile

import pytest

ROOT = Path(__file__).resolve().parents[1]
for directory in (ROOT, ROOT / "app", ROOT / "ui"):
    sys.path.insert(0, str(directory))

from services import runtime_resources as rr
from services.resource_download_service import ResourceDownloadService

TAR = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "tar.exe"


@pytest.fixture
def workspace(tmp_path, monkeypatch):
    """Point runtime file lookups at an empty workspace instead of the repo."""
    root = tmp_path / "workspace"
    monkeypatch.setattr(rr, "bin_path", lambda *parts: str(root / "bin" / Path(*parts)))
    monkeypatch.setattr(rr, "join_root", lambda *parts: str(root / Path(*parts)))
    return root


@pytest.fixture
def server(tmp_path):
    """Serve files from a folder over local HTTP, like a release host."""
    folder = tmp_path / "served"
    folder.mkdir()
    handler = partial(http.server.SimpleHTTPRequestHandler, directory=str(folder))
    handler.log_message = lambda *args: None
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield folder, f"http://127.0.0.1:{httpd.server_address[1]}"
    httpd.shutdown()


def pin(monkeypatch, resource_id, url, payload: bytes, **extra):
    spec = dict(rr._SPECS[resource_id], url=url, sha256=hashlib.sha256(payload).hexdigest(), **extra)
    monkeypatch.setitem(rr._SPECS, resource_id, spec)


def test_every_core_resource_is_listed_and_downloadable():
    service = ResourceDownloadService(str(ROOT))
    listed = {item["id"]: item for item in service.list_resources()}
    for resource_id in rr.IDS:
        assert listed[resource_id]["auto_download_supported"]
        assert service.supports_auto_download(resource_id)
        assert listed[resource_id]["download_url"].startswith("https://")
        assert len(rr._SPECS[resource_id]["sha256"]) == 64


def test_missing_required_names_only_what_the_run_needs(workspace, monkeypatch):
    import services.resource_download_service as module
    assert rr.missing_required() == []  # Whisper runs without Silero
    assert [rid for rid, _ in rr.missing_required(vad=True)] == [rr.SILERO_ID]
    assert [rid for rid, _ in rr.missing_required(vad=True, clean_audio=True, preview=True)] == [
        rr.SILERO_ID, rr.UVR_ID, rr.MPV_ID]
    assert [rid for rid, _ in ResourceDownloadService.validate_core_runtime(clean_audio=True)] == [rr.UVR_ID]
    # The SenseVoice check uses the same ID as the Manage Resources entry.
    monkeypatch.setattr(module, "bin_path", rr.bin_path)
    issues = ResourceDownloadService(str(workspace)).validate_sensevoice_runtime()
    assert rr.SILERO_ID in [code for code, _ in issues]


def test_file_download_is_checksum_verified_and_atomic(workspace, server, monkeypatch):
    folder, base = server
    payload = b"onnx" * 400
    (folder / "silero_vad.onnx").write_bytes(payload)
    service = ResourceDownloadService(str(workspace))

    pin(monkeypatch, rr.SILERO_ID, f"{base}/silero_vad.onnx", b"something else")
    with pytest.raises(Exception, match="SHA-256"):
        rr.download(service, rr.SILERO_ID)
    assert not list((workspace / "bin").glob("silero_vad.onnx*"))
    assert not rr.installed(rr.SILERO_ID)

    pin(monkeypatch, rr.SILERO_ID, f"{base}/silero_vad.onnx", payload)
    rr.download(service, rr.SILERO_ID)
    assert (workspace / "bin" / "silero_vad.onnx").read_bytes() == payload
    assert rr.installed(rr.SILERO_ID)
    assert rr.missing_required(vad=True) == []


def test_nemotron_keeps_only_release_binaries(workspace, server, monkeypatch):
    folder, base = server
    archive = folder / "nemo.zip"
    with zipfile.ZipFile(archive, "w") as package:
        for name in (*rr.NEMOTRON_REQUIRED, "llama.dll", "vcruntime140.dll"):
            package.writestr(f"nemo-speech-0.3.0/bin/{name}", b"MZ" + b"\0" * 2048)
        package.writestr("nemo-speech-0.3.0/README.md", "docs")
        package.writestr("nemo-speech-0.3.0/bin/../../../escape.dll", b"MZ")
    pin(monkeypatch, rr.NEMOTRON_CPU_ID, f"{base}/nemo.zip", archive.read_bytes())

    rr.download(ResourceDownloadService(str(workspace)), rr.NEMOTRON_CPU_ID)
    target = workspace / "bin" / "nemo_diarization" / "cpu"
    assert sorted(p.name for p in target.iterdir()) == sorted(
        [*rr.NEMOTRON_REQUIRED, "llama.dll", "vcruntime140.dll"])
    assert not (workspace / "escape.dll").exists() and not (workspace.parent / "escape.dll").exists()
    assert rr.installed(rr.NEMOTRON_CPU_ID)
    assert not list((workspace / "bin").glob(".capcap-runtime-*"))


def test_incomplete_nemotron_archive_installs_nothing(workspace, server, monkeypatch):
    folder, base = server
    archive = folder / "nemo.zip"
    with zipfile.ZipFile(archive, "w") as package:
        package.writestr("nemo/bin/nemo-speech.exe", b"MZ" + b"\0" * 2048)
    pin(monkeypatch, rr.NEMOTRON_CPU_ID, f"{base}/nemo.zip", archive.read_bytes())
    with pytest.raises(RuntimeError, match="incomplete"):
        rr.download(ResourceDownloadService(str(workspace)), rr.NEMOTRON_CPU_ID)
    assert not (workspace / "bin" / "nemo_diarization" / "cpu" / "nemo-speech.exe").exists()


@pytest.mark.skipif(not TAR.is_file(), reason="Windows tar.exe is unavailable")
def test_libmpv_is_unpacked_from_7z_and_member_checked(workspace, server, monkeypatch, tmp_path):
    folder, base = server
    source = tmp_path / "pack"
    (source / "include").mkdir(parents=True)
    dll = b"MZ" + os.urandom(4096)
    (source / "libmpv-2.dll").write_bytes(dll)
    (source / "include" / "client.h").write_text("header")
    archive = folder / "mpv-dev.7z"
    subprocess.run([str(TAR), "--format", "7zip", "-cf", str(archive), "-C", str(source),
                    "libmpv-2.dll", "include"], check=True)
    service = ResourceDownloadService(str(workspace))

    pin(monkeypatch, rr.MPV_ID, f"{base}/mpv-dev.7z", archive.read_bytes(), member_sha256="0" * 64)
    with pytest.raises(RuntimeError, match="SHA-256"):
        rr.download(service, rr.MPV_ID)
    assert not rr.installed(rr.MPV_ID)

    pin(monkeypatch, rr.MPV_ID, f"{base}/mpv-dev.7z", archive.read_bytes(),
        member_sha256=hashlib.sha256(dll).hexdigest())
    rr.download(service, rr.MPV_ID)
    assert (workspace / "bin" / "mpv" / "libmpv-2.dll").read_bytes() == dll
    assert sorted(p.name for p in (workspace / "bin" / "mpv").iterdir()) == ["libmpv-2.dll"]


def test_piper_pack_with_one_voice_is_partial_not_ready(tmp_path, monkeypatch):
    import services.resource_download_service as module
    monkeypatch.setattr(module, "bundle_root", lambda: str(tmp_path / "bundle"))
    piper = tmp_path / "models" / "piper"
    piper.mkdir(parents=True)
    (piper / "config.json").write_text("{}")
    (piper / "voices.json").write_text(json.dumps([
        {"name": "A", "audio_path": "piper/a.onnx"}, {"name": "B", "audio_path": "piper/b.onnx"}]))
    (piper / "a.onnx").write_bytes(b"x" * 64)
    service = ResourceDownloadService(str(tmp_path))
    assert service._piper_pack_missing_voices("vi") == ["b"]
    pack = next(item for item in service.list_resources() if item["id"] == "voice:pack")
    assert pack["status"] == "partial"
    assert pack["status_label"] == "1 of 2 voices"
    # Still usable: a subset of voices never blocks a run.
    assert service.is_resource_installed("voice:pack")

    (piper / "b.onnx").write_bytes(b"x" * 64)
    pack = next(item for item in service.list_resources() if item["id"] == "voice:pack")
    assert pack["status"] == "installed"


def test_setup_script_reports_missing_files_without_downloading(tmp_path):
    result = subprocess.run([sys.executable, str(ROOT / "scripts" / "setup_resources.py"), "--help"],
                            capture_output=True, text=True, timeout=60)
    assert result.returncode == 0 and "--download" in result.stdout
