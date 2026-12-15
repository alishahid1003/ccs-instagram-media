"""CCS Backup Report - runs on GitHub when Claude is down.

Sends Ali the same daily info Jarvis would: why the backup fired, website status,
Claude status, new emails (leads, client replies, security alerts), ad spend and
today's Story. READ ONLY: changes nothing anywhere.

PRIVACY: this repo is PUBLIC and so are its Action logs. Nothing private is ever
printed to the log or put in an issue. The full report goes ONLY by email from
Ali's Gmail to Ali's Gmail (secrets GMAIL_USER + GMAIL_APP_PASSWORD).
"""
import datetime as dt
import email
import email.header
import imaplib
import json
import os
import smtplib
import subprocess
import urllib.request
from email.mime.text import MIMEText
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
now = dt.datetime.now(dt.timezone.utc)
now_et = now.astimezone(ET)
force = os.environ.get("FORCE") == "true"

KEYWORDS = ["form", "submission", "netlify", "quote", "website", "lead", "reply", "re:",
            "security", "sign-in", "sign in", "login", "password", "verify", "verification",
            "suspend", "disabled", "restricted", "billing", "payment", "invoice", "meta",
            "facebook", "instagram", "google", "ads", "retell", "call", "amex", "namecheap",
            "github", "investor", "consent", "review"]


def get(url, timeout=20):
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return r.status, r.read()
    except Exception as e:  # noqa: BLE001
        return getattr(e, "code", 0) or 0, b""


def dec(s):
    if not s:
        return ""
    out = ""
    for part, enc in email.header.decode_header(s):
        out += part.decode(enc or "utf-8", "replace") if isinstance(part, bytes) else part
    return " ".join(out.split())


# 1) Is Claude down?
hb = {}
try:
    hb = json.load(open("heartbeat.json"))
except Exception:  # noqa: BLE001
    pass
age_h = 999.0
if hb.get("last_run_utc"):
    try:
        t = dt.datetime.strptime(hb["last_run_utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
        age_h = (now - t).total_seconds() / 3600
    except Exception:  # noqa: BLE001
        pass
_, raw = get("https://status.claude.com/api/v2/status.json")
if not raw:
    _, raw = get("https://status.anthropic.com/api/v2/status.json")
try:
    claude_status = json.loads(raw)["status"]["description"]
except Exception:  # noqa: BLE001
    claude_status = "unknown"

reasons = []
if claude_status not in ("All Systems Operational", "unknown"):
    reasons.append(f"Claude status page says: {claude_status}")
if not str(hb.get("source", "")).lower().startswith("live"):
    if age_h > 100 / 60:
        reasons.append(f"Claude bots have not checked in for {age_h:.1f} h (usage limit or outage)")
if int(hb.get("usage_limit_hits", 0) or 0) > 0:
    reasons.append(f"Claude usage limit hit by {hb['usage_limit_hits']} bot run(s)")

if not reasons and not force:
    print("Claude looks fine - no backup report needed.")
    raise SystemExit(0)

# Email once when an outage starts, then once per slot (8 AM, 12 PM, 4 PM, 8 PM ET).
# GitHub skips many scheduled runs, so a missed slot is sent by the next run that does
# happen. What was sent is noted in the CLAUDE WATCH issue text (no extra GitHub emails).
def latest_slot(t):
    for h in (20, 16, 12, 8):
        if t.hour >= h:
            return f"{t.date().isoformat()}-{h:02d}"
    return f"{(t.date() - dt.timedelta(days=1)).isoformat()}-20"


def gh(*args):
    return subprocess.run(["gh", *args, "-R", os.environ["GITHUB_REPOSITORY"]],
                          capture_output=True, text=True, timeout=60, check=True).stdout


def watch_issue():
    for i in json.loads(gh("issue", "list", "--state", "open", "--limit", "100", "--json", "number,title,body")):
        if i["title"].startswith("CLAUDE WATCH"):
            return i
    return None


issue = None
slot = latest_slot(now_et)
if reasons and not force:
    issue = watch_issue()
    if issue is None:
        gh("issue", "create", "-t", "CLAUDE WATCH: " + " · ".join(reasons), "-b", f"Opened by Backup Report {now:%Y-%m-%d %H:%M} UTC.")
        issue = watch_issue()
    if issue is None:
        raise SystemExit("Could not find the CLAUDE WATCH issue")
    if f"[report {slot}]" in (issue["body"] or ""):
        print("Outage report already sent for this slot.")
        raise SystemExit(0)
test_run = not reasons
if test_run:
    reasons.append("Test run (monthly or started by hand)")
print("Backup report needed.")  # no details in the public log

# 2) Website
code, _ = get("https://customcraftedsites.org", timeout=30)
site = "UP" if code == 200 else f"DOWN (code {code})"

# 3) Ad spend (read only, Windsor)
ads = "not set up (add WINDSOR_API_KEY secret)"
key = os.environ.get("WINDSOR_API_KEY")
if key:
    def spend(conn, day):
        _, b = get(f"https://connectors.windsor.ai/{conn}?api_key={key}&date_from={day}&date_to={day}&fields=date,spend", 60)
        try:
            return round(sum(float(r.get("spend") or 0) for r in json.loads(b).get("data", [])), 2)
        except Exception:  # noqa: BLE001
            return None
    today = now_et.date().isoformat()
    yday = (now_et.date() - dt.timedelta(days=1)).isoformat()
    ads = (f"Today: Meta ${spend('facebook', today)} · Google ${spend('google_ads', today)} (cap $20/day)\n"
           f"Yesterday: Meta ${spend('facebook', yday)} · Google ${spend('google_ads', yday)}")

# 4) Story
today = now_et.date().isoformat()
if os.path.exists("STOP"):
    story = "Paused (STOP file is in the repo)"
elif os.path.isdir("posted") and any(n.startswith(f"{today}-story") for n in os.listdir("posted")):
    story = "Backup Story posted today"
elif os.path.exists(f"queue/{today}.jpg"):
    story = "Backup Story queued for today (posts 9:07 AM if IG_TOKEN is set)"
else:
    story = "No backup Story for today (likely already scheduled in Business Suite)"

# 5) Open GitHub alerts
alerts = "none"
try:
    out = subprocess.run(["gh", "issue", "list", "-R", os.environ["GITHUB_REPOSITORY"], "--state", "open",
                          "--json", "title", "-q", ".[].title"], capture_output=True, text=True, timeout=60)
    alerts = "\n".join("- " + t for t in out.stdout.splitlines() if t.strip()) or "none"
except Exception:  # noqa: BLE001
    alerts = "could not check"

# 6) Email (leads, replies, security) - last 24 h
user, pw = os.environ.get("GMAIL_USER"), os.environ.get("GMAIL_APP_PASSWORD")
mail_lines, important, total = [], [], 0
if user and pw:
    try:
        M = imaplib.IMAP4_SSL("imap.gmail.com")
        M.login(user, pw)
        M.select("INBOX", readonly=True)
        since = (now - dt.timedelta(days=1)).strftime("%d-%b-%Y")
        _, ids = M.search(None, f'(SINCE "{since}")')
        idlist = ids[0].split()[-60:]
        total = len(idlist)
        for i in reversed(idlist):
            _, d = M.fetch(i, "(BODY.PEEK[HEADER.FIELDS (FROM SUBJECT DATE)])")
            msg = email.message_from_bytes(d[0][1])
            frm, subj = dec(msg.get("From")), dec(msg.get("Subject"))
            line = f"- {subj[:110]}  — {frm[:70]}"
            low = (subj + " " + frm).lower()
            (important if any(k in low for k in KEYWORDS) else mail_lines).append(line)
        M.logout()
    except Exception as e:  # noqa: BLE001
        mail_lines = [f"Could not read Gmail: {type(e).__name__}"]

when = now_et.strftime("%a %b %-d, %-I:%M %p ET")
body = f"""Jarvis Backup Report — {when}
({'This is only a test. Claude is fine.' if test_run else 'Sent by GitHub because Claude is down.'} Nothing was changed.)

WHY THIS CAME
{chr(10).join('- ' + r for r in reasons)}
Claude status page: {claude_status}
Last Claude check-in: {hb.get('last_run_utc', 'never')}

WEBSITE
customcraftedsites.org is {site}

EMAIL — last 24 hours ({total} new)
Leads, replies and alerts first:
{chr(10).join(important) or '- none'}

Other mail:
{chr(10).join(mail_lines[:25]) or '- none'}

ADS (read only)
{ads}

INSTAGRAM STORY
{story}

GITHUB ALERTS OPEN
{alerts}

WHAT TO DO
- Reply to any lead above from your phone.
- Check Claude: claude.ai > Settings > Usage, or status.claude.com.
- When Claude is back, say "catch up" in a chat and Jarvis picks up from here.
"""

if user and pw:
    m = MIMEText(body)
    m["Subject"] = f"Jarvis Backup Report — {'TEST, nothing is wrong' if test_run else 'Claude is down'} — {when}"
    m["From"] = user
    m["To"] = user
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as s:
        s.login(user, pw)
        s.send_message(m)
    print("Backup report emailed.")
    if issue:
        gh("issue", "edit", str(issue["number"]), "--body", (issue["body"] or "") + f"\n[report {slot}]")
else:
    # No Gmail secrets: public issue with NO private details, so GitHub still emails Ali.
    title = f"CLAUDE DOWN REPORT {today}"
    short = (f"Claude looks down: {'; '.join(reasons)}. Website: {site}. Story: {story}.\n\n"
             "Full report (leads + emails + ad spend) needs the GMAIL_USER and GMAIL_APP_PASSWORD secrets.")
    repo = os.environ["GITHUB_REPOSITORY"]
    found = subprocess.run(["gh", "issue", "list", "-R", repo, "--search", f"{title} in:title", "--state", "open",
                            "--json", "number", "-q", ".[0].number"], capture_output=True, text=True).stdout.strip()
    if found:
        subprocess.run(["gh", "issue", "comment", found, "-R", repo, "-b", short], check=False)
    else:
        subprocess.run(["gh", "issue", "create", "-R", repo, "-t", title, "-b", short], check=False)
    print("Short public report posted (no Gmail secrets set).")
    if issue:
        gh("issue", "edit", str(issue["number"]), "--body", (issue["body"] or "") + f"\n[report {slot}]")
