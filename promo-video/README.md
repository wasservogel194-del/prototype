# EcoFeed (إيكوفيد) — promo video

- `ecofeed-promo.mp4` — 45 s, 1920×1080, 30 fps, with synthesized background music.
- `promo.html` — the animation (open in a browser for a live preview). Texts are plain HTML, easy to edit.
- `make.sh` — re-renders the MP4: `./make.sh ecofeed-promo.mp4 "📞 0555 00 00 00"` (2nd argument = optional contact line on the final scene). Needs Node + Playwright, Python + numpy, ffmpeg.
- Fonts: Tajawal (SIL Open Font License).
