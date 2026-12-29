"""Offline poster for @ccswebsitesli (Custom Crafted Sites) - "Offline Jarvis".

Runs on GitHub, no Claude, no Mac. Posts ONLY when Claude bots are down
(heartbeat.json older than 2 hours) and ONLY if nothing of that kind went up
today. One Story + one feed post per day at most (anti-ban rule).

What it posts (the Marketing Bot keeps these filled = its memory):
  feed : feed/queue/<date>.jpg (+ <date>.txt caption) -> feed/spare/ -> recycle oldest posted feed flyer
  story: queue/<date>.jpg -> stories/spare/ -> recycle oldest posted Story
So it never runs out: 365 days a year.

Every post is logged in content-memory.json (date, kind, file, caption) so the
Marketing Bot knows what already went up and doesn't repeat it too soon.

Usage: python3 offline_poster.py story|feed|reel|check|catchup
catchup = run on every GitHub run. GitHub skips many scheduled runs, so each run
posts whatever is due today and not up yet (Ali bin Shahid approved Dec 14, 2026).
Still max 1 Story + 1 Reel + 1 feed post a day: Instagram itself is asked first.
Needs secret IG_TOKEN. Two kinds work:
  - Instagram Login token (starts with IGAA): uses graph.instagram.com, refreshed
    automatically every run so it doesn't expire while this keeps running.
  - Facebook/system-user token: uses graph.facebook.com.
Without IG_TOKEN it does nothing.
"""
import datetime as dt
import glob
import json
import os
import subprocess
import sys
import time
import urllib.parse
import urllib.request
import urllib.error
from zoneinfo import ZoneInfo

TOKEN = os.environ.get("IG_TOKEN", "").strip()
IG_LOGIN = TOKEN.startswith("IGAA")
GRAPH = "https://graph.instagram.com/v21.0" if IG_LOGIN else "https://graph.facebook.com/v21.0"
IG_USER = "me" if IG_LOGIN else os.environ.get("IG_USER", "17841411554764624")
REPO = os.environ.get("GITHUB_REPOSITORY", "alishahid1003/ccs-instagram-media")
NY = ZoneInfo("America/New_York")
MEMORY = "content-memory.json"
# Claude writes heartbeat.json every hour; 2 h of silence = down (Ali bin Shahid, Dec 22, 2026: nothing missed).
DOWN_AFTER_HOURS = 2
CAPTION_END = ("\n\n🔗 Tap the link in our bio · Free demo · Free business consultation · Book a free business audit → "
               "https://customcraftedsites.org/book · (516) 288-5999 · @ccswebsitesli\n\n"
               "#LongIslandBusiness #SmallBusiness #NassauCounty #SuffolkCounty #ShopLocal")
CAPTIONS = {
    "spare-1": "Myth: a Facebook page is enough. Fact: when people search for a business, they look at Google, Apple Maps and a real website. We set up all of it for Long Island businesses, done for you.",
    "spare-2": "Before a customer calls, they check 3 things: your website on their phone, your Maps pin and hours, and your Google reviews. Missing one? We set it up for you.",
    "spare-3": "Custom software for Long Island businesses: online booking, one customer list, quotes and invoices in a click. Built around how you work.",
}
DEFAULT_CAPTION = "Websites, Google + Apple Maps and card machines for Long Island businesses, set up for you."


def get(url):
    with urllib.request.urlopen(url, timeout=30) as r:
        return json.loads(r.read())


def post(url, data):
    body = urllib.parse.urlencode(data).encode()
    with urllib.request.urlopen(urllib.request.Request(url, data=body), timeout=60) as r:
        return json.loads(r.read())


def create_media(params, tag_file, photo=False):
    """Create a post. If tag_file (JSON list of usernames) exists, tag them; if Instagram refuses the tags, post without them."""
    url = f"{GRAPH}/{IG_USER}/media"
    try:
        names = json.load(open(tag_file))
    except Exception:
        names = []
    if names:
        tags = [dict(username=n, **({"x": 0.5, "y": 0.28} if photo else {})) for n in names]
        try:
            return post(url, dict(params, user_tags=json.dumps(tags)))
        except urllib.error.HTTPError as e:
            print("Tagging refused, posting without tags:", e.code)
    return post(url, params)


def refresh_token():
    # Instagram Login tokens last 60 days; each refresh restarts the 60 days.
    if not IG_LOGIN:
        return
    try:
        r = get("https://graph.instagram.com/refresh_access_token?grant_type=ig_refresh_token&access_token=" + TOKEN)
        days = int(r.get("expires_in", 0)) // 86400
        print(f"Token refreshed - good for {days} more days")
        if r.get("access_token") and r["access_token"] != TOKEN:
            print("NOTE: Instagram returned a new token string - update the IG_TOKEN secret within 60 days.")
    except Exception as e:
        print("Token refresh skipped:", e)


def claude_is_down():
    try:
        hb = json.load(open("heartbeat.json"))
        last = dt.datetime.fromisoformat(hb["last_run_utc"].replace("Z", "+00:00"))
        return (dt.datetime.now(dt.timezone.utc) - last) > dt.timedelta(hours=DOWN_AFTER_HOURS)
    except Exception:
        return True


def already_posted_today(kind):
    today = dt.datetime.now(NY).date()
    items = []
    if kind == "story":
        try:
            items = get(f"{GRAPH}/{IG_USER}/stories?fields=timestamp&access_token={TOKEN}").get("data", [])
        except Exception:
            items = [m for m in get(f"{GRAPH}/{IG_USER}/media?fields=timestamp,media_product_type&limit=10&access_token={TOKEN}").get("data", [])
                     if m.get("media_product_type") == "STORY"]
    else:
        items = [m for m in get(f"{GRAPH}/{IG_USER}/media?fields=timestamp,media_product_type&limit=10&access_token={TOKEN}").get("data", [])
                 if m.get("media_product_type") not in ("STORY", "REELS")]  # a Reel is not the day's feed post
    for m in items:
        ts = dt.datetime.strptime(m["timestamp"], "%Y-%m-%dT%H:%M:%S%z").astimezone(NY)
        if ts.date() == today:
            return True
    return False


def holiday_ok(name, today):
    return "holiday" not in name or (today.month == 12 and 18 <= today.day <= 24)


def pick_file(kind):
    """Returns (path, recycled?)."""
    today = dt.datetime.now(NY).date()
    if kind == "feed" and os.path.isdir(f"feed/queue/{today.isoformat()}"):
        return f"feed/queue/{today.isoformat()}", False  # carousel ("slides") folder
    dated = f"queue/{today.isoformat()}.jpg" if kind == "story" else f"feed/queue/{today.isoformat()}.jpg"
    if os.path.exists(dated):
        return dated, False
    folder = "stories/spare" if kind == "story" else "feed/spare"
    if os.path.isdir(folder):
        for name in sorted(os.listdir(folder)):
            if name.endswith(".jpg") and holiday_ok(name, today):
                return f"{folder}/{name}", False
    # Never run out: re-use the oldest posted flyer of this kind (not posted in the last 30 days).
    cutoff = (today - dt.timedelta(days=30)).isoformat()
    old = sorted(p for p in glob.glob(f"posted/*-{kind}-*.jpg")
                 if os.path.basename(p)[:10] < cutoff and holiday_ok(p, today))
    return (old[0], True) if old else (None, False)


def finish(caption):
    """Caption + standard ending, without saying "link in our bio" twice."""
    dup = "Tap the link in our bio to book a free demo."
    body = "\n".join(l for l in caption.splitlines() if l.replace("\U0001f517", "").strip() != dup)
    return body.strip() + CAPTION_END


def caption_for(f):
    if os.path.isdir(f):
        return open(os.path.join(f, "caption.txt")).read().strip()
    txt = os.path.splitext(f)[0] + ".txt"
    if os.path.exists(txt):
        return open(txt).read().strip()
    key = os.path.splitext(os.path.basename(f))[0]
    for k, v in CAPTIONS.items():
        if k in key:
            return v
    for m in reversed(load_memory()):
        if m.get("file") and os.path.basename(m["file"]).split("-", 4)[-1] == key.split("-", 4)[-1] and m.get("caption"):
            return m["caption"]
    return DEFAULT_CAPTION


def load_memory():
    try:
        return json.load(open(MEMORY))
    except Exception:
        return []


def check():
    """Read-only test: confirms the key reaches the right Instagram account. Posts nothing."""
    if not TOKEN:
        print("CHECK FAILED: no IG_TOKEN set"); sys.exit(1)
    kind = "Instagram Login" if IG_LOGIN else "Facebook/system-user"
    try:
        me = get(f"{GRAPH}/{IG_USER}?fields=id,username,media_count&access_token={TOKEN}")
    except urllib.error.HTTPError as e:
        print("CHECK FAILED:", e.code, e.read().decode()[:300]); sys.exit(1)
    print(f"Key type: {kind}")
    print(f"CHECK OK: @{me.get('username')} (id {me.get('id')}), {me.get('media_count')} posts")
    if me.get("username") != "ccswebsitesli":
        print("WARNING: this is not @ccswebsitesli"); sys.exit(1)
    try:
        lim = get(f"{GRAPH}/{IG_USER}/content_publishing_limit?fields=quota_usage,config&access_token={TOKEN}")
        print("Publishing limit:", lim.get("data"))
    except Exception as e:
        print("Publishing limit check skipped:", e)


def reels_posted_today():
    today = dt.datetime.now(NY).date()
    for m in get(f"{GRAPH}/{IG_USER}/media?fields=timestamp,media_product_type&limit=10&access_token={TOKEN}").get("data", []):
        ts = dt.datetime.strptime(m["timestamp"], "%Y-%m-%dT%H:%M:%S%z").astimezone(NY)
        if ts.date() == today and m.get("media_product_type") == "REELS":
            return True
    return False


def pick_reel():
    today = dt.datetime.now(NY).date()
    f = f"reels/queue/{today.isoformat()}"
    if os.path.isfile(f + "/reel.mp4"):
        return f, False
    if os.path.isdir("reels/spare"):
        for n in sorted(os.listdir("reels/spare")):
            if os.path.isfile(f"reels/spare/{n}/reel.mp4"):
                return f"reels/spare/{n}", False
    cutoff = (today - dt.timedelta(days=30)).isoformat()
    old = sorted(p for p in glob.glob("posted/*-reel-*") if os.path.isfile(p + "/reel.mp4") and os.path.basename(p)[:10] < cutoff)
    return (old[0], True) if old else (None, False)


def post_reel():
    """Daily Reel. Runs every day (Claude up or down) - Reels only come from here."""
    if reels_posted_today():
        print("A Reel already went up today - skipping"); return
    f, recycled = pick_reel()
    if not f:
        print("No Reel ready - skipping"); return
    raw = f"https://raw.githubusercontent.com/{REPO}/main/"
    caption = open(f + "/caption.txt").read().strip()
    params = {"media_type": "REELS", "video_url": raw + f + "/reel.mp4", "caption": finish(caption),
              "share_to_feed": "true", "access_token": TOKEN}
    if os.path.exists(f + "/cover.jpg"):
        params["cover_url"] = raw + f + "/cover.jpg"
    cid = create_media(params, f + "/tags.json").get("id")
    if not cid:
        print("Reel create failed"); sys.exit(1)
    for _ in range(40):  # wait up to ~10 min for Instagram to process the video
        st = get(f"{GRAPH}/{cid}?fields=status_code,status&access_token={TOKEN}")
        if st.get("status_code") == "FINISHED":
            break
        if st.get("status_code") == "ERROR":
            print("Reel processing error:", st.get("status")); sys.exit(1)
        time.sleep(15)
    done = post(f"{GRAPH}/{IG_USER}/media_publish", {"creation_id": cid, "access_token": TOKEN})
    if not done.get("id"):
        print("Reel publish failed:", done); sys.exit(1)
    stamp = dt.datetime.now(NY).date().isoformat()
    dest = f"posted/{stamp}-reel-{os.path.basename(f) if recycled is False else os.path.basename(f)[16:]}"
    subprocess.run(["git", "config", "user.name", "ccs-backup-runner"], check=True)
    subprocess.run(["git", "config", "user.email", "support@customcraftedsites.org"], check=True)
    subprocess.run(["git", "mv", f, dest], check=True)
    mem = load_memory()
    mem.append({"date": stamp, "kind": "reel", "file": dest, "media_id": done["id"],
                "by": "offline-jarvis", "recycled": recycled, "caption": caption[:300]})
    json.dump(mem[-400:], open(MEMORY, "w"), indent=1)
    subprocess.run(["git", "add", MEMORY], check=True)
    subprocess.run(["git", "commit", "-m", f"Offline Jarvis: reel {stamp}"], check=True)
    subprocess.run(["git", "pull", "--rebase", "-q"], check=False)
    subprocess.run(["git", "push"], check=True)
    print(f"Posted Reel: {f} -> media {done['id']}")


# Earliest and latest New York time each kind may go up.
WINDOWS = {"story": ((9, 7), (21, 0)), "reel": ((12, 37), (23, 0)), "feed": ((19, 47), (23, 30))}


# Reel time test (Ali bin Shahid said Claude + Ccs decide, Dec 28, 2026): on these 4 days the Reel
# and the feed post swap times, so they don't compete. Every other day stays the same.
# To end the test early, empty this set. After Jan 5 it does nothing.
SWAP_DAYS = {"2026-12-30", "2027-01-01", "2027-01-03", "2027-01-05"}
SWAP_WINDOWS = {"reel": ((19, 0), (23, 30)), "feed": ((12, 37), (23, 30))}


def swap_day(now=None):
    return (now or dt.datetime.now(NY)).date().isoformat() in SWAP_DAYS


def due(kind, now=None):
    now = now or dt.datetime.now(NY)
    start, end = (SWAP_WINDOWS if swap_day(now) else {}).get(kind) or WINDOWS[kind]
    return start <= (now.hour, now.minute) < end


def safe_error(e):
    text = f"{type(e).__name__}: {e}"
    if isinstance(e, urllib.error.HTTPError):
        try:
            text += " - " + json.loads(e.read())["error"]["message"]
        except Exception:
            pass
    return (text.replace(TOKEN, "***") if TOKEN else text)[:300]


def report_problem(kind, text):
    """One open issue at a time (GitHub emails Ali once), not one failed run per try."""
    title = f"POSTING PROBLEM: {kind}"
    try:
        out = subprocess.run(["gh", "issue", "list", "-R", REPO, "--state", "open", "--limit", "100", "--json", "title"],
                             capture_output=True, text=True, timeout=60, check=True).stdout
        if any(i["title"] == title for i in json.loads(out)):
            return
        subprocess.run(["gh", "issue", "create", "-R", REPO, "-t", title, "-b",
                        f"Offline Jarvis could not post today's {kind}: {text}\n\nIt tries again on every run. Close this once posts work."],
                       timeout=60, check=True)
    except Exception as e:
        print("Could not open an issue:", type(e).__name__)


def catchup():
    for kind in ("story", "reel", "feed"):
        if not due(kind):
            print(f"{kind}: not due now"); continue
        try:
            run(kind)
        except (Exception, SystemExit) as e:
            if isinstance(e, SystemExit) and not e.code:
                continue
            text = safe_error(e)
            print(f"{kind}: problem - {text}")
            report_problem(kind, text)


def main():
    if sys.argv[1] == "catchup":
        catchup()
    else:
        run(sys.argv[1])


def run(kind):
    if kind == "check":
        check(); return
    if kind == "reel":
        if not TOKEN:
            print("No IG_TOKEN set - skipping"); return
        if os.path.exists("STOP"):
            print("STOP file present - skipping"); return
        post_reel(); return
    if not TOKEN:
        print("No IG_TOKEN set - skipping"); return
    if os.path.exists("STOP"):
        print("STOP file present - skipping"); return
    refresh_token()
    if not claude_is_down() and not (kind == "feed" and swap_day()):
        print("Claude bots are running - they handle posting"); return
    if already_posted_today(kind):
        print(f"A {kind} already went up today - skipping"); return
    f, recycled = pick_file(kind)
    if not f:
        print(f"No {kind} file ready - skipping"); return
    raw = f"https://raw.githubusercontent.com/{REPO}/main/"
    caption = ""
    if kind == "story":
        params = {"image_url": raw + f, "media_type": "STORIES", "access_token": TOKEN}
    elif os.path.isdir(f):
        # Carousel ("slides"): one child container per slide, then the carousel.
        slides = sorted((n for n in os.listdir(f) if n.endswith(".jpg")), key=lambda n: int("".join(c for c in n if c.isdigit()) or 0))[:10]
        kids = []
        for n in slides:
            c = post(f"{GRAPH}/{IG_USER}/media", {"image_url": raw + f + "/" + n, "is_carousel_item": "true", "access_token": TOKEN})
            if not c.get("id"):
                print("Slide failed:", c); sys.exit(1)
            kids.append(c["id"])
        caption = caption_for(f)
        params = {"media_type": "CAROUSEL", "children": ",".join(kids), "caption": finish(caption), "access_token": TOKEN}
    else:
        caption = caption_for(f)
        params = {"image_url": raw + f, "caption": finish(caption), "access_token": TOKEN}
    is_photo = kind == "feed" and not os.path.isdir(f)
    created = create_media(params, os.path.splitext(f)[0] + ".tags.json", photo=True) if is_photo else post(f"{GRAPH}/{IG_USER}/media", params)
    cid = created.get("id")
    if not cid:
        print("Create failed:", created); sys.exit(1)
    time.sleep(20)
    done = post(f"{GRAPH}/{IG_USER}/media_publish", {"creation_id": cid, "access_token": TOKEN})
    if not done.get("id"):
        print("Publish failed:", done); sys.exit(1)
    stamp = dt.datetime.now(NY).date().isoformat()
    base = os.path.basename(f)
    if recycled:
        base = base[11:]  # drop the old date
        base = base.split(f"{kind}-", 1)[-1]
    dest = f"posted/{stamp}-{kind}-{base}"
    if os.path.isdir(f):
        dest = f"posted/{stamp}-{kind}-carousel"
    subprocess.run(["git", "config", "user.name", "ccs-backup-runner"], check=True)
    subprocess.run(["git", "config", "user.email", "support@customcraftedsites.org"], check=True)
    subprocess.run(["git", "mv", f, dest], check=True)
    txt = os.path.splitext(f)[0] + ".txt"
    if not os.path.isdir(dest) and os.path.exists(txt):
        subprocess.run(["git", "mv", txt, os.path.splitext(dest)[0] + ".txt"], check=True)
    mem = load_memory()
    mem.append({"date": stamp, "kind": kind, "file": dest, "media_id": done["id"],
                "by": "offline-jarvis", "recycled": recycled, "caption": caption[:300]})
    json.dump(mem[-400:], open(MEMORY, "w"), indent=1)
    subprocess.run(["git", "add", MEMORY], check=True)
    subprocess.run(["git", "commit", "-m", f"Offline Jarvis: {kind} {stamp}"], check=True)
    subprocess.run(["git", "pull", "--rebase", "-q"], check=False)
    subprocess.run(["git", "push"], check=True)
    print(f"Posted {kind}: {f}")


if __name__ == "__main__":
    main()
