#!/usr/bin/env python3
"""M1 static checks for Saigai.

The Android SDK is not required. These checks cover the M1 acceptance criteria that
can be verified without a device:

  * the phrase catalog is well formed, unique, bilingual, and covers all four categories
  * every UI string exists in both values/ and values-ta/ with the same keys
  * every R.string.<name> used from Kotlin is defined
  * the manifest declares CAMERA and does NOT declare INTERNET (design doc §6)
  * resources and the manifest are well-formed XML

They do NOT prove the app builds, that Tamil glyphs shape correctly on a device, or
that TTS voices exist. Those are device checks and are listed in docs/guides/BUILD_AND_RUN.md.

Usage: python scripts/check_m1.py
Exit code 0 = all checks pass, 1 = at least one check failed.
"""

from __future__ import annotations

import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "app" / "src" / "main" / "res"
CATALOG = RES / "raw" / "phrases.json"
STRINGS_EN = RES / "values" / "strings.xml"
STRINGS_TA = RES / "values-ta" / "strings.xml"
MANIFEST = ROOT / "app" / "src" / "main" / "AndroidManifest.xml"
KOTLIN_DIR = ROOT / "app" / "src" / "main" / "java"
MERGED_MANIFESTS = sorted(
    (ROOT / "app" / "build" / "intermediates" / "merged_manifests").glob("*/*/*/AndroidManifest.xml")
)
ANDROID_NS = "{http://schemas.android.com/apk/res/android}"
TOOLS_NS = "{http://schemas.android.com/tools}"
BANNED_PERMISSIONS = {
    "android.permission.INTERNET": "design doc §6 requires on-device only",
    "android.permission.ACCESS_NETWORK_STATE": "nothing may inspect the network",
    "com.google.android.gms.permission.AD_ID": "no advertising ID, ever",
    "android.permission.RECORD_AUDIO": "belongs to M3; no STT code exists yet",
}

CATEGORIES = {"hospital", "bank", "emergency", "general"}
TAMIL_RANGE = re.compile(r"[\u0B80-\u0BFF]")
FAILURES: list[str] = []


def fail(message: str) -> None:
    FAILURES.append(message)


def check(condition: bool, message: str) -> None:
    if not condition:
        fail(message)


def load_strings(path: Path) -> dict[str, str]:
    tree = ET.parse(path)
    return {
        element.attrib["name"]: (element.text or "")
        for element in tree.getroot().findall("string")
    }


def check_xml() -> None:
    for path in (STRINGS_EN, STRINGS_TA, MANIFEST):
        try:
            ET.parse(path)
        except ET.ParseError as error:
            fail(f"{path.relative_to(ROOT)}: not well-formed XML: {error}")


def check_string_parity() -> None:
    en = load_strings(STRINGS_EN)
    ta = load_strings(STRINGS_TA)

    only_en = sorted(set(en) - set(ta))
    only_ta = sorted(set(ta) - set(en))
    check(not only_en, f"strings missing from values-ta/strings.xml: {only_en}")
    check(not only_ta, f"strings missing from values/strings.xml: {only_ta}")
    check(en.get("app_name") != ta.get("app_name"), "Tamil and English app_name are identical")

    for key, value in ta.items():
        check(
            bool(TAMIL_RANGE.search(value)),
            f"values-ta string '{key}' has no Tamil characters: {value!r}",
        )
    # Tamil localisation rule: never build sentences by concatenating fragments, so
    # no Tamil string may be a bare placeholder interpolation.
    for key, value in ta.items():
        check(
            value.replace("%1$s", "").strip() != "",
            f"values-ta string '{key}' is only a placeholder",
        )


def check_catalog() -> list[dict]:
    raw = json.loads(CATALOG.read_text(encoding="utf-8"))
    phrases = raw.get("phrases", [])
    check(raw.get("version") == 1, f"phrases.json version is {raw.get('version')}, expected 1")
    check(
        15 <= len(phrases) <= 20,
        f"phrase count {len(phrases)} is outside the 15-20 scope of design doc §3",
    )
    check(
        raw.get("review_status", "").startswith("pending"),
        "review_status must stay 'pending...' until M0 sign-off lands",
    )

    seen: dict[str, int] = {}
    counts = {category: 0 for category in CATEGORIES}
    for entry in phrases:
        key = entry.get("id", "")
        seen[key] = seen.get(key, 0) + 1
        check(bool(re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", key)), f"phrase id not kebab-case: {key!r}")
        category = entry.get("category")
        check(category in CATEGORIES, f"{key}: unknown category {category!r}")
        if category in counts:
            counts[category] += 1
        for field in ("ta", "en"):
            check(bool(entry.get(field, "").strip()), f"{key}: empty '{field}'")
        check(
            bool(TAMIL_RANGE.search(entry.get("ta", ""))),
            f"{key}: 'ta' contains no Tamil characters: {entry.get('ta')!r}",
        )
        check(
            not TAMIL_RANGE.search(entry.get("en", "")),
            f"{key}: 'en' contains Tamil characters: {entry.get('en')!r}",
        )
    duplicates = sorted(key for key, count in seen.items() if count > 1)
    check(not duplicates, f"duplicate phrase ids: {duplicates}")

    empty = sorted(category for category, count in counts.items() if count == 0)
    check(not empty, f"categories with no phrases: {empty}")
    return phrases


def check_string_references() -> None:
    defined = set(load_strings(STRINGS_EN))
    referenced: set[str] = set()
    for source in KOTLIN_DIR.rglob("*.kt"):
        referenced.update(re.findall(r"R\.string\.([a-z0-9_]+)", source.read_text(encoding="utf-8")))
    missing = sorted(referenced - defined)
    check(not missing, f"R.string references with no definition: {missing}")

    unused = sorted(defined - referenced)
    if unused:
        print(f"note: defined but unreferenced strings: {unused}")


def check_phrase_audio(phrases: list[dict]) -> None:
    """Every phrase must ship a Tamil and English Sarvam-generated clip.

    The clips are produced at build time by scripts/generate_phrase_audio.py and
    bundled in res/raw, so playback stays offline with no INTERNET permission.
    """
    raw_dir = RES / "raw"
    for phrase in phrases:
        phrase_id = phrase.get("id", "")
        stem = phrase_id.replace("-", "_")
        for lang in ("ta", "en"):
            path = raw_dir / f"phrase_{stem}_{lang}.mp3"
            if not path.is_file():
                fail(f"missing bundled audio clip: {path.relative_to(ROOT)}")
                continue
            data = path.read_bytes()
            check(len(data) > 512, f"audio clip too small: {path.relative_to(ROOT)} ({len(data)} bytes)")
            check(
                data.startswith(b"ID3") or (len(data) > 1 and data[0] == 0xFF and (data[1] & 0xE0) == 0xE0),
                f"audio clip is not MP3: {path.relative_to(ROOT)}",
            )


def check_no_secrets() -> None:
    """No Sarvam key (or other sk_ token) may appear in source, scripts, or docs."""
    secret = re.compile(r"sk_[A-Za-z0-9_]{16,}")
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        parts = set(path.relative_to(ROOT).parts)
        if parts & {".git", ".gradle", "build", "__pycache__"} or path.name == ".env":
            continue
        if path.suffix.lower() in {".png", ".jpg", ".webp", ".mp3", ".task", ".jar", ".apk"}:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        if secret.search(text):
            fail(f"possible secret token in {path.relative_to(ROOT)}")


def check_manifest() -> None:
    text = MANIFEST.read_text(encoding="utf-8")
    permissions = manifest_permissions(MANIFEST)
    check(
        "android.permission.CAMERA" in permissions,
        "manifest must declare android.permission.CAMERA",
    )
    check(
        "android.permission.INTERNET" not in permissions,
        "manifest must not declare INTERNET: design doc §6 requires on-device only",
    )
    check(
        "com.google.android.gms.permission.AD_ID" not in permissions,
        "manifest must not declare the advertising ID permission",
    )
    check(
        "android.permission.RECORD_AUDIO" not in permissions,
        "RECORD_AUDIO belongs to M3; adding it before the STT code exists misstates capability",
    )
    check(
        'android:required="false"' in text and "camera.any" in text,
        "camera hardware must stay optional so Quick Cards works on camera-less devices",
    )


def manifest_permissions(path: Path) -> set[str]:
    """Permissions a manifest actually grants.

    Elements carrying tools:node="remove" are directives to strip a permission a
    dependency merged in — they mean the opposite of granted, so they are skipped.
    """
    tree = ET.parse(path)
    return {
        element.attrib.get(f"{ANDROID_NS}name")
        for element in tree.getroot().findall("uses-permission")
        if element.attrib.get(f"{TOOLS_NS}node") != "remove"
    }


def check_merged_manifest() -> None:
    """Check the *merged* manifest produced by a build.

    The source manifest cannot catch a permission that a dependency merges in.
    MediaPipe did exactly that: it silently added INTERNET and ACCESS_NETWORK_STATE
    through Firebase datatransport, and the app kept claiming to be offline while
    holding a network permission. Only runs when a build output exists.
    """
    if not MERGED_MANIFESTS:
        print("note: no merged manifest yet, run ./build-debug.sh to enable that check")
        return
    for manifest in MERGED_MANIFESTS:
        permissions = manifest_permissions(manifest)
        variant = manifest.parent.name
        for permission, reason in BANNED_PERMISSIONS.items():
            check(
                permission not in permissions,
                f"merged manifest ({variant}) declares {permission}: {reason}",
            )
        check(
            "android.permission.CAMERA" in permissions,
            f"merged manifest ({variant}) must still declare CAMERA",
        )


def main() -> int:
    check_xml()
    check_string_parity()
    phrases = check_catalog()
    check_phrase_audio(phrases)
    check_no_secrets()
    check_string_references()
    check_manifest()
    check_merged_manifest()

    print(f"phrase catalog: {len(phrases)} phrases, version 1")
    for category in sorted(CATEGORIES):
        count = sum(1 for phrase in phrases if phrase.get("category") == category)
        print(f"  {category:10} {count}")

    if FAILURES:
        print(f"\nFAILED ({len(FAILURES)}):")
        for failure in FAILURES:
            print(f"  - {failure}")
        return 1
    print("\nOK: M1 static checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
