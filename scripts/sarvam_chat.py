#!/usr/bin/env python3
"""Smoke test: one Sarvam chat completion call.

Reads SARVAM_API_KEY from the environment, falling back to `.env` at the repo
root. The key is never printed, logged, or written anywhere.

Usage: python scripts/sarvam_chat.py
Exit code 0 = reply printed, 1 = key missing or call failed.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

from sarvamai import SarvamAI

MODEL = "sarvam-105b-conversations"
ENV_FILE = Path(__file__).resolve().parent.parent / ".env"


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


def main() -> int:
    load_env(ENV_FILE)

    api_key = os.environ.get("SARVAM_API_KEY", "").strip()
    if not api_key:
        print(
            "SARVAM_API_KEY is not set. Paste your key into .env "
            f"({ENV_FILE}) and re-run.",
            file=sys.stderr,
        )
        return 1

    client = SarvamAI(api_subscription_key=api_key)
    try:
        response = client.chat.completions(
            model=MODEL,
            messages=[
                {"role": "user", "content": "Reply in one short sentence with a friendly greeting."}
            ],
        )
    except Exception as exc:
        # Report the failure without letting the key reach the traceback surface.
        print(f"Call failed: {type(exc).__name__}: {exc}".replace(api_key, "***"), file=sys.stderr)
        return 1

    print(response.choices[0].message.content)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
