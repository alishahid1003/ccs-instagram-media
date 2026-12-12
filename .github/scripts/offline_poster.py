"""Offline poster for @ccswebsitesli (Custom Crafted Sites).

Runs on GitHub, no Claude, no Mac. Posts ONLY when Claude bots are down
(heartbeat.json older than 6 hours) and ONLY if nothing of that kind went up
today. One Story + one feed post per day at most (anti-ban rule).

Usage: python3 offline_poster.py story|feed
Needs secret IG_TOKEN (Instagram Graph API token). Without it: does nothing.
"""
import datetime as dt
import json
import os
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from zoneinfo import ZoneInfo

GRAPH = "https://graph.facebook.com/v21.0"
IG_USER = os.environ.get("IG_USER", "17841411554764624")
TOKEN = os.environ.get("IG_TOKEN", "")
REPO = os.environ.get("GITHUB_REPOSITORY", "alishahid1003/ccs-instagram-media")
NY = ZoneInfo("America/New_York")
CAPTION_END = ("\n\nFree demo · Book a free business audit → customcraftedsites.org/book"
               " · (516) 288-5999 · @ccswebsitesli\n\n"
               "#LongIslandBusiness #SmallBusiness #NassauCounty #SuffolkCounty #ShopLocal")
CAPTIONS = {
    "spare-1": "Myth: a Facebook page is enough. Fact: when people search for a business, they look at Google, Apple Maps and a real website. We set up all of it for Long Island businesses, done for you.",
    "spare-2": "Before a customer calls, they check 3 things: your website on their phone, your Maps pin and hours, and your Google reviews. Missing one? We set it up for you.",
    "spare-3": "Custom software for Long Island businesses: online booking, one customer list, quotes and invoices in a click. Built around how you work.",
}


def get(url):
    with urllib.request.urlopen(url, timeout=30) as r:
        return json.loads(r.read())


def post(url, data):
    body = urllib.parse.urlencode(data).encode()
    with urllib.request.urlopen(urllib.request.Request(url, data=body), timeout=60) as r:
        return json.loads(r.read())


def claude_is_down():
    try:
        hb = json.load(open("heartbeat.json"))
        last = dt.datetime.fromisoformat(hb["last_run_utc"].replace("Z", "+00:00"))
        return (dt.datetime.now(dt.timezone.utc) - last) > dt.timedelta(hours=6)
    except Exception:
        return True


def already_posted_today(kind):
    today = dt.datetime.now(NY).date()
    if kind == "story":
        data = get(f"{GRAPH}/{IG_USER}/stories?fields=timestamp&access_token={TOKEN}")
    else:
        data = get(f"{GRAPH}/{IG_USER}/media?fields=timestamp,media_product_type&limit=10&access_token={TOKEN}")
    for m in data.get("data", []):
        ts = dt.datetime.strptime(m["timestamp"], "%Y-%m-%dT%H:%M:%S%z").astimezone(NY)
        if ts.date() == today and (kind == "story" or m.get("media_product_type") != "STORY"):
            return True
    return False


def pick_file(kind):
    today = dt.datetime.now(NY).date()
    if kind == "story":
        dated = f"queue/{today.isoformat()}.jpg"
        if os.path.exists(dated):
            return dated
        folder = "stories/spare"
    else:
        folder = "feed/spare"
    if not os.path.isdir(folder):
        return None
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".jpg"):
            continue
        if "holiday" in name and not (today.month == 12 and 18 <= today.day <= 24):
            continue
        return f"{folder}/{name}"
    return None


def main():
    kind = sys.argv[1]
    if not TOKEN:
        print("No IG_TOKEN set - skipping"); return
    if os.path.exists("STOP"):
        print("STOP file present - skipping"); return
    if not claude_is_down():
        print("Claude bots are running - they handle posting"); return
    if already_posted_today(kind):
        print(f"A {kind} already went up today - skipping"); return
    f = pick_file(kind)
    if not f:
        print(f"No {kind} file ready - skipping"); return
    url = f"https://raw.githubusercontent.com/{REPO}/main/{f}"
    params = {"image_url": url, "access_token": TOKEN}
    if kind == "story":
        params["media_type"] = "STORIES"
    else:
        key = os.path.splitext(os.path.basename(f))[0]
        params["caption"] = CAPTIONS.get(key, "Websites, Google + Apple Maps and card machines for Long Island businesses, set up for you.") + CAPTION_END
    created = post(f"{GRAPH}/{IG_USER}/media", params)
    cid = created.get("id")
    if not cid:
        print("Create failed:", created); sys.exit(1)
    time.sleep(20)
    done = post(f"{GRAPH}/{IG_USER}/media_publish", {"creation_id": cid, "access_token": TOKEN})
    if not done.get("id"):
        print("Publish failed:", done); sys.exit(1)
    stamp = dt.datetime.now(NY).date().isoformat()
    dest = f"posted/{stamp}-{kind}-{os.path.basename(f)}"
    subprocess.run(["git", "config", "user.name", "ccs-backup-runner"], check=True)
    subprocess.run(["git", "config", "user.email", "support@customcraftedsites.org"], check=True)
    subprocess.run(["git", "mv", f, dest], check=True)
    subprocess.run(["git", "commit", "-m", f"Offline poster: {kind} {stamp}"], check=True)
    subprocess.run(["git", "push"], check=True)
    print(f"Posted {kind}: {f}")


if __name__ == "__main__":
    main()
