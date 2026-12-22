"""Kinetic Reel maker (Ali bin Shahid, Dec 22, 2026). One moving scene, one short line at a time, key word boxed, seamless loop.
Usage: from make_kinetic import render_kinetic; render_kinetic(item, "reels/queue/<date>")
item = {"tag": search phrase, "beats": [{"text": "Barbers, are your *hours* right?", "screen": "hours"}, ...],
        "cta": "See yours in a *free demo*", "caption": "..."}   (*word* = lit key word, one per beat)
Screens: site call book maps photos search hours list store reviews card lights cta
Needs: pip install cairocffi numpy scipy; ffmpeg; Inter fonts."""
import math, os, subprocess, sys
import cairocffi as C
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 1080, 1920, 30
BG = (.043, .043, .047); LIME = (.776, 1, .239); BONE = (.95, .935, .894); GREY = (.60, .60, .63); CARD = (.13, .13, .145); LINE = (.24, .24, .27); PAPER = (.965, .965, .95); INK = (.07, .07, .08)
SCREENS = "site call book maps photos search hours list store reviews card lights cta".split()

def cl(x, a=0., b=1.): return max(a, min(b, x))
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
def back(x): x = cl(x); return 1 + 2.4 * (x - 1) ** 3 + 1.4 * (x - 1) ** 2
def rr(c, x, y, w, h, r):
    r = min(r, w / 2, h / 2); c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()
def box(c, x, y, w, h, r, col, a=1.): rr(c, x, y, w, h, r); c.set_source_rgba(*col, a); c.fill()
def face(c, size, bold=True, fam="Inter Display"):
    c.select_font_face(fam, C.FONT_SLANT_NORMAL, C.FONT_WEIGHT_BOLD if bold else C.FONT_WEIGHT_NORMAL); c.set_font_size(size)
def width(c, t): return c.text_extents(t)[4]
def txt(c, x, y, t, size, col, bold=True, a=1., center=False):
    face(c, size, bold, "Inter"); c.set_source_rgba(*col, a)
    c.move_to(x - width(c, t) / 2 if center else x, y); c.show_text(t); c.new_path()
def tick(c, x, y, s, p, col=INK, lw=7):
    if p <= 0: return
    pts = [(-.42, .02), (-.1, .34), (.46, -.32)]; c.set_line_width(lw); c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_join(C.LINE_JOIN_ROUND); c.set_source_rgb(*col)
    q = p * 2; c.move_to(x + pts[0][0] * s, y + pts[0][1] * s); a = cl(q)
    c.line_to(x + (pts[0][0] + (pts[1][0] - pts[0][0]) * a) * s, y + (pts[0][1] + (pts[1][1] - pts[0][1]) * a) * s)
    if q > 1: b = q - 1; c.line_to(x + (pts[1][0] + (pts[2][0] - pts[1][0]) * b) * s, y + (pts[1][1] + (pts[2][1] - pts[1][1]) * b) * s)
    c.stroke()
def star(c, x, y, r, col, a=1.):
    c.new_path()
    for i in range(10):
        q = -math.pi / 2 + i * math.pi / 5; k = r if i % 2 == 0 else r * .45; c.line_to(x + k * math.cos(q), y + k * math.sin(q))
    c.close_path(); c.set_source_rgba(*col, a); c.fill()
def pin(c, x, y, s, col):
    c.new_path(); c.arc(x, y - 1.5 * s, s, math.pi * .85, math.pi * .15); c.line_to(x, y); c.close_path(); c.set_source_rgb(*col); c.fill()
    c.arc(x, y - 1.5 * s, s * .38, 0, 7); c.set_source_rgb(*INK); c.fill()
def phoneicon(c, x, y, s, col):
    c.save(); c.translate(x, y); c.rotate(-.75); c.set_source_rgb(*col); c.set_line_width(s * .34); c.set_line_cap(C.LINE_CAP_BUTT)
    c.arc(0, -s * .55, s * .8, math.pi * .2, math.pi * .8); c.stroke()
    for k in (-1, 1): box(c, k * s * .66 - s * .24, -s * .32, s * .48, s * .42, s * .1, col)
    c.restore()

# --- phone screens: drawn in a 500x860 box, p = seconds since this beat started ---
SW, SH = 500, 860
def head(c, t): box(c, 0, 0, SW, 118, 0, PAPER); txt(c, 34, 92, t, 34, INK)
def scr_site(c, p):
    c.save(); c.translate(0, -230 * eo((p - .35) / 1.3))
    box(c, 0, 0, SW, 1200, 0, PAPER); box(c, 0, 0, SW, 430, 0, INK); txt(c, 34, 100, "Your Shop", 32, BONE)
    for i in range(3): box(c, 410, 78 + i * 11, 48, 5, 2, BONE)
    txt(c, 34, 220, "Open today", 56, LIME); txt(c, 34, 272, "Long Island, NY", 28, BONE, False)
    k = 1 + .05 * math.sin(p * 7); c.save(); c.translate(160, 344); c.scale(k, k); box(c, -126, -38, 252, 76, 38, LIME); txt(c, 0, 12, "Book now", 34, INK, center=True); c.restore()
    for i in range(6):
        x, y = 34 + (i % 2) * 222, 470 + (i // 2) * 230; box(c, x, y, 206, 206, 22, (.88, .885, .87)); box(c, x + 18, y + 132, 130, 16, 8, (.62, .62, .62)); box(c, x + 18, y + 160, 86, 14, 7, (.76, .76, .76)); box(c, x + 18, y + 20, 170, 92, 14, LIME if i in (0, 3, 4) else INK, .9)
    c.restore()
def scr_call(c, p):
    box(c, 0, 0, SW, SH, 0, INK); txt(c, SW / 2, 190, "Incoming call", 30, GREY, False, center=True); txt(c, SW / 2, 256, "New customer", 48, BONE, center=True)
    j = 9 * math.sin(p * 38) * (1 if (p * 1.3) % 1 < .55 else 0)
    for i in range(3):
        q = (p * .9 + i / 3) % 1; c.arc(SW / 2, 480, 78 + 120 * q, 0, 7); c.set_source_rgba(*LIME, .3 * (1 - q)); c.set_line_width(6); c.stroke()
    c.arc(SW / 2 + j, 480, 82, 0, 7); c.set_source_rgb(*LIME); c.fill(); phoneicon(c, SW / 2 + j, 492, 40, INK)
    for x, col, t in ((130, (.86, .25, .22), "Miss"), (370, (.25, .75, .4), "Answer")): c.arc(x, 712, 46, 0, 7); c.set_source_rgb(*col); c.fill(); txt(c, x, 798, t, 26, GREY, False, center=True)
def scr_book(c, p):
    box(c, 0, 0, SW, SH, 0, PAPER); head(c, "Pick a time")
    for i in range(20):
        x, y = 34 + (i % 5) * 88, 146 + (i // 5) * 88; box(c, x, y, 76, 76, 16, (.89, .89, .875)); txt(c, x + 38, y + 49, str(i + 4), 28, INK, center=True)
    q = back((p - .45) / .3)
    if p > .45: c.save(); c.translate(34 + 2 * 88 + 38, 146 + 88 + 38); c.scale(q, q); box(c, -40, -40, 80, 80, 16, INK); txt(c, 0, 10, "11", 30, LIME, center=True); c.restore()
    for i, t in enumerate(("9:00", "1:30", "6:00")):
        on = i == 2 and p > .8; box(c, 34 + i * 147, 520, 134, 72, 36, LIME if on else (.89, .89, .875)); txt(c, 101 + i * 147, 567, t, 30, INK, center=True)
    q = back((p - 1.1) / .35)
    if p > 1.1: c.save(); c.translate(SW / 2, 716); c.scale(q, q); box(c, -216, -62, 432, 124, 30, INK); c.arc(-150, 0, 34, 0, 7); c.set_source_rgb(*LIME); c.fill(); tick(c, -150, 0, 34, cl((p - 1.25) / .3)); txt(c, -92, 14, "You're booked", 40, BONE); c.restore()
def scr_maps(c, p):
    box(c, 0, 0, SW, SH, 0, (.88, .91, .86)); c.save(); c.translate(-26 * p, -14 * p); c.set_source_rgb(1, 1, 1)
    for i, (a, b, d, e, w) in enumerate(((-50, 210, 700, 320, 34), (-50, 520, 700, 430, 26), (120, -20, 210, 960, 30), (390, -20, 330, 960, 24), (-50, 740, 700, 690, 20))): c.move_to(a, b); c.line_to(d, e); c.set_line_width(w); c.stroke()
    box(c, 240, 345, 80, 70, 10, (.72, .84, .68)); box(c, 40, 590, 90, 70, 10, (.72, .84, .68)); c.restore()
    q = cl((p - .1) / .35); y = 470 - 330 * (1 - eo(q)) - (18 * abs(math.sin((p - .45) * 9)) * math.exp(-(p - .45) * 5) if p > .45 else 0)
    c.save(); c.translate(256, 474); c.scale(1, .35); c.arc(0, 0, 44 * eo(q), 0, 7); c.set_source_rgba(0, 0, 0, .22); c.fill(); c.restore(); pin(c, 256, y, 58, INK); c.arc(256, y - 87, 24, 0, 7); c.set_source_rgb(*LIME); c.fill()
    u = eo((p - .55) / .35); c.save(); c.translate(0, 260 * (1 - u)); box(c, 22, 610, 456, 224, 30, (1, 1, 1)); txt(c, 52, 672, "Your Shop", 38, INK); txt(c, 52, 716, "Open until 6 PM", 28, (.15, .52, .25), False)
    for i, t in enumerate(("Call", "Directions")): box(c, 52 + i * 160, 744, 146 if i == 0 else 230, 62, 31, LIME if i == 0 else INK); txt(c, 52 + i * 160 + (73 if i == 0 else 115), 785, t, 28, INK if i == 0 else BONE, center=True)
    c.restore()
def scr_photos(c, p):
    box(c, 0, 0, SW, SH, 0, PAPER); head(c, "Photos")
    for i in range(6):
        q = back((p - .08 - i * .14) / .3); x, y = 34 + (i % 2) * 222, 138 + (i // 2) * 232
        if p > .08 + i * .14:
            c.save(); c.translate(x + 105, y + 108); c.scale(q, q); box(c, -105, -108, 210, 216, 24, LIME if i in (1, 2, 5) else INK); rr(c, -105, -108, 210, 216, 24); c.clip()
            f = INK if i in (1, 2, 5) else LIME; c.arc(48, -48, 22, 0, 7); c.set_source_rgb(*f); c.fill(); c.move_to(-120, 110); c.line_to(-30, -10); c.line_to(30, 60); c.line_to(60, 24); c.line_to(130, 110); c.close_path(); c.fill(); c.restore()
def scr_search(c, p):
    box(c, 0, 0, SW, SH, 0, PAPER); box(c, 28, 96, 444, 84, 42, (1, 1, 1)); rr(c, 28, 96, 444, 84, 42); c.set_source_rgb(.8, .8, .8); c.set_line_width(3); c.stroke()
    s = "your business"; n = int(cl(p / .6) * len(s)); txt(c, 66, 150, s[:n] + ("|" if int(p * 5) % 2 == 0 else ""), 32, INK, False)
    for i in range(3):
        u = eo((p - .6 - i * .14) / .3)
        if u > 0:
            y = 224 + i * 200 + 60 * (1 - u); c.push_group(); box(c, 28, y, 444, 176, 26, (1, 1, 1)); box(c, 52, y + 28, 120, 120, 18, INK if i else LIME); box(c, 196, y + 36, 210, 22, 11, (.35, .35, .35))
            for k in range(5): star(c, 208 + k * 32, y + 86, 13, (.95, .7, .1) if k < 4 - i else (.82, .82, .82))
            box(c, 196, y + 118, 150, 16, 8, (.75, .75, .75)); c.pop_group_to_source(); c.paint_with_alpha(u)
def scr_hours(c, p):
    box(c, 0, 0, SW, SH, 0, PAPER); head(c, "Business hours")
    for i, (d, h) in enumerate((("Mon", "9 - 6"), ("Tue", "9 - 6"), ("Wed", "9 - 6"), ("Thu", "9 - 8"), ("Fri", "9 - 8"), ("Sat", "10 - 5"), ("Sun", "Closed"))):
        y = 144 + i * 96; on = p > .25 + i * .16; box(c, 28, y, 444, 82, 20, (1, 1, 1)); txt(c, 56, y + 53, d, 32, INK); txt(c, 180, y + 53, h if on else "?", 32, INK if on else (.8, .25, .2), on is False)
        if on: q = back((p - .25 - i * .16) / .25); c.arc(424, y + 41, 25 * q, 0, 7); c.set_source_rgb(*LIME); c.fill(); tick(c, 424, y + 41, 25, cl((p - .3 - i * .16) / .2), lw=6)
def scr_list(c, p):
    box(c, 0, 0, SW, SH, 0, PAPER); head(c, "2027 list")
    for i, t in enumerate(("Website", "Google profile", "Apple Maps", "Reviews", "Take cards")):
        y = 146 + i * 134; on = p > .3 + i * .22; box(c, 28, y, 444, 116, 26, INK if on else (1, 1, 1)); rr(c, 52, y + 31, 54, 54, 14); c.set_source_rgb(*(LIME if on else (.86, .86, .85))); c.fill()
        tick(c, 79, y + 58, 28, cl((p - .3 - i * .22) / .2)); txt(c, 132, y + 72, t, 38, BONE if on else INK)
def scr_store(c, p):
    box(c, 0, 0, SW, SH, 0, PAPER); head(c, "Order online")
    for i, t in enumerate(("Large pie", "Garlic knots", "Family salad")):
        y = 140 + i * 172; box(c, 28, y, 444, 154, 26, (1, 1, 1)); c.arc(104, y + 77, 50, 0, 7); c.set_source_rgb(*((.93, .62, .2), (.88, .77, .5), (.45, .7, .32))[i]); c.fill()
        for k in range(5): c.arc(104 + 28 * math.cos(k * 1.26), y + 77 + 28 * math.sin(k * 1.26), 9, 0, 7); c.set_source_rgba(.6, .15, .1, .85 if i == 0 else .25); c.fill()
        txt(c, 176, y + 88, t, 32, INK); on = p > .35 + i * .35; c.arc(424, y + 77, 30 * (1 + .25 * math.exp(-cl(p - .35 - i * .35, 0, 9) * 8) if on else 1), 0, 7); c.set_source_rgb(*(LIME if on else (.88, .88, .87))); c.fill()
        if on: tick(c, 424, y + 77, 28, cl((p - .35 - i * .35) / .2))
        else: txt(c, 424, y + 90, "+", 38, INK, center=True)
    n = sum(p > .35 + i * .35 for i in range(3)); k = 1 + .04 * math.sin(p * 8); c.save(); c.translate(SW / 2, 752); c.scale(k, k); box(c, -216, -50, 432, 100, 50, INK); txt(c, 0, 14, f"Pickup order ({n})", 38, LIME, center=True); c.restore()
def scr_reviews(c, p):
    box(c, 0, 0, SW, SH, 0, PAPER); head(c, "Leave a review")
    for k in range(5):
        q = back((p - .15 - k * .16) / .28); star(c, 74 + k * 88, 250, 38, (.84, .84, .83)); 
        if p > .15 + k * .16: star(c, 74 + k * 88, 250, 38 * q, INK)
    for i, w in enumerate((390, 340, 400, 220)): box(c, 34, 340 + i * 42, w * eo((p - .8 - i * .15) / .3), 20, 10, (.7, .7, .7))
    box(c, 34, 580, 432, 104, 52, LIME); txt(c, SW / 2, 646, "One direct link", 38, INK, center=True)
def scr_lights(c, p):
    box(c, 0, 0, SW, SH, 0, (.06, .07, .12))
    for i in range(46): x, y = (i * 97 + 20 * math.sin(p * 2 + i)) % SW, (i * 61 + p * (60 + i % 5 * 18)) % SH; c.arc(x, y, 3 + i % 3, 0, 7); c.set_source_rgba(1, 1, 1, .75); c.fill()
    box(c, 60, 430, 380, 340, 14, (.2, .2, .24)); box(c, 90, 540, 190, 230, 8, (1, .86, .5)); box(c, 306, 560, 104, 210, 8, (.12, .12, .14)); box(c, 0, 770, SW, 90, 0, (.9, .92, .96))
    for i in range(8): box(c, 44 + i * 51.5, 430, 51.5, 74, 10, LIME if i % 2 else BONE)
    txt(c, 185, 655, "OPEN", 44, INK, center=True)
    for i in range(11):
        x = 40 + i * 42; y = 392 + 22 * math.sin(i * math.pi / 5 + .3); on = (int(p * 4) + i) % 3; c.arc(x, y, 12, 0, 7); c.set_source_rgba(*((.95, .3, .25), LIME, (1, .8, .3))[i % 3], 1 if on else .35); c.fill()
def scr_cta(c, p):
    box(c, 0, 0, SW, SH, 0, INK); k = back(p / .35); c.save(); c.translate(SW / 2, 280); c.scale(k, k); box(c, -84, -84, 168, 168, 38, LIME)
    c.set_source_rgb(*INK); c.set_line_width(19); c.set_line_cap(C.LINE_CAP_BUTT); c.set_line_join(C.LINE_JOIN_MITER); c.move_to(-36, 36); c.line_to(30, -30); c.stroke(); c.move_to(-20, -34); c.line_to(34, -34); c.line_to(34, 20); c.stroke(); c.restore()
    txt(c, SW / 2, 440, "Custom Crafted Sites", 38, BONE, center=True); txt(c, SW / 2, 492, "Nassau + Suffolk", 28, GREY, False, center=True)
    q = 1 + .05 * math.sin(p * 8); c.save(); c.translate(SW / 2, 620); c.scale(q, q); box(c, -196, -52, 392, 104, 52, LIME); txt(c, 0, 14, "Link in bio", 42, INK, center=True); c.restore(); txt(c, SW / 2, 740, "(516) 288-5999", 34, BONE, center=True)
def scr_card(c, p): scr_cta(c, p)  # the card scene is drawn as props, see reader()
def reader(c, p):
    """Card reader + tapping card, centred at 0,0."""
    box(c, -190, -330, 380, 700, 50, (.17, .17, .19)); rr(c, -190, -330, 380, 700, 50); c.set_source_rgb(*LINE); c.set_line_width(5); c.stroke(); ok = p > .75; box(c, -150, -280, 300, 250, 24, LIME if ok else PAPER)
    if ok: tick(c, 0, -170, 70, cl((p - .75) / .25), lw=16); txt(c, 0, -62, "Paid", 40, INK, center=True)
    else: txt(c, 0, -140, "Tap card", 42, INK, center=True)
    for i in range(12): box(c, -138 + (i % 3) * 98, 14 + (i // 3) * 82, 80, 62, 16, (.27, .27, .30))
    q = eo(p / .6); out = eo((p - 1.2) / .5); c.save(); c.translate(330 - 250 * q + 200 * out, -430 + 170 * q - 120 * out); c.rotate(.35 - .3 * q); box(c, -170, -105, 340, 210, 26, LIME); box(c, -138, -40, 62, 48, 10, INK, .85); box(c, -138, 44, 190, 18, 9, INK, .6); c.restore()

def layout(c, text, size, maxw):
    """-> lines of (word, x, w, hot, index), centred. *word* or *two words* = hot."""
    ws, hot = [], False
    for w in text.split():
        s = w.startswith("*"); hot = hot or s; e = w.endswith("*") or w.rstrip(".,?!:").endswith("*"); ws.append((w.replace("*", ""), hot)); hot = hot and not e
    while True:
        face(c, size); sp = width(c, "a a") - 2 * width(c, "a"); lines, cur, cw = [], [], 0
        for i, (w, h) in enumerate(ws):
            ww = width(c, w)
            if cur and cw + sp + ww > maxw: lines.append((cur, cw)); cur, cw = [], 0
            cur.append((w, cw + sp if cur else 0, ww, h, i)); cw = cur[-1][1] + ww
        lines.append((cur, cw))
        if (len(lines) <= 3 and max(l[1] for l in lines) <= maxw) or size < 56: return size, lines, len(ws)
        size -= 4
def headline(c, text, p, dur, yc=455):
    size, lines, n = layout(c, text, 98, 850); lh = size * 1.2; y0 = 400; step = min(.13, (dur * .5) / n)
    for li, (ws, lw) in enumerate(lines):
        y = y0 + li * lh; x0 = (W - lw) / 2; run = [w for w in ws if w[3]]
        if run:
            q = eo((p - run[0][4] * step - .04) / .2)
            if q > 0: a, b = run[0][1], run[-1][1] + run[-1][2]; box(c, x0 + a - 18, y - size * .82, (b - a + 36) * q, size * 1.12, 16, LIME)
        for w, x, ww, h, i in ws:
            q = cl((p - i * step + .06) / .16); hop = 14 * math.sin(math.pi * cl((p - i * step + .06) / .24)); face(c, size)
            col = tuple(g + (b - g) * q for g, b in zip((.50, .50, .53), INK if h else BONE)); c.set_source_rgb(*col); c.move_to(x0 + x, y - hop); c.show_text(w); c.new_path()

def static():
    s = C.ImageSurface(C.FORMAT_RGB24, W, H); c = C.Context(s); c.set_source_rgb(*BG); c.paint()
    for x, y, r, col, a in ((540, 1130, 760, LIME, .20), (540, 1640, 560, LIME, .13), (120, 200, 520, (.3, .45, 1), .10)):
        g = C.RadialGradient(x, y, 0, x, y, r); g.add_color_stop_rgba(0, *col, a); g.add_color_stop_rgba(.5, *col, a * .3); g.add_color_stop_rgba(1, *col, 0); c.set_source(g); c.paint()
    for i in range(19): box(c, 24 + i * 56, 640, 22, 900, 11, BONE, .022)
    c.save(); c.translate(540, 1640); c.scale(1, .16); g = C.RadialGradient(0, 0, 0, 0, 0, 400); g.add_color_stop_rgba(0, *LIME, .45); g.add_color_stop_rgba(1, *LIME, 0); c.set_source(g); c.arc(0, 0, 400, 0, 7); c.fill(); c.restore()
    txt(c, 540, 1770, "(516) 288-5999  ·  @ccswebsitesli  ·  Long Island, NY", 32, GREY, False, center=True); return s

def scene(c, name, p, T, dur, tag):
    """Phone (or card reader) for one beat, floating the whole time."""
    c.save(); c.translate(540 + 10 * math.sin(T * 1.7), 1140 + 12 * math.sin(T * 2.3)); c.rotate(.028 * math.sin(T * 1.55))
    if name == "card": c.scale(1.04, 1.04); reader(c, p); c.restore(); return
    k = .98 + .035 * math.sin(T * 1.1); c.scale(k, k); box(c, -274, -462, 548, 924, 74, (.02, .02, .025)); rr(c, -274, -462, 548, 924, 74); c.set_source_rgb(.36, .36, .4); c.set_line_width(6); c.stroke()
    rr(c, -250, -430, SW, SH, 52); c.clip(); c.translate(-250, -430); globals()["scr_" + name](c, p); box(c, 178, 16, 144, 34, 17, (.02, .02, .025)); c.restore()

def render_kinetic(item, folder, beat=2.0, cta=2.2):
    beats = [dict(b) for b in item["beats"]] + [{"text": item.get("cta", "See yours in a *free demo*"), "screen": item.get("cta_screen", "cta")}]
    if len(beats) > 4: beat = 1.65
    for b in beats: assert b["screen"] in SCREENS, b["screen"]
    durs = [beat] * (len(beats) - 1) + [cta]; total = sum(durs); N = round(total * FPS); os.makedirs(folder, exist_ok=True); base = static(); mp4 = os.path.join(folder, "reel.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", mp4], stdin=subprocess.PIPE)
    def frame(T, cover=False):
        s = C.ImageSurface(C.FORMAT_RGB24, W, H); c = C.Context(s); c.set_source_surface(base); c.paint(); a = 0
        for i, d in enumerate(durs):
            if T < a + d or i == len(durs) - 1: break
            a += d
        p = T - a; b = beats[i]
        # search tag: always on screen
        face(c, 34, fam="Inter"); tw = width(c, item["tag"].upper()); rr(c, 540 - tw / 2 - 30, 236, tw + 60, 66, 33); c.set_source_rgba(*LIME, .95); c.set_line_width(3); c.stroke(); txt(c, 540, 281, item["tag"].upper(), 34, LIME, center=True)
        # scene: whip-slide between beats; the last beat slides back into beat 1 so the loop has no seam
        sl = .22; nxt = beats[(i + 1) % len(beats)]; u = cl((p - (d - sl)) / sl); u = u * u * (3 - 2 * u)
        def drift(k): return 2 * math.pi * k / total
        TT = T
        c.save(); c.translate(-W * u, 0); scene(c, b["screen"], p + (sl if i == 0 or True else 0), TT * 1.0, d, None); c.restore()
        if u > 0: c.save(); c.translate(W * (1 - u), 0); scene(c, nxt["screen"], p - (d - sl), TT, d, None); c.restore()
        headline(c, b["text"], 9 if cover else p, d)
        return s
    for n in range(N):
        s = frame(n / FPS); s.flush(); ff.stdin.write(bytes(s.get_data()))
    ff.stdin.close(); assert ff.wait() == 0
    s = frame(1.35, True); png = os.path.join(folder, "c.png"); s.write_to_png(png); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", png, "-q:v", "2", os.path.join(folder, "cover.jpg")], check=True); os.remove(png)
    open(os.path.join(folder, "caption.txt"), "w").write(item["caption"].strip() + "\n")
    if os.path.exists(os.path.join(folder, "music.txt")): os.remove(os.path.join(folder, "music.txt"))
    from make_music import add_music
    add_music(folder); return round(total, 1)
