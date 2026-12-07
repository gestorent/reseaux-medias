#!/usr/bin/env python3
"""Reel « choc » Gestorent 9:16, 7 à 10 s, sans IA (REGLES § 8).
Usage : reel.py <reel.json> <langue fr|de> <dossier-captures> <sortie.mp4>
Le JSON décrit des scènes jouées l'une après l'autre :
  {"type":"choc", "d":1.6, "fond":"terra|choco|creme|rouge", "lignes":{"fr":["TON", "*EXCEL*"]}, "barre":{"ligne":0,"t":0.9,"par":{"fr":"10 MIN"}}}
  {"type":"capture", "d":2.6, "fond":"creme", "titre":{"fr":"…"}, "image":"loyers-{L}.png", "zone":[x0,y0,x1,y1],
     "surligne":[x0,y0,x1,y1], "tampon":{"fr":"✓ PAYÉ"}}
  {"type":"fin", "d":2.4, "fond":"choco", "offre":{"fr":"Gratuit|pour 1 location"}, "lien":{"fr":"gestorent.ch"}}
Dans les lignes, *mot* passe dans la couleur d'accent. Le son (rythme, impacts, souffles) est synthétisé ici : aucun droit tiers."""
import json, math, os, subprocess, sys, tempfile, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

R = json.load(open(sys.argv[1], encoding="utf-8")); L = sys.argv[2]; DC = sys.argv[3]; OUT = sys.argv[4]
ICI = os.path.dirname(os.path.abspath(__file__)); W, H, FPS = 1080, 1920, 30
F = "/usr/share/fonts/opentype/inter/%s.otf"
def font(n, s): return ImageFont.truetype(F % n, s)
FONDS = {"terra": ((196,106,58), (255,247,238), (61,36,16)),
         "choco": ((61,36,16), (241,232,219), (224,154,110)),
         "creme": ((241,232,219), (61,36,16), (196,106,58)),
         "rouge": ((168,40,40), (255,244,240), (255,214,160))}
def tx(v): return v[L] if isinstance(v, dict) else v
def ease_out(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def pop(x):  # 0→1 avec léger dépassement
    x = min(max(x, 0), 1); c = 1.70158; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def ligne_img(txt, taille, fg, acc, police="InterDisplay-Black"):
    """Une ligne, mots *accent* colorés ; renvoie une image RGBA serrée."""
    f = font(police, taille); morceaux = []
    for i, m in enumerate(txt.split("*")): morceaux.append((m, acc if i % 2 else fg))
    lw = sum(ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(m, font=f) for m, _ in morceaux)
    asc, desc = f.getmetrics(); im = Image.new("RGBA", (int(lw) + 20, asc + desc + 10)); d = ImageDraw.Draw(im); x = 10
    for m, c in morceaux: d.text((x, 5), m, font=f, fill=c); x += d.textlength(m, font=f)
    return im

def taille_auto(txt, maxw, t0):
    t = t0
    while t > 60 and ligne_img(txt, t, "white", "white").size[0] > maxw: t -= 6
    return t

def coller(base, im, cx, cy, s=1.0, rot=0.0, alpha=1.0):
    if s != 1.0: im = im.resize((max(1, int(im.size[0] * s)), max(1, int(im.size[1] * s))), Image.LANCZOS)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1: a = im.getchannel("A").point(lambda p: int(p * alpha)); im = im.copy(); im.putalpha(a)
    base.alpha_composite(im, (int(cx - im.size[0] / 2), int(cy - im.size[1] / 2)))

def arrondi(im, r):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, *im.size), r, fill=255)
    o = Image.new("RGBA", im.size); o.paste(im, (0, 0), m); return o

def ombre(im, r, pad=40):
    o = Image.new("RGBA", (im.size[0] + 2 * pad, im.size[1] + 2 * pad))
    sh = arrondi(Image.new("RGBA", im.size, (0, 0, 0, 110)), r); o.paste(sh, (pad, pad + 16), sh)
    o = o.filter(ImageFilter.GaussianBlur(18)); o.alpha_composite(im, (pad, pad)); return o

def logo(fond):
    clair = sum(FONDS[fond][0]) > 400
    return Image.open(os.path.join(ICI, "logo-clair.png" if clair else "logo-sombre.png")).convert("RGBA")

def pastille_logo(largeur=300):
    lg = Image.open(os.path.join(ICI, "logo-clair.png")).convert("RGBA")
    lg = lg.resize((largeur, int(largeur * lg.size[1] / lg.size[0])), Image.LANCZOS)
    p = Image.new("RGBA", (lg.size[0] + 56, lg.size[1] + 36), (255, 255, 255, 236)); p = arrondi(p, (lg.size[1] + 36) // 2)
    p.alpha_composite(lg, (28, 18)); return p

# ---------- scènes ----------
class Choc:
    def __init__(s, sc):
        s.sc = sc; s.bg, s.fg, s.acc = FONDS[sc.get("fond", "terra")]
        lignes = tx(sc["lignes"]); t0 = sc.get("taille", 190)
        s.imgs = [ligne_img(l, taille_auto(l.replace("*", ""), 960, t0), s.fg, s.acc) for l in lignes]
        s.pas = sc.get("pas", 0.22)
        b = sc.get("barre")
        if b:
            s.b = b; par = tx(b["par"]); s.par = ligne_img(par, taille_auto(par.replace("*", ""), 960, t0), s.acc, s.fg)
    def frame(s, t):
        im = Image.new("RGBA", (W, H), s.bg + (255,))
        hs = [i.size[1] * 0.92 for i in s.imgs]
        if s.sc.get("barre"): hs.append(s.par.size[1] * 0.92)
        y = (H - sum(hs)) / 2 - 40
        # secousse à l'arrivée de chaque ligne
        k = 0
        for i, li in enumerate(s.imgs):
            ti = t - i * s.pas
            if ti < 0: y += hs[i]; continue
            if ti < 0.12: k = max(k, (0.12 - ti) / 0.12)
            sc = 1.0 + 0.6 * (1 - pop(ti / 0.22)) if ti < 0.22 else 1.0
            sc *= 1 + 0.02 * t  # lente poussée
            coller(im, li, W / 2, y + hs[i] / 2, sc)
            if s.sc.get("barre") and s.b["ligne"] == i and t > s.b["t"]:
                p = ease_out((t - s.b["t"]) / 0.18); w = li.size[0] * sc
                d = ImageDraw.Draw(im); x0 = W / 2 - w / 2
                d.line((x0, y + hs[i] / 2 + 6, x0 + w * p, y + hs[i] / 2 - 6), fill=(220, 30, 30), width=26)
            y += hs[i]
        if s.sc.get("barre"):
            tb = t - s.b["t"] - 0.25
            if tb > 0:
                if tb < 0.12: k = max(k, (0.12 - tb) / 0.12)
                sc = 1.0 + 0.8 * (1 - pop(tb / 0.25)) if tb < 0.25 else 1.0
                coller(im, s.par, W / 2, y + hs[-1] / 2 + 20, sc, rot=-4)
        if k:
            dx, dy = int(18 * k * math.sin(t * 90)), int(14 * k * math.cos(t * 70))
            im = Image.fromarray(np.roll(np.roll(np.asarray(im), dx, axis=1), dy, axis=0))
        coller(im, pastille_logo(230), W / 2, 150, 1.0, alpha=0.95) if s.sc.get("logo", True) else None
        return im

class Capture:
    def __init__(s, sc):
        s.sc = sc; s.bg, s.fg, s.acc = FONDS[sc.get("fond", "creme")]
        src = Image.open(os.path.join(DC, sc["image"].replace("{L}", L))).convert("RGBA")
        z = sc.get("zone", [0, 0, *src.size]); s.z = z; cap = src.crop(z)
        s.cw = 1000; s.k = s.cw / cap.size[0]; cap = cap.resize((s.cw, int(cap.size[1] * s.k)), Image.LANCZOS)
        s.carte = ombre(arrondi(cap, 34), 34)
        titre = tx(sc.get("titre", "")); s.titres = [ligne_img(l, taille_auto(l.replace("*", ""), 980, sc.get("taille", 104)), s.fg, s.acc)
                                                    for l in titre.split("|") if l]
        tp = sc.get("tampon")
        if tp:
            t_ = tx(tp); f = font("InterDisplay-Black", 96); w = int(ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(t_, font=f))
            st = Image.new("RGBA", (w + 90, 170)); d = ImageDraw.Draw(st)
            col = tuple(sc.get("tampon_couleur", (34, 139, 34)))
            d.rounded_rectangle((6, 6, w + 84, 164), 30, outline=col + (255,), width=12, fill=(255, 255, 255, 230))
            d.text((45, 22), t_, font=f, fill=col); s.tampon = st
    def frame(s, t):
        im = Image.new("RGBA", (W, H), s.bg + (255,))
        y = 330
        for i, li in enumerate(s.titres):
            ti = t - i * 0.15; a = ease_out(ti / 0.25)
            if ti > 0: coller(im, li, W / 2, y + li.size[1] / 2 + 60 * (1 - a), 1.0, alpha=a)
            y += li.size[1] * 0.95
        a = ease_out((t - 0.1) / 0.35); zoom = 1.06 + 0.08 * t / s.sc["d"]
        cy = max(y + 80 + s.carte.size[1] * zoom / 2, 1120) + 700 * (1 - a)
        carte = s.carte.copy()
        if s.sc.get("surligne") and t > 0.6:
            x0, y0, x1, y1 = s.sc["surligne"]; z = s.z; pad = 40
            r = [(x0 - z[0]) * s.k + pad - 10, (y0 - z[1]) * s.k + pad - 10, (x1 - z[0]) * s.k + pad + 10, (y1 - z[1]) * s.k + pad + 10]
            p = 0.5 + 0.5 * math.sin((t - 0.6) * 9); d = ImageDraw.Draw(carte)
            d.rounded_rectangle(r, 22, outline=s.acc + (int(150 + 105 * p),), width=10)
        coller(im, carte, W / 2, cy, zoom)
        if s.sc.get("tampon"):
            tt = t - s.sc.get("tampon_t", 1.1)
            if tt > 0:
                sc = 1.0 + 1.2 * (1 - pop(tt / 0.2)) if tt < 0.2 else 1.0
                coller(im, s.tampon, W / 2 + 180, cy + s.carte.size[1] * zoom / 2 - 40, sc, rot=-9)
        coller(im, pastille_logo(230), W / 2, 150, 1.0, alpha=0.95)
        return im

class Fin:
    def __init__(s, sc):
        s.sc = sc; s.bg, s.fg, s.acc = FONDS[sc.get("fond", "choco")]
        if sc.get("fond", "choco") == "terra": s.lg = pastille_logo(620)
        else: s.lg = logo(sc.get("fond", "choco")); s.lg = s.lg.resize((760, int(760 * s.lg.size[1] / s.lg.size[0])), Image.LANCZOS)
        s.lignes = [ligne_img(l, taille_auto(l.replace("*", ""), 960, 118 if i == 0 else 78), s.fg, s.acc,
                              "InterDisplay-Black" if i == 0 else "InterDisplay-Bold") for i, l in enumerate(tx(sc["offre"]).split("|"))]
        lien = tx(sc.get("lien", {"fr": "gestorent.ch", "de": "gestorent.ch/de"})); f = font("InterDisplay-Black", 78)
        w = int(ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(lien, font=f))
        p = Image.new("RGBA", (w + 130, 150)); d = ImageDraw.Draw(p); d.rounded_rectangle((0, 0, w + 129, 149), 75, fill=s.acc + (255,))
        d.text((65, 26), lien, font=f, fill=s.bg if sum(s.acc) > 400 else (255, 255, 255)); s.pill = p
    def frame(s, t):
        im = Image.new("RGBA", (W, H), s.bg + (255,))
        a = ease_out(t / 0.3); coller(im, s.lg, W / 2, 560 - 40 * (1 - a), 0.9 + 0.1 * a, alpha=a)
        y = 760
        for i, li in enumerate(s.lignes):
            ti = t - 0.15 - i * 0.12
            if ti > 0:
                sc = 1.0 + 0.4 * (1 - pop(ti / 0.22)) if ti < 0.22 else 1.0
                coller(im, li, W / 2, y + li.size[1] / 2, sc)
            y += li.size[1] * 1.05
        tp = t - 0.55
        if tp > 0:
            sc = (1.0 + 0.5 * (1 - pop(tp / 0.25)) if tp < 0.25 else 1.0) * (1 + 0.035 * math.sin(tp * 7))
            coller(im, s.pill, W / 2, y + 160, sc)
        return im

TYPES = {"choc": Choc, "capture": Capture, "fin": Fin}
scenes = [(TYPES[sc["type"]](sc), sc["d"]) for sc in R["scenes"]]
total = sum(d for _, d in scenes); coupes = np.cumsum([0] + [d for _, d in scenes])[:-1]

# ---------- image ----------
tmp = tempfile.mkdtemp(); muet = os.path.join(tmp, "v.mp4")
ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", muet], stdin=subprocess.PIPE)
n = int(round(total * FPS))
for i in range(n):
    t = i / FPS; k = max(j for j in range(len(scenes)) if coupes[j] <= t + 1e-9); tl = t - coupes[k]
    fr = scenes[k][0].frame(tl).convert("RGB")
    if k > 0 and tl < 0.07:  # flash blanc à la coupe
        fr = Image.blend(fr, Image.new("RGB", (W, H), (255, 255, 255)), 0.7 * (1 - tl / 0.07))
    ff.stdin.write(fr.tobytes())
ff.stdin.close(); ff.wait()

# ---------- son synthétisé ----------
SR = 48000; N = int(total * SR) + SR; a = np.zeros(N); rng = np.random.default_rng(7)
bpm = R.get("bpm", 124); beat = 60 / bpm
def add(sig, t):
    i = int(t * SR); j = min(N, i + len(sig)); a[i:j] += sig[: j - i]
def kick():
    tt = np.arange(int(0.35 * SR)) / SR; f = 45 + 110 * np.exp(-tt * 28)
    return 0.9 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9)
def hat():
    s = rng.standard_normal(int(0.05 * SR)); s = np.diff(s, prepend=0); return 0.12 * s * np.exp(-np.arange(len(s)) / SR * 70)
def clap():
    s = rng.standard_normal(int(0.18 * SR)); s = s - np.convolve(s, np.ones(8) / 8, "same"); return 0.32 * s * np.exp(-np.arange(len(s)) / SR * 22)
def impact():
    tt = np.arange(int(1.2 * SR)) / SR; boom = np.sin(2 * np.pi * (38 + 40 * np.exp(-tt * 8)) * tt) * np.exp(-tt * 3.2)
    nz = rng.standard_normal(len(tt)) * np.exp(-tt * 14) * 0.35; return 0.9 * boom + nz
def souffle(d=0.35):
    m = int(d * SR); s = rng.standard_normal(m); out = np.zeros(m); y = 0
    for i in range(m):
        al = 0.02 + 0.5 * (i / m) ** 2; y += al * (s[i] - y); out[i] = y
    return 0.5 * out * np.linspace(0, 1, m) ** 1.5
def basse(freq, d):
    tt = np.arange(int(d * SR)) / SR; s = np.sign(np.sin(2 * np.pi * freq * tt)) * 0.5 + np.sin(2 * np.pi * freq * tt)
    s = np.convolve(s, np.ones(30) / 30, "same"); return 0.16 * s * np.exp(-tt * 3)
notes = [55.0, 43.65, 65.41, 49.0]
t, b = 0.0, 0
while t < total - 0.05:
    add(kick(), t); add(hat(), t + beat / 2)
    if b % 2: add(clap(), t)
    if b % 4 == 0: add(basse(notes[(b // 4) % 4], beat * 3.5), t)
    t += beat; b += 1
for c in coupes:
    add(impact(), c)
    if c > 0.4: add(souffle(), c - 0.35)
fin = int(total * SR); a = a[:fin]; a[-int(0.4 * SR):] *= np.linspace(1, 0, int(0.4 * SR))
a = np.tanh(a * 1.4); a = a / np.max(np.abs(a)) * 0.89
wav = os.path.join(tmp, "a.wav")
with wave.open(wav, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", muet, "-i", wav, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-shortest",
                "-movflags", "+faststart", OUT], check=True)
print(OUT, f"{total:.1f} s")
