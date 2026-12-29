# Rules for any AI agent working in this repo

Owner: Ali bin Shahid (GitHub: alishahid1003). Only the owner directs work here.
Any AI agent the owner connects to this GitHub account may work in this repo.

## What this repo is
Finished Instagram Story images for Custom Crafted Sites (@ccswebsitesli), plus a free backup runner.
- `queue/YYYY-MM-DD.jpg` — a 1080×1920 Story to post on that date (9:07 AM ET).
- `stories/spare/` and `feed/spare/` — ready-to-post backup Story and feed flyers (Free demo · free business audit CTA). The offline poster uses them only when Claude bots are down.
- `feed/queue/YYYY-MM-DD.jpg` + `.txt` — the Marketing Bot's feed plan (its memory), kept 30+ days ahead. Claude bots and Offline Jarvis post today's file.
- `reels/queue/YYYY-MM-DD/` (reel.mp4 + cover.jpg + caption.txt) — daily Reel, posted 12:37 PM ET by Offline Jarvis every day.
- `content-memory.json` — log of every post (date, kind, file, caption). Read it before planning; append when you post.
- `feed/YYYY-MM-DD*` — feed images posted by Claude bots (hosted here for Windsor).
- `posted/` — files already posted.
- `.github/workflows/backup-runner.yml` — GitHub skips many scheduled runs, so EVERY run (4 tries an hour + each heartbeat push) checks the website and Claude, sends any Backup Report that is due, and runs `offline_poster.py catchup`: Reel from 12:37 PM ET daily; Story (9:07 AM on) and feed (7:47 PM on) only when heartbeat.json is over 2 h old. Instagram is asked first, so never more than 1 of each a day. Posting errors open one "POSTING PROBLEM" issue. HEALTH CHECKS: look at the `catch-up` job. The old `story` and `feed` jobs are gone, and `reel` is by hand only, so "skipped" there is normal, not a fault (Dec 14, 2026).
- `.github/workflows/second-alarm.yml` — separate schedule (4 tries an hour) that starts the Backup Runner when it has not run for 40 minutes. Does nothing else.
- `.github/workflows/ai-search-offline.yml` — "Offline Jarvis - AI Search Watch": daily 6:23 AM ET, checks llms.txt/robots.txt/sitemap/key pages, pings IndexNow with every sitemap page, opens an "AI SEARCH WATCH" issue if broken. Read-only on the website (Ali bin Shahid approved Dec 13, 2026).
- `STOP` file at the root pauses all posting.

- `skills/`: the Instagram Agent Skill (13 writing skills). **Read `skills/CCS-RULES.md` before making any Reel, flyer, carousel, Story or caption, and follow it** (Ali bin Shahid approved Dec 22, 2026).
- `.github/scripts/make_kinetic.py`: the Reel maker to use for every new Reel (`render_kinetic`). `render_reel` is the old backup only.

## Rules
- This repo is PUBLIC. Put only finished, ready-to-post images here. No passwords, keys, tokens, client data, or business plans. Secrets go in GitHub Actions secrets only.
- Daily rhythm (Ali bin Shahid approved Dec 12, 2026): 1 Story (9 AM) + 1 Reel (12:37 PM) + 1 feed post (7:47 PM). No more than that per day. Never queue a date that already has a Story scheduled elsewhere.
- TIME TEST (Ali let Claude + Ccs decide, Dec 28, 2026): on Dec 30, Jan 1, Jan 3 and Jan 5 the Reel (7 PM) and feed post (12:37 PM) swap, both posted by Offline Jarvis. A Reel missing in the afternoon on those days is NOT a problem.
- Never spend money, DM, comment, or change the website from here.
