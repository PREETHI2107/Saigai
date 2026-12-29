# Saigai — 2-minute demo video script

Status: current
Owner: Project Lead (Saigai)
Verified: 2026-12-29 · M1 demo build
Scope: Shot list and narration for the Sarvam final-submission demo video (~2:00). Record the real app, not slides.

## Before recording

- Use the physical phone build `app-arm64-v8a-debug.apk`, or the x86_64 emulator build.
- Put the phone in **airplane mode** and mention it — the app has no `INTERNET` permission.
- Open Quick Cards once and pre-select Both language so the first tap is instant.
- Have the Tamil and English audio audible in the recording. If no physical phone is available, record the emulator and state that honestly.
- Keep the repo tab open at `README.md` for the last 10 seconds.

## Shot list

| Time | Screen | Narration |
| --- | --- | --- |
| 0:00–0:15 | Talking head or title card: **Saigai (சைகை)** | "Deaf people in Tamil Nadu towns face a wall at hospital and bank counters: staff don't know Indian Sign Language, interpreters aren't there, and cloud translation apps fail on weak indoor data." |
| 0:15–0:30 | App launch, Live Bridge screen | "Saigai is an offline Android bridge. It runs entirely on the phone: no internet permission, no frames uploaded, nothing stored." |
| 0:30–0:55 | Quick Cards → Hospital → tap **எனக்கு மருத்துவர் வேண்டும்** | "The 20 highest-priority hospital, bank, emergency and general phrases are Quick Cards. Tap one and it speaks Tamil and English. The audio was pre-generated with **Sarvam AI Bulbul v3 TTS** and bundled in the APK, so it works in airplane mode even on phones with no Tamil voice pack." |
| 0:55–1:15 | Toggle தமிழ் → English → Both; tap Bank card (e.g. **நான் பணம் எடுக்க வேண்டும்**) | "Language toggle switches output instantly. Tamil first, then English, or either alone — all from bundled clips, no network." |
| 1:15–1:40 | Live Bridge → Allow camera → show live preview, flip camera, hand in frame | "The live bridge uses CameraX and on-device MediaPipe Hand Landmarker to track 21 hand points and draw the skeleton — the input stage for ISL recognition. Phrase classification is deliberately not faked yet: it needs the reviewed ISL dataset, so the app says so and points to Quick Cards." |
| 1:40–1:55 | Back to Quick Cards, airplane mode visible, tap **நன்றி** | "Everything you saw ran offline with CAMERA as the only permission. The repo has the build steps, 40 Sarvam-generated clips, 12 passing unit tests and static checks that fail if INTERNET or a secret ever enters the code." |
| 1:55–2:00 | Repo README + public URL | "Saigai — சைகை. Built for Tamil Nadu counters. Thank you." |

## Honest claims checklist

Say only what is true at recording time:

- M1 (Quick Cards, bilingual UI, bundled Sarvam audio, camera preview, hand landmarks) is real.
- ISL phrase recognition is **not** trained yet; do not show a recognised sign.
- Speech-to-text (M3) is a disabled placeholder; do not press it as if it works.
- If recording on an emulator, say "emulator" instead of "phone".
