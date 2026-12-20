"""Marketing Bot flyer maker. Usage: python3 .github/scripts/make_feed.py items.json YYYY-MM-DD
items.json = list of {tag, head, sub, caption}; one flyer per day from the start date into feed/queue/.
Needs Pillow + Inter fonts (falls back to DejaVu if Inter is missing)."""
import json, datetime as dt, os, sys
from PIL import Image, ImageDraw, ImageFont
import pathlib; REPO=str(pathlib.Path(__file__).resolve().parents[2])
F="/usr/share/fonts/opentype/inter/"
def font(n,s):
    try: return ImageFont.truetype(F+n,s)
    except OSError: return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if "Bold" in n or "Semi" in n else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",int(s*0.92))
BG=(17,17,20); LIME=(212,245,122); WHITE=(246,246,243); GREY=(170,170,175)
def wrap(d,text,f,w):
    out=[];line=""
    for word in text.split():
        t=(line+" "+word).strip()
        if d.textlength(t,font=f)<=w: line=t
        else: out.append(line); line=word
    out.append(line); return out
def render(item,path):
    item=dict(item,head=_no_emoji(item["head"]),sub=_no_emoji(item.get("sub","")),tag=_no_emoji(item.get("tag","")))
    im=Image.new("RGB",(1080,1350),BG); d=ImageDraw.Draw(im)
    # brand mark
    d.rounded_rectangle((80,80,150,150),14,fill=LIME)
    d.line((100,130,130,100),fill=BG,width=8); d.line((108,100,130,100),fill=BG,width=8); d.line((130,100,130,122),fill=BG,width=8)
    d.text((172,92),"Custom Crafted Sites",font=font("Inter-SemiBold.otf",38),fill=WHITE)
    d.text((80,200),item["tag"].upper(),font=font("Inter-SemiBold.otf",30),fill=LIME)
    y=260; hf=font("InterDisplay-Bold.otf",96)
    for l in wrap(d,item["head"],hf,920): d.text((80,y),l,font=hf,fill=WHITE); y+=108
    y+=30; bf=font("Inter-Regular.otf",42)
    for l in wrap(d,item["sub"],bf,920): d.text((80,y),l,font=bf,fill=GREY); y+=58
    # CTA box
    d.rounded_rectangle((80,1040,1000,1200),28,fill=LIME)
    d.text((120,1068),"Free demo + free business audit",font=font("Inter-Bold.otf",44),fill=BG)
    d.text((120,1130),"customcraftedsites.org/book",font=font("Inter-SemiBold.otf",36),fill=BG)
    d.text((80,1240),"(516) 288-5999  ·  Nassau + Suffolk  ·  @ccswebsitesli",font=font("Inter-Regular.otf",32),fill=GREY)
    im.save(path,quality=88)
def render_slide(i, n, slide, path):
    """Carousel slide (1080x1350). slide = {head, sub}. Slide 1 = hook, last = CTA."""
    im = Image.new("RGB", (1080, 1350), BG); d = ImageDraw.Draw(im)
    d.rounded_rectangle((80, 80, 150, 150), 14, fill=LIME)
    d.line((100, 130, 130, 100), fill=BG, width=8); d.line((108, 100, 130, 100), fill=BG, width=8); d.line((130, 100, 130, 122), fill=BG, width=8)
    d.text((172, 92), "Custom Crafted Sites", font=font("Inter-SemiBold.otf", 38), fill=WHITE)
    d.text((900, 98), f"{i}/{n}", font=font("Inter-SemiBold.otf", 34), fill=GREY)
    hf = font("InterDisplay-Bold.otf", 104 if i == 1 else 88)
    y = 330 if i == 1 else 280
    for l in wrap(d, slide["head"], hf, 920): d.text((80, y), l, font=hf, fill=LIME if i == 1 else WHITE); y += (116 if i == 1 else 100)
    y += 30; bf = font("Inter-Regular.otf", 44)
    for l in wrap(d, slide.get("sub", ""), bf, 920): d.text((80, y), l, font=bf, fill=GREY); y += 60
    if i == n:
        d.rounded_rectangle((80, 1040, 1000, 1200), 28, fill=LIME)
        d.text((120, 1068), "Free demo + free business audit", font=font("Inter-Bold.otf", 44), fill=BG)
        d.text((120, 1130), "customcraftedsites.org/book", font=font("Inter-SemiBold.otf", 36), fill=BG)
    else:
        d.text((80, 1180), "Swipe  →", font=font("Inter-SemiBold.otf", 42), fill=LIME)
    d.text((80, 1260), "(516) 288-5999  ·  Nassau + Suffolk  ·  @ccswebsitesli", font=font("Inter-Regular.otf", 30), fill=GREY)
    im.save(path, quality=88)


def render_carousel(item, folder):
    """item = {slides:[{head,sub},...], caption}. Writes folder/slide1..N.jpg + caption.txt."""
    os.makedirs(folder, exist_ok=True)
    n = len(item["slides"])
    for i, s in enumerate(item["slides"], 1):
        render_slide(i, n, {"head": _no_emoji(s["head"]), "sub": _no_emoji(s.get("sub", ""))}, f"{folder}/slide{i}.jpg")
    open(f"{folder}/caption.txt", "w").write(item["caption"])


def render_reel_frame(i, n, slide, path):
    """Vertical Reel frame (1080x1920). Frame 1 = hook, last = CTA."""
    im = Image.new("RGB", (1080, 1920), BG); d = ImageDraw.Draw(im)
    d.rounded_rectangle((80, 120, 150, 190), 14, fill=LIME)
    d.line((100, 170, 130, 140), fill=BG, width=8); d.line((108, 140, 130, 140), fill=BG, width=8); d.line((130, 140, 130, 162), fill=BG, width=8)
    d.text((172, 132), "Custom Crafted Sites", font=font("Inter-SemiBold.otf", 38), fill=WHITE)
    hf = font("InterDisplay-Bold.otf", 112 if i == 1 else 96)
    lines = wrap(d, slide["head"], hf, 920)
    sub = wrap(d, slide.get("sub", ""), font("Inter-Regular.otf", 48), 920)
    h = len(lines) * (124 if i == 1 else 108) + 40 + len(sub) * 66
    y = max(320, (1920 - h) // 2 - 80)
    for l in lines: d.text((80, y), l, font=hf, fill=LIME if i == 1 else WHITE); y += (124 if i == 1 else 108)
    y += 40
    for l in sub: d.text((80, y), l, font=font("Inter-Regular.otf", 48), fill=GREY); y += 66
    if i == n:
        d.rounded_rectangle((80, 1500, 1000, 1670), 28, fill=LIME)
        d.text((120, 1530), "Free demo + free business audit", font=font("Inter-Bold.otf", 46), fill=BG)
        d.text((120, 1596), "customcraftedsites.org/book", font=font("Inter-SemiBold.otf", 38), fill=BG)
    d.text((80, 1740), "(516) 288-5999  ·  Nassau + Suffolk", font=font("Inter-Regular.otf", 34), fill=GREY)
    im.save(path, quality=92)


# Reel themes per beat: (background, headline, sub text). Bright + high contrast (VIEW LESSONS).
REEL_THEMES = [(LIME, BG, (40, 48, 30)), (WHITE, BG, (70, 70, 76)), (BG, LIME, GREY)]


def _no_emoji(t):
    """Inter has no emoji glyphs (they render as 'NO GLYPH' boxes), so drop them from on-screen text."""
    import re
    return re.sub(r"\s{2,}", " ", "".join(c for c in t if ord(c) < 0x2190 or c in "–—’“”•")).strip()


def _reel_layer(i, n, slide, search, fg, sub_c):
    """Transparent text block for one beat (headline + sub [+ search tag on beat 1, CTA on last])."""
    slide = {"head": _no_emoji(slide["head"]), "sub": _no_emoji(slide.get("sub", ""))}
    lay = Image.new("RGBA", (1080, 1500), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    y = 40
    if i == 1 and search:
        tf = font("Inter-Bold.otf", 40); tw = d.textlength(search.upper(), font=tf)
        d.rounded_rectangle((80, y, 80 + tw + 56, y + 76), 38, fill=fg)
        d.text((108, y + 14), search.upper(), font=tf, fill=LIME if fg == BG else BG); y += 130
    size = 132 if i == 1 else 116
    hf = font("InterDisplay-Bold.otf", size)
    for l in wrap(d, slide["head"], hf, 920): d.text((80, y), l, font=hf, fill=fg); y += int(size * 1.1)
    y += 30; sf = font("Inter-SemiBold.otf", 52)
    for l in wrap(d, slide.get("sub", ""), sf, 920): d.text((80, y), l, font=sf, fill=sub_c); y += 70
    if i == n:
        y += 50; box = BG if fg == BG else LIME; txt = LIME if box == BG else BG
        d.rounded_rectangle((80, y, 1000, y + 250), 32, fill=box)
        d.text((120, y + 30), "Tap the link in our bio", font=font("Inter-Bold.otf", 50), fill=txt)
        d.text((120, y + 100), "Free demo + free business audit", font=font("Inter-SemiBold.otf", 42), fill=txt)
        d.text((120, y + 165), "customcraftedsites.org/book", font=font("Inter-SemiBold.otf", 42), fill=txt)
        y += 250
    return lay.crop((0, 0, 1080, min(1500, y + 40)))


def _ease(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3


def _reel_frame(theme, layer, t, dur, last, cover=False):
    """One video frame. Text is ALREADY readable at t=0 and moving (slam-in from the right + pop),
    keeps a slow push-in, a lime/dark bar sweeps across; the last beat slides out left so the loop
    cuts straight back into frame 1 (same direction, no fade)."""
    bg, fg, _ = theme
    im = Image.new("RGB", (1080, 1920), bg); d = ImageDraw.Draw(im)
    # moving accent bar (constant motion every frame)
    bar = BG if bg != BG else LIME
    bx = int(-400 + ((t / max(dur, 0.1)) * 1500)) if not cover else 600
    d.polygon([(bx, 1760), (bx + 380, 1760), (bx + 300, 1800), (bx - 80, 1800)], fill=bar)
    # brand header (static)
    mark_bg = BG if bg != BG else LIME; mark_fg = bg if bg != BG else BG
    d.rounded_rectangle((80, 110, 150, 180), 14, fill=mark_bg)
    d.line((100, 160, 130, 130), fill=mark_fg, width=8); d.line((108, 130, 130, 130), fill=mark_fg, width=8); d.line((130, 130, 130, 152), fill=mark_fg, width=8)
    d.text((172, 122), "Custom Crafted Sites", font=font("Inter-SemiBold.otf", 38), fill=fg)
    d.text((80, 1830), "(516) 288-5999  ·  Long Island, NY", font=font("Inter-Regular.otf", 34), fill=fg)
    if cover: e, out = 1.0, 0.0
    else:
        e = _ease(t / 0.28)
        out = _ease((t - (dur - 0.22)) / 0.22) if last else 0.0
    scale = (1.12 - 0.12 * e) * (1 + 0.035 * (t / max(dur, 0.1)))
    dx = int(160 * (1 - e)) - int(1200 * out)
    w, h = layer.size; L = layer.resize((int(w * scale), int(h * scale)), Image.BILINEAR)
    y = max(260, (1920 - L.size[1]) // 2 - 40)
    x = dx - int((L.size[0] - 1080) / 2)
    im.paste(L, (x, y), L)
    return im


def render_reel(item, folder, secs=2.6):
    """item = {reel:[{head,sub},...], caption, optional search}. Writes folder/reel.mp4 (1080x1920, H.264, 30 fps,
    kinetic text that already moves on frame 1, hard cuts on the beat, loop-friendly ending) + cover.jpg + caption.txt.
    Music is added by make_music.add_music (original beat, never copyrighted)."""
    import subprocess
    os.makedirs(folder, exist_ok=True)
    frames = item["reel"]; n = len(frames); fps = 30
    search = item.get("search", "")
    themes = [REEL_THEMES[0] if (i == 1 or i == n) else REEL_THEMES[1 + (i % 2)] for i in range(1, n + 1)]
    layers = [_reel_layer(i, n, s, search, themes[i - 1][1], themes[i - 1][2]) for i, s in enumerate(frames, 1)]
    args = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(fps), "-i", "-",
            "-f", "lavfi", "-t", "60", "-i", "anullsrc=r=44100:cl=stereo", "-map", "0:v", "-map", "1:a", "-shortest",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "64k",
            "-movflags", "+faststart", f"{folder}/reel.mp4"]
    p = subprocess.Popen(args, stdin=subprocess.PIPE)
    for i in range(n):
        dur = secs + (0.5 if i == n - 1 else 0)
        for k in range(int(round(dur * fps))):
            p.stdin.write(_reel_frame(themes[i], layers[i], k / fps, dur, i == n - 1).tobytes())
    p.stdin.close()
    if p.wait() != 0: raise RuntimeError("ffmpeg failed")
    _reel_frame(themes[0], layers[0], 0, secs, False, cover=True).save(f"{folder}/cover.jpg", quality=92)
    open(f"{folder}/caption.txt", "w").write(item["caption"])
    try:  # every Reel gets an original beat (never silent, no copyrighted music)
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import make_music; make_music.add_music(folder)
    except Exception as e:
        print("music skipped:", e)


if __name__=="__main__":
    items=json.load(open(sys.argv[1])); start=dt.date.fromisoformat(sys.argv[2])
    os.makedirs(f"{REPO}/feed/queue",exist_ok=True)
    for i,it in enumerate(items):
        day=(start+dt.timedelta(days=i)).isoformat()
        if it.get("reel"):
            render_reel(it,f"{REPO}/feed/queue/{day}")
            continue
        if it.get("slides"):
            render_carousel(it,f"{REPO}/feed/queue/{day}")
            continue
        render(it,f"{REPO}/feed/queue/{day}.jpg")
        open(f"{REPO}/feed/queue/{day}.txt","w").write(it["caption"])
    print(len(items))
