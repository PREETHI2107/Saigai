# Saigai — current state

Status: current
Owner: Project Lead (Saigai)
Verified: 2026-12-29 · M1 demo build · `assembleDebug`, `testDebugUnitTest` (12 tests) and `lintDebug` succeed with JDK 17 / SDK 35 / Gradle 8.11.1 · not yet verified on a physical device
Scope: What is implemented, what is not, and what blocks each milestone. The contract is [`docs/decisions/DESIGN_DOC_B1.md`](docs/decisions/DESIGN_DOC_B1.md).

## Milestones

| Milestone | State | Evidence or gap |
| --- | --- | --- |
| M0 — Scope and dataset readiness | **open** | 20-phrase shortlist drafted in `app/src/main/res/raw/phrases.json` with `review_status: pending-isl-and-tamil-native-review`. No ISL or native-Tamil sign-off, no data-collection protocol, no starter dataset. |
| M1 — Android app and Quick Cards foundation | **built, device-verification pending** | `python scripts/check_m1.py` passes including all 40 bundled audio clips and a no-secrets scan. `./build-debug.sh` produced `app-arm64-v8a-debug.apk` (52 MB) and `app-x86_64-debug.apk` (85 MB, `org.yazhi.saigai` 0.1.0-m1). `./gradlew :app:testDebugUnitTest` passes 12 tests; `lintDebug` reports 0 errors. APK badging shows CAMERA (plus the generated DYNAMIC_RECEIVER permission) as the only permissions, no INTERNET, camera feature not required. All 40 `phrase_*.mp3` clips are packaged in the APK. |
| M2 — On-device sign recognition | **input stage built, classifier blocked** | Live CameraX preview + camera flip run on an Android 15 x86_64 emulator. MediaPipe Hand Landmarker (bundled `hand_landmarker.task`, CPU delegate) initialises and analyses frames. **No phrase classifier exists**: it requires the M0 dataset, which has not been collected or ISL-reviewed, so no gesture is mapped to a phrase. See "M2 partial" below. |
| M3 — Speech-to-text | **open** | Mic button is a disabled placeholder; no STT engine, no `RECORD_AUDIO` permission. |
| M4 — MVP verification | **open** | No benchmark device, no test report, no rollback switch beyond the manual Quick Cards tab. |
| M5 — Controlled field pilot | **open** | Not scheduled; depends on M4 gate. |

## What the emulator run proved (Android 15, x86_64)

Installed and exercised on an emulator, screenshots captured at `/tmp`-equivalent local paths:

- App launches, no crash, no ANR.
- Quick Cards render all 20 phrases; Tamil glyphs correct including two-part `கொ`.
- Tap card → caption surface → TTS. logcat shows `ta-IN` synthesis dispatched, then `en-IN`, proving the "Both" sequencing chains through `UtteranceProgressListener`.
- Camera permission: rationale → system dialog → grant → live preview ("Camera running"); revoke → rationale + "Camera off", Quick Cards still works.
- Camera flip rebinds the lens without crashing.
- Hand tracking initialises (`No hand in frame.`) with no JNI/link error.

Not proven: hand **detection** accuracy or the skeleton drawing (no hand can be placed in front of an emulated camera here), real-device performance, audio intelligibility.

## M2 partial — what exists and what does not

Built: `ui/CameraPreview.kt` (CameraX preview + `ImageAnalysis`), `cam/HandTracker.kt` (MediaPipe Hand Landmarker, 21 landmarks per hand, LIVE_STREAM, CPU), `ui/HandSkeleton.kt` (skeleton renderer), real confidence readout from the presence score.

## Sarvam integration (build-time)

`scripts/generate_phrase_audio.py` calls Sarvam AI Text-to-Speech (`bulbul:v3`: `ta-IN` speaker `kavitha`, `en-IN` speaker `shubh`) once per phrase and writes 40 MP3 clips into `app/src/main/res/raw/`. `tts/PhraseSpeaker.kt` plays those bundled clips offline (Tamil then English in Both mode) and keeps Android native TTS as a fallback if a clip is missing. The Sarvam key is read from `.env`/environment on the developer machine only; it is git-ignored, never in the APK, and `scripts/check_m1.py` fails if an `sk_` token is found in tracked text. Runtime remains 100% offline: no `INTERNET` permission.

Missing, and deliberately not faked: the 30-frame sliding buffer, the quantised TFLite LSTM/1D-CNN classifier, the >0.80 phrase threshold and the 1.2 s debounce. Those need the M0 dataset. The screen says so instead of guessing a phrase.

Two build facts found the hard way and now guarded:

- MediaPipe's transitive Firebase `datatransport` **silently merged `INTERNET` and `ACCESS_NETWORK_STATE`** into the APK. Both are now stripped with `tools:node="remove"`, and `scripts/check_m1.py` fails if a merged manifest ever regains them.
- MediaPipe ships OpenCV + JNI libraries for four ABIs (~160 MB). `splits.abi` limits builds to `arm64-v8a` (52.7 MB) and `x86_64` (85.7 MB). There is no longer a single universal `app-debug.apk`.

## Known limitations of the M1 tree

1. **Not run on a physical device.** Emulator only: no latency measurement, no audio intelligibility check, no thermal behaviour. The device checklist in `docs/guides/BUILD_AND_RUN.md#device-checks` is unexecuted.
2. **Two dependency-pin warnings stand.** lint prefers newer `androidx.core` / `androidx.activity` releases than the versions this build was verified against; bumping them is a deliberate, separate change.
3. **Tamil rendering unverified on device.** System Noto Sans Tamil is assumed; the five glyph geometries in the `tamil-localization` skill have not been eyeballed on hardware.
4. **Bundled Sarvam clips remove the Tamil-voice dependency.** All 20 cards now play committed Tamil/English MP3s offline, so a device without a Tamil TTS pack still speaks Tamil. Android TTS remains only as a fallback if a clip is missing. Bundled playback has not yet been listened to on a physical device.
5. **Two-way speech is unimplemented.** The mic button is disabled. Using Android's `SpeechRecognizer` was rejected because it delegates to a separate service that may transmit audio, which would falsify the offline claim; the frozen doc requires bundled Vosk/Whisper instead.
5. **Phrase wording is provisional.** Not reviewed by an ISL contributor or native Tamil reviewer (M0).

## Next move

Run M0 phrase review in parallel with a device build of M1: install the debug APK on the baseline 4GB device, then walk the checks in [`docs/guides/BUILD_AND_RUN.md`](docs/guides/BUILD_AND_RUN.md#device-checks) and record results here.
