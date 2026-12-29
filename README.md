# Saigai (சைகை)

An offline, on-device Android bridge that turns isolated Indian Sign Language (ISL) gestures into spoken Tamil and English, and turns the hearing person's speech back into large Tamil/English captions. Built for hospital and bank counters in Tamil Nadu towns where interpreters are absent and indoor mobile data is unreliable.

- **Scope:** v1.0 MVP, 20 high-priority hospital/bank/emergency/general phrases, Android only.
- **Non-goals:** continuous ISL grammar, iOS/desktop/web, medical or legal advice.
- **Offline by construction:** the app declares no `INTERNET` permission and no analytics dependency. Nothing leaves the device.

The frozen design contract is [`docs/decisions/DESIGN_DOC_B1.md`](docs/decisions/DESIGN_DOC_B1.md). Live status is [`CONTEXT.md`](CONTEXT.md); the doc index is [`docs/README.md`](docs/README.md).

## Sarvam products and models used

- **Sarvam AI Text-to-Speech — Bulbul v3 (`bulbul:v3`)** is used at build time by [`scripts/generate_phrase_audio.py`](scripts/generate_phrase_audio.py) to synthesise all 20 phrases in Tamil (`ta-IN`, speaker `kavitha`) and Indian English (`en-IN`, speaker `shubh`). The 40 MP3 clips are committed in `app/src/main/res/raw/phrase_<id>_{ta,en}.mp3` and bundled in the APK, so the phone always has a clear Tamil voice — even budget devices with no offline Tamil TTS pack — while runtime stays 100% offline.
- **Sarvam chat (`sarvam-105b-conversations`)** is available through [`scripts/sarvam_chat.py`](scripts/sarvam_chat.py) as an optional API-access smoke test. It is not part of the Android runtime.
- **API key handling:** `SARVAM_API_KEY` is read from the environment or a local, git-ignored `.env`; no key is committed to the repository. `scripts/check_m1.py` fails the check if an `sk_` token appears in tracked source.

## What exists today

Milestone **M1 — Android app and Quick Cards foundation** is implemented:

| Piece | Where |
| --- | --- |
| 20-phrase bilingual catalog (hospital 8, bank 5, emergency 4, general 3) | `app/src/main/res/raw/phrases.json` |
| Bundle-ready Tamil + English phrase audio generated with Sarvam Bulbul v3 | `app/src/main/res/raw/phrase_*.mp3` |
| App shell, tab + language toggle (தமிழ் / ஆங்கிலம் / Both) | `app/src/main/java/org/yazhi/saigai/ui/SaigaiApp.kt` |
| Quick Cards with category chips and tap-to-speak | `ui/QuickCardsScreen.kt` |
| Live Bridge screen: camera permission flow, high-contrast captions, replay | `ui/LiveBridgeScreen.kt` |
| Live CameraX preview + front/rear flip | `ui/CameraPreview.kt` |
| On-device MediaPipe hand landmarks (21 points/hand) + skeleton + real confidence | `cam/HandTracker.kt`, `ui/HandSkeleton.kt` |
| Offline audio playback (bundled Sarvam clips, "Both" sequencing, Android TTS fallback) | `tts/PhraseSpeaker.kt` |
| UI strings in English and Tamil | `res/values/strings.xml`, `res/values-ta/strings.xml` |
| Static checks (catalog, audio clips, string parity, no-INTERNET, no secrets, manifest) | `scripts/check_m1.py` |

Not built yet: **ISL phrase classification** (needs the uncollected M0 dataset — the app says so rather than guessing), speech-to-text (M3), pilot build (M4/M5).

## How to run

Prerequisites: JDK 17, Android SDK platform 35, Python 3.10+ only if you want to regenerate audio.

```bash
git clone https://github.com/moonknight1025/Saigai.git
cd Saigai
python scripts/fetch_hand_model.py   # one-off: 7.8 MB MediaPipe model into assets/
python scripts/check_m1.py           # static checks; no Android SDK needed
./build-debug.sh                     # Windows: build-debug.bat; pins JDK 17
```

Prebuilt demo APK (arm64 phone, ~52 MB): [v0.1.0-demo release](https://github.com/moonknight1025/Saigai/releases/tag/v0.1.0-demo).

Set `ANDROID_HOME` (or `sdk.dir` in `local.properties`) before building. Then install the phone APK:

```bash
adb install -r app/build/outputs/apk/debug/app-arm64-v8a-debug.apk
```

Per-ABI APKs (MediaPipe bundles OpenCV, so there is no universal APK): `app-arm64-v8a-debug.apk` (~53 MB) is the physical-phone demo build, `app-x86_64-debug.apk` (~86 MB) is for the x86_64 emulator.

Optional — regenerate the Sarvam audio clips (only needed if the phrase catalog changes):

```bash
pip install -r requirements.txt
# put SARVAM_API_KEY=... in .env (git-ignored) or the environment
python scripts/generate_phrase_audio.py --force
```

### Verify

```bash
./gradlew :app:testDebugUnitTest     # 12 JVM unit tests
./gradlew :app:lintDebug             # Android lint: 0 errors expected
python scripts/check_m1.py           # also checks all 40 audio clips + no secrets
```

Wraps in `build-debug.sh` / `build-debug.bat` pin JDK 17 because Gradle 8.11.1 / AGP 8.7.3 cannot run on this machine's default JDK 25. Last verified build: 2026-12-29, JDK 17.0.21.1, Android SDK 35 (build-tools 35.0.0), Gradle 8.11.1. APK permissions after merge: `CAMERA` only — `INTERNET` is stripped with `tools:node="remove"` because MediaPipe's Firebase transport adds it. Device verification steps (Tamil glyphs, audio, latency) are in [`docs/guides/BUILD_AND_RUN.md`](docs/guides/BUILD_AND_RUN.md#device-checks); see `CONTEXT.md` for what was actually proven.

## Privacy and review status

- No camera frames, hand landmarks, or audio are written to disk or transmitted. `scripts/check_m1.py` fails if an `INTERNET` permission appears.
- Sarvam is called only during offline asset generation on a developer machine, never by the app.
- Phrase wording and ISL gesture definitions are **pending** sign-off by qualified ISL contributors and a native Tamil reviewer (M0). Until then, treat the catalog as provisional translation, not validated output.

## Repo layout

```text
app/src/main/          Android app (Kotlin, Jetpack Compose, Material 3)
scripts/               Static checks, Sarvam audio generation, model fetch
docs/                  Frozen design contract, build guide, demo script
.github/ISSUE_DRAFTS/  Milestone issues M0–M5, ready to post
```
