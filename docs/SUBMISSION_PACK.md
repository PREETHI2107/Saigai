# Saigai — final submission pack

Status: current
Owner: Project Lead (Saigai)
Verified: 2026-12-29
Scope: Copy-paste answers, links, and the pre-submit checklist for the Sarvam final submission form. Personal emails stay in the form, not in this public repo.

## Form fields

**Submission URL:** https://tally.so/r/GeLR4p
**Deadline:** Dec 29, 11:59 PM IST

### Team

- One submission per team.
- Add every member's name and email. Known git identities in this repo's history:
  - `VPookieee <preebhava1@gmail.com>` (commit author)
  - `moonknight1025 <supriyapadmashini@gmail.com>` (current maintainer / push author)
  - Repo owner: `PREETHI2107` — confirm their name and email and add them too.
- **Do not commit emails here.** Copy them from the Tally form side only.

### Project

- **Name:** Saigai (சைகை)
- **One-line pitch:** Offline, on-device Android bridge that turns isolated Indian Sign Language phrases into spoken Tamil and English for hospital and bank counters.
- **Track:** Open Initiative (confirm against the track you registered for on the hackathon page).
- **Sarvam products/models used:** Sarvam AI Text-to-Speech — Bulbul v3 (`bulbul:v3`, `ta-IN` + `en-IN`) to pre-generate all 40 bundled phrase audio clips; optional smoke test with Sarvam chat (`sarvam-105b-conversations`) in `scripts/sarvam_chat.py`. Runtime is offline; Sarvam is used at build time.
- **GitHub repo:** https://github.com/moonknight1025/Saigai (upstream: https://github.com/PREETHI2107/Saigai — the fork carries the latest Sarvam audio build because `moonknight1025` has no push access to upstream)
- **Live link:** not a web app — native offline Android app. Demo APK: https://github.com/moonknight1025/Saigai/releases/tag/v0.1.0-demo (arm64-v8a, ~52 MB). Say "Android APK — no web live link" if the form requires a URL.
- **Demo video:** record using [`DEMO_SCRIPT.md`](DEMO_SCRIPT.md), upload (YouTube unlisted or Drive with public view), paste the link.

### Short description (paste-ready)

> Saigai (சைகை) is an offline Android bridge for Deaf and hard-of-hearing people at hospital and bank counters in Tamil Nadu towns. Its Quick Cards speak 20 high-priority hospital, bank, emergency and general phrases in Tamil and English, with audio pre-generated using Sarvam AI Bulbul v3 TTS and bundled in the APK so it works in airplane mode even on phones with no Tamil voice pack. The Live Bridge screen adds a CameraX preview and on-device MediaPipe hand tracking (21 landmarks) as the input stage for ISL recognition; phrase classification is honestly marked pending the ISL-reviewed dataset rather than faked. The app declares no INTERNET permission, stores nothing, and sends no frames or audio anywhere.

## Pre-submit checks

1. **Demo video is about 2 minutes** and shows the problem, the solution, and the app running (Quick Cards with audio in airplane mode, language toggle, camera + hand landmarks).
2. **Public repo links open in a private window** — test https://github.com/moonknight1025/Saigai and its README with no GitHub login.
3. **README states:** what it does, how to run it, and which Sarvam products/models are used.
4. **No API keys or passwords in the code or git history.** Verified: `.env` is git-ignored, `git log --all` has no key, `scripts/check_m1.py` rejects `sk_` tokens.
5. **Latest build is pushed** to the public default branch (`feat/saigai-demo-ready`) and `python scripts/check_m1.py` passes.
6. **APK live artifact:** published at https://github.com/moonknight1025/Saigai/releases/tag/v0.1.0-demo — confirm the link opens in a private window.
7. **Test account:** not applicable for an offline Android app; note this in the form's live-link field.
8. **Form team details:** every member's name and email entered (see above for known identities to confirm).
9. **Submit before Dec 29, 11:59 PM IST.** Do not wait for the last hour.
