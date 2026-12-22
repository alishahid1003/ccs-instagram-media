# Feed queue = Marketing Bot memory

One feed flyer per day: `YYYY-MM-DD.jpg` (1080x1350) + `YYYY-MM-DD.txt` (caption, no CTA — the CTA is added when posting).

- Claude bots post today's file when they run (Windsor), then move it to `posted/`.
- If Claude is down, Offline Jarvis (`.github/scripts/offline_poster.py feed`, 7:47 PM ET) posts it instead.
- The Marketing Bot keeps this folder filled at least 30 days ahead and checks `content-memory.json` so topics don't repeat within 30 days.
- If the queue is ever empty, Offline Jarvis uses `feed/spare/`, then re-uses the oldest flyer from `posted/` (older than 30 days). It never stops.

Since Dec 22, 2026: follow `skills/CCS-RULES.md` for every headline and caption.
