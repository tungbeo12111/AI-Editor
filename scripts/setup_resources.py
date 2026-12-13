# Added by tungbeo12111 in 2026 for AI Editor (based on CapCap by notepower2k1, Apache-2.0).
"""Check and download the resources a source checkout of AI Editor needs.

The Windows installer bundles these files; a git clone does not, because
``bin/`` and ``models/`` are not versioned. Run from the repository root:

    .venv\\Scripts\\python.exe scripts\\setup_resources.py            # report
    .venv\\Scripts\\python.exe scripts\\setup_resources.py --download # fetch required
    .venv\\Scripts\\python.exe scripts\\setup_resources.py --download --with voices diarization

Every download uses the same code path as Manage Resources in the app, so
files are SHA-256 checked where a checksum is pinned and land where the
app looks for them.
"""
from pathlib import Path
import argparse
import importlib.util
import os
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "app"), str(ROOT)]

# Required for the default pipeline (SenseVoice -> translate -> Piper ->
# export) and the Quality editor preview.
REQUIRED = [
    "runtime:ffmpeg",
    "sensevoice:model",
    "runtime:silero-vad",
    "runtime:uvr-mdx",
    "runtime:libmpv",
]
OPTIONAL_GROUPS = {
    "voices": ["voice:pack"],                       # all Vietnamese Piper voices, 1.5 GB
    "voices-en": ["voice:pack-en"],
    "diarization": ["diarization:model", "runtime:nemotron-cpu"],
    "series": ["speaker_identity:model"],           # cross-episode voice suggestions
    "gpu": ["cuda:whisper"],                        # NVIDIA only, about 600 MB
    "vieneu": ["voice:vieneu"],
}
# Python packages that cannot live in requirements-local.txt: VieNeu pins
# the CPU onnxruntime, which would replace onnxruntime-gpu.
NO_DEPS_PACKAGES = {"vieneu": "vieneu==3.8.7", "sea_g2p": "sea-g2p", "kaldi_native_fbank": "kaldi-native-fbank"}


def _progress(percent, message=""):
    text = f"\r  {message}" if percent < 0 else f"\r  [{percent:3d}%] {message}"
    print(text[:110].ljust(110), end="", flush=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--download", action="store_true", help="download what is missing")
    parser.add_argument("--with", dest="extra", nargs="*", default=[], choices=sorted(OPTIONAL_GROUPS),
                        help="also handle these optional groups")
    args = parser.parse_args()
    if sys.version_info < (3, 12):
        print("AI Editor needs Python 3.12 or later (found %s)." % sys.version.split()[0])
        return 2

    os.chdir(ROOT)
    from services.resource_download_service import ResourceDownloadService

    service = ResourceDownloadService(str(ROOT))
    names = {item["id"]: item for item in service.list_resources()}
    wanted = REQUIRED + [rid for group in args.extra for rid in OPTIONAL_GROUPS[group]]
    failures = 0

    for rid in wanted:
        item = names.get(rid, {})
        label = item.get("name", rid)
        status = item.get("status", "installed" if service.is_resource_installed(rid) else "missing")
        if status == "installed":
            print(f"OK       {label}")
            continue
        note = f" ({item['status_label']})" if item.get("status_label") else ""
        print(f"{status.upper():8} {label}{note}")
        if not args.download:
            failures += 1
            continue
        try:
            service.download_resource(rid, _progress)
            print()
            print(f"  installed {label}")
        except Exception as exc:  # report and continue with the rest
            print()
            print(f"  FAILED {label}: {exc}")
            failures += 1

    if "vieneu" in args.extra:
        missing = [spec for module, spec in NO_DEPS_PACKAGES.items() if importlib.util.find_spec(module) is None]
        if missing:
            print("MISSING  VieNeu Python packages. Install with:")
            print(f"  .venv\\Scripts\\python.exe -m pip install --no-deps {' '.join(missing)}")
            failures += 1

    if failures and not args.download:
        print("\nRun again with --download to fetch the missing files.")
    elif not failures:
        print("\nAll checked resources are ready.")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
