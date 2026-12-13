# Added by tungbeo12111 in 2026 for AI Editor (based on CapCap by notepower2k1, Apache-2.0).
"""Pinned core runtime files that source checkouts do not contain.

The installer bundles these files, but ``bin/`` is ignored by git, so a
fresh clone runs without them and fails deep inside a workflow. Each entry
pins an upstream release asset by SHA-256 and installs it where the
pipeline already looks for it (``bin_path`` falls back to the workspace).
"""
from pathlib import Path
import hashlib
import os
import shutil
import subprocess
import tempfile
import zipfile

from runtime_paths import bin_path, join_root, subprocess_hidden_kwargs

SILERO_ID = "runtime:silero-vad"
UVR_ID = "runtime:uvr-mdx"
MPV_ID = "runtime:libmpv"
NEMOTRON_CPU_ID = "runtime:nemotron-cpu"
FFMPEG_ID = "runtime:ffmpeg"
IDS = (FFMPEG_ID, SILERO_ID, UVR_ID, MPV_ID, NEMOTRON_CPU_ID)

# FFmpeg 8.0.1 essentials (gyan.dev). Each executable is ~95 MB, too large
# to keep in the repository, so it is fetched from the original AI Editor
# repository at a fixed commit and checked by SHA-256.
_FFMPEG_BASE = ("https://raw.githubusercontent.com/notepower2k1/CapCap/"
                "0c671ca6c6cfe10f7981267b45d2f44336a3c04d/bin/ffmpeg/")
FFMPEG_FILES = {
    "ffmpeg.exe": "5af82a0d4fe2b9eae211b967332ea97edfc51c6b328ca35b827e73eac560dc0d",
    "ffprobe.exe": "192a1d6899059765ac8c39764fc3148d4e6049955956dc2029f81f4bd6a8972d",
}

NEMOTRON_VERSION = "v0.3.0"
# Files AI Editor's diarization service calls directly; the prebuilt release
# also needs its other DLLs (llama, VC runtime), so the whole bin/ is kept.
NEMOTRON_REQUIRED = ("nemo-speech.exe", "nemo_speech_asr.dll", "ggml.dll", "ggml-base.dll", "ggml-cpu.dll")

_SPECS = {
    FFMPEG_ID: dict(
        name="FFmpeg 8.0.1 (required)",
        kind="runtime",
        path=("ffmpeg", "ffmpeg.exe"),
        url=_FFMPEG_BASE + "ffmpeg.exe",
        sha256=FFMPEG_FILES["ffmpeg.exe"],
        description="Extracts audio and renders every video. ffmpeg.exe and ffprobe.exe, 190 MB.",
    ),
    SILERO_ID: dict(
        name="Silero VAD (speech detection, required)",
        kind="runtime",
        path=("silero_vad.onnx",),
        url="https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/silero_vad.onnx",
        sha256="9e2449e1087496d8d4caba907f23e0bd3f78d91fa552479bb9c23ac09cbb1fd6",
        description="Required for transcription. Splits audio at pauses before SenseVoice/Whisper. 0.6 MB.",
    ),
    UVR_ID: dict(
        name="UVR MDX-NET vocal separation (required for Clean Voice)",
        kind="runtime",
        path=("UVR-MDX-NET-Inst_HQ_3.onnx",),
        url="https://github.com/TRvlvr/model_repo/releases/download/all_public_uvr_models/UVR-MDX-NET-Inst_HQ_3.onnx",
        sha256="317554b07fe1ea5279a77f2b1520a41ea4b93432560c4ffd08792c30fddf9adc",
        description="Separates voice from background music when the audio mode is Clean. 67 MB.",
    ),
    MPV_ID: dict(
        name="libmpv video preview player (required for Quality mode)",
        kind="runtime",
        path=("mpv", "libmpv-2.dll"),
        url="https://github.com/shinchiro/mpv-winbuild-cmake/releases/download/20261210/mpv-dev-x86_64-20261210-git-afd386480c.7z",
        sha256="9f7cb0c52e4e1297aa5ab2e33fe59273b81646a8d93b9361042d8d4c875d3af5",
        member="libmpv-2.dll",
        member_sha256="0cdea144d82472c0fa7b74e6184d30cbea123d2bcad9f4f8dec9bded4fccb62a",
        description=("Plays the video preview in the Quality editor. 32 MB archive; only libmpv-2.dll is kept. "
                     "Needs the Microsoft Visual C++ 2015-2022 runtime (x64)."),
    ),
    NEMOTRON_CPU_ID: dict(
        name="Nemotron speaker detection runtime (CPU)",
        kind="diarization",
        path=("nemo_diarization", "cpu", "nemo-speech.exe"),
        url=(f"https://github.com/NVIDIA/NeMo-Speech.cpp/releases/download/{NEMOTRON_VERSION}/"
             f"nemo-speech-{NEMOTRON_VERSION.lstrip('v')}-windows-x86_64-cpu.zip"),
        sha256="4ed9740e361e4653f56c3dce7d1e81883a1c8b831c1bd7d01567fff1130b5b05",
        description=("NVIDIA NeMo-Speech.cpp runner for the Nemotron-3 speaker model. Needed with the "
                     "Nemotron-3 model to detect who is speaking. 9 MB."),
    ),
}


def _installed_path(resource_id) -> Path:
    return Path(bin_path(*_SPECS[resource_id]["path"]))


def _download_path(resource_id) -> Path:
    # Always install into the writable workspace; bin_path() checks it after
    # the bundle, so installers that ship the file keep using their copy.
    return Path(join_root("bin", *_SPECS[resource_id]["path"]))


def installed(resource_id) -> bool:
    path = _installed_path(resource_id)
    try:
        if resource_id == MPV_ID and not path.is_file():
            path = path.with_name("mpv-2.dll")
        if not path.is_file() or path.stat().st_size < 1024:
            return False
        if resource_id == NEMOTRON_CPU_ID:
            return all((path.parent / name).is_file() for name in NEMOTRON_REQUIRED)
        if resource_id == FFMPEG_ID:
            return all((path.parent / name).is_file() and (path.parent / name).stat().st_size > 1024
                       for name in FFMPEG_FILES)
        if path.suffix in (".exe", ".dll"):
            with path.open("rb") as handle:
                return handle.read(2) == b"MZ"
        return True
    except OSError:
        return False


def missing_required(*, vad=False, clean_audio=False, preview=False) -> list[tuple[str, str]]:
    """Return (resource_id, message) for core files a workflow is about to need.

    Silero is required by SenseVoice only; Whisper uses it to refine timing
    and continues without it.
    """
    wanted = [SILERO_ID] if vad else []
    if clean_audio:
        wanted.append(UVR_ID)
    if preview:
        wanted.append(MPV_ID)
    return [(rid, f'{_SPECS[rid]["name"]} is missing: {_download_path(rid)}')
            for rid in wanted if not installed(rid)]


def entries() -> list[dict]:
    result = []
    for resource_id in IDS:
        spec = _SPECS[resource_id]
        target = _download_path(resource_id)
        result.append(dict(
            id=resource_id, name=spec["name"], kind=spec["kind"],
            status="installed" if installed(resource_id) else "missing",
            target_dir=str(target.parent), expected_filename=target.name,
            download_url=spec["url"], open_url=spec["url"],
            auto_download_supported=True, description=spec["description"],
        ))
    return result


def _sha256(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def _extract_7z_member(archive: Path, member: str, destination: Path) -> Path:
    # The mpv archive uses the BCJ2 filter, which py7zr cannot read. Windows
    # 10 1803+ ships bsdtar (libarchive), which can.
    tar = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "tar.exe"
    if not tar.is_file():
        found = shutil.which("tar")
        if not found:
            raise RuntimeError("Windows tar.exe is required to unpack libmpv. Update Windows or install 7-Zip.")
        tar = Path(found)
    result = subprocess.run([str(tar), "-xf", str(archive), "-C", str(destination), member],
                            capture_output=True, text=True, timeout=300, **subprocess_hidden_kwargs())
    extracted = destination / member
    if result.returncode != 0 or not extracted.is_file():
        raise RuntimeError(f"Could not unpack {member}: {(result.stderr or result.stdout).strip()[-300:]}")
    return extracted


def _extract_nemotron(archive: Path, destination: Path) -> None:
    with zipfile.ZipFile(archive) as package:
        for info in package.infolist():
            parts = Path(info.filename).parts
            # Keep only files directly inside the release's bin/ folder; use
            # the base name so archive paths can never escape the folder.
            if info.is_dir() or len(parts) < 2 or parts[-2] != "bin":
                continue
            name = Path(parts[-1]).name
            if not name.lower().endswith((".exe", ".dll")):
                continue
            with package.open(info) as source, (destination / name).open("wb") as target:
                shutil.copyfileobj(source, target)
    missing = [name for name in NEMOTRON_REQUIRED if not (destination / name).is_file()]
    if missing:
        raise RuntimeError("Nemotron runtime archive is incomplete: " + ", ".join(missing))


def download(service, resource_id, progress_cb=None) -> None:
    spec = _SPECS[resource_id]
    target = _download_path(resource_id)
    target.parent.mkdir(parents=True, exist_ok=True)
    label = f'Downloading {spec["name"]}...'
    if resource_id == FFMPEG_ID:
        total = len(FFMPEG_FILES)
        for index, (name, digest) in enumerate(FFMPEG_FILES.items()):
            def part(percent, message, index=index):
                if progress_cb:
                    progress_cb(-1 if percent < 0 else min(99, (index * 100 + percent) // total), message)
            service._download_file(_FFMPEG_BASE + name, str(target.parent / name), part,
                                   f"Downloading {name}...", sha256=digest)
    elif resource_id in (SILERO_ID, UVR_ID):
        service._download_file(spec["url"], str(target), progress_cb, label, sha256=spec["sha256"])
    else:
        # Stage on the same volume so a failed install never replaces files.
        with tempfile.TemporaryDirectory(prefix=".capcap-runtime-", dir=target.parent.parent) as folder:
            folder = Path(folder)
            archive = folder / Path(spec["url"]).name
            service._download_file(spec["url"], str(archive), progress_cb, label, sha256=spec["sha256"])
            staged = folder / "unpacked"
            staged.mkdir()
            if progress_cb:
                progress_cb(99, f'Unpacking {spec["name"]}...')
            if resource_id == MPV_ID:
                extracted = _extract_7z_member(archive, spec["member"], staged)
                if _sha256(extracted) != spec["member_sha256"]:
                    raise RuntimeError("libmpv-2.dll failed its SHA-256 check.")
                os.replace(extracted, target)
            else:
                _extract_nemotron(archive, staged)
                for item in staged.iterdir():
                    os.replace(item, target.parent / item.name)
    if not installed(resource_id):
        raise RuntimeError(f'{spec["name"]} could not be verified after download.')
    if progress_cb:
        progress_cb(100, f'{spec["name"]} is ready.')
