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
        render_slide(i, n, s, f"{folder}/slide{i}.jpg")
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


def render_reel(item, folder, secs=2.6):
    """item = {reel:[{head,sub},...], caption}. Writes folder/reel.mp4 (1080x1920, H.264, silent AAC) + cover.jpg + caption.txt."""
    import subprocess, tempfile
    os.makedirs(folder, exist_ok=True)
    frames = item["reel"]; n = len(frames)
    tmp = tempfile.mkdtemp()
    for i, s in enumerate(frames, 1):
        render_reel_frame(i, n, s, f"{tmp}/f{i}.jpg")
    fade = 0.35
    args = ["ffmpeg", "-y", "-loglevel", "error"]
    for i in range(1, n + 1):
        args += ["-loop", "1", "-t", str(secs + (1.2 if i == n else 0)), "-i", f"{tmp}/f{i}.jpg"]
    args += ["-f", "lavfi", "-t", "60", "-i", "anullsrc=r=44100:cl=stereo"]
    chain = ""; last = "[0:v]"; off = 0.0
    for i in range(1, n):
        off += secs - fade
        out = f"[v{i}]"
        chain += f"{last}[{i}:v]xfade=transition=fade:duration={fade}:offset={off:.2f}{out};"
        last = out
    chain += f"{last}format=yuv420p,fps=30[vout]"
    args += ["-filter_complex", chain, "-map", "[vout]", "-map", f"{n}:a", "-shortest",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-c:a", "aac", "-b:a", "64k",
             "-movflags", "+faststart", f"{folder}/reel.mp4"]
    subprocess.run(args, check=True)
    import shutil; shutil.copy(f"{tmp}/f1.jpg", f"{folder}/cover.jpg")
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
