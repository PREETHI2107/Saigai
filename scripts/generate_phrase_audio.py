#!/usr/bin/env python3
"""Pre-generate Saigai phrase audio with Sarvam AI Text-to-Speech (Bulbul v3).

Runtime on the phone is 100% offline (no INTERNET permission). Sarvam is used at
build time only: each of the 20 catalogue phrases is synthesised once in Tamil
and English and committed as `app/src/main/res/raw/phrase_<id>_{ta,en}.mp3`, so
the APK always has a Tamil voice even on devices with no offline Tamil TTS pack.

Reads SARVAM_API_KEY from the environment, falling back to `.env` at the repo
root. The key is never printed, logged, or committed.

Usage:
    python scripts/generate_phrase_audio.py            # skip clips already present
    python scripts/generate_phrase_audio.py --force    # regenerate every clip

Exit code 0 = all clips present, 1 = key missing, a call failed, or output invalid.
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import sys
from pathlib import Path

from sarvamai import SarvamAI

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "app" / "src" / "main" / "res" / "raw" / "phrases.json"
OUT_DIR = ROOT / "app" / "src" / "main" / "res" / "raw"
ENV_FILE = ROOT / ".env"

MODEL = "bulbul:v3"
VOICES = {
    "ta": {"language_code": "ta-IN", "speaker": "kavitha"},
    "en": {"language_code": "en-IN", "speaker": "shubh"},
}


def load_env(path: Path) -> None:
    """Load KEY=VALUE lines from .env. A real environment variable wins."""
    if not path.is_file():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        os.environ.setdefault(key.strip(), value.strip().strip("'\""))


def clip_name(phrase_id: str, lang: str) -> str:
    return f"phrase_{phrase_id.replace('-', '_')}_{lang}.mp3"


def looks_like_mp3(data: bytes) -> bool:
    """Accept an ID3 tag or a raw MPEG frame sync (Sarvam returns MP3 frames)."""
    return data.startswith(b"ID3") or (len(data) > 1 and data[0] == 0xFF and (data[1] & 0xE0) == 0xE0)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true", help="regenerate clips that already exist")
    args = parser.parse_args()

    load_env(ENV_FILE)
    api_key = os.environ.get("SARVAM_API_KEY", "").strip()
    if not api_key:
        print(
            "SARVAM_API_KEY is not set. Put it in .env "
            f"({ENV_FILE}) or the environment and re-run.",
            file=sys.stderr,
        )
        return 1

    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    phrases = catalog.get("phrases", [])
    if not phrases:
        print(f"ERROR: no phrases in {CATALOG}", file=sys.stderr)
        return 1

    client = SarvamAI(api_subscription_key=api_key)
    generated = 0
    for phrase in phrases:
        phrase_id = phrase["id"]
        for lang in ("ta", "en"):
            out_path = OUT_DIR / clip_name(phrase_id, lang)
            if out_path.is_file() and out_path.stat().st_size > 0 and not args.force:
                continue
            text = phrase[lang]
            voice = VOICES[lang]
            try:
                response = client.text_to_speech.convert(
                    text=text,
                    language_code=voice["language_code"],
                    speaker=voice["speaker"],
                    model=MODEL,
                    output_audio_codec="mp3",
                )
                audio = base64.b64decode(response.audios[0])
            except Exception as exc:
                # Redact the key if an exception message ever echoes it.
                message = f"{type(exc).__name__}: {exc}".replace(api_key, "***")
                print(f"ERROR: {phrase_id} ({lang}): {message}", file=sys.stderr)
                return 1
            if not looks_like_mp3(audio):
                print(f"ERROR: {phrase_id} ({lang}): response is not MP3 audio", file=sys.stderr)
                return 1
            out_path.write_bytes(audio)
            generated += 1
            print(f"wrote {out_path.relative_to(ROOT)} ({len(audio)} bytes)")

    missing = [
        clip_name(phrase["id"], lang)
        for phrase in phrases
        for lang in ("ta", "en")
        if not (OUT_DIR / clip_name(phrase["id"], lang)).is_file()
    ]
    if missing:
        print(f"ERROR: missing clips after generation: {missing}", file=sys.stderr)
        return 1
    print(f"OK: {len(phrases) * 2} clips present ({generated} generated this run)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
