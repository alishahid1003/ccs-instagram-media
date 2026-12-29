# Reels queue = Marketing Bot memory (Reels)

One Reel per day: `YYYY-MM-DD/reel.mp4` (1080x1920, H.264, ~10-15 s) + `cover.jpg` + `caption.txt` (no CTA; added at posting).
TIME TEST: on Dec 30, Jan 1, Jan 3 and Jan 5 the Reel goes out at 7 PM ET and the feed post at 12:37 PM ET (SWAP_DAYS in offline_poster.py).
Posted every day at 12:37 PM ET by Offline Jarvis (`offline_poster.py reel`, GitHub Actions) — whether Claude is up or down.
Made with `.github/scripts/make_feed.py` (`render_reel`). Keep 35 days ahead. If empty: `reels/spare/`, then re-use a Reel older than 30 days from `posted/`.

Since Dec 22, 2026: make every new Reel with `render_kinetic` (`.github/scripts/make_kinetic.py`) and follow `skills/CCS-RULES.md`.
