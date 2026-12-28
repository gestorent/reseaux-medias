#!/usr/bin/env python3
"""Reel « choc » Gestorent 9:16, 8 à 11,5 s, sans IA (02-REGLES-MARQUE.md § 3.2).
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
F = os.path.join(ICI, "..", "polices", "%s.otf")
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
        s.imgs = [ligne_img(l, taille_auto(l.replace("*", ""), 880, t0), s.fg, s.acc) for l in lignes]
        s.pas = sc.get("pas", 0.22)
        b = sc.get("barre")
        if b:
            s.b = b; par = tx(b["par"]); s.par = ligne_img(par, taille_auto(par.replace("*", ""), 880, t0), s.acc, s.fg)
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
        titre = tx(sc.get("titre", "")); s.titres = [ligne_img(l, taille_auto(l.replace("*", ""), 880, sc.get("taille", 104)), s.fg, s.acc)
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
        s.lignes = [ligne_img(l, taille_auto(l.replace("*", ""), 860, 118 if i == 0 else 78), s.fg, s.acc,
                              "InterDisplay-Black" if i == 0 else "InterDisplay-Bold") for i, l in enumerate(tx(sc["offre"]).split("|"))]
        lien = tx(sc.get("lien", {"fr": "gestorent.ch", "de": "gestorent.ch/de"})); f = font("InterDisplay-Black", 78)
        w = int(ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(lien, font=f))
        p = Image.new("RGBA", (w + 130, 150)); d = ImageDraw.Draw(p); d.rounded_rectangle((0, 0, w + 129, 149), 75, fill=(168, 94, 55, 255))  # bouton terracotta #A85E37, 02 § 3.2
        d.text((65, 26), lien, font=f, fill=(255, 255, 255)); s.pill = p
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
    i = int(t * SR); j = min(N, i + len(sig))
    if j > i: a[i:j] += sig[: j - i]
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
# ---- styles musicaux : un par Reel (champ "musique" du JSON) ; "flash", "serenite", "confiance" viennent de ../musique ----
def mf(m): return 440 * 2 ** ((m - 69) / 12)
def env(n, dec, att=0.003):
    tt = np.arange(n) / SR; e = np.exp(-tt * dec); k = int(att * SR); e[:k] *= np.linspace(0, 1, k); return e
def lp(x, al):
    y = np.zeros_like(x); v = 0.0
    for i in range(len(x)): v += al * (x[i] - v); y[i] = v
    return y
def saw(f, n, det=0.0):
    tt = np.arange(n) / SR; o = 0
    for d in ([0] if not det else [-det, 0, det]): o = o + 2 * ((tt * f * (1 + d)) % 1) - 1
    return o / (1 if not det else 3)
def snare(dec=18, ton=185):
    n = int(0.3 * SR); tt = np.arange(n) / SR
    return 0.28 * (rng.standard_normal(n) * env(n, dec) + 0.6 * np.sin(2 * np.pi * ton * tt) * env(n, 30))
def rim():
    n = int(0.06 * SR); tt = np.arange(n) / SR; return 0.22 * np.sin(2 * np.pi * 1700 * tt) * env(n, 90)
def shaker():
    n = int(0.07 * SR); x = np.diff(rng.standard_normal(n + 1)); return 0.07 * x * np.sin(np.linspace(0, np.pi, n)) ** 2
def ohat():
    n = int(0.25 * SR); x = np.diff(rng.standard_normal(n + 1)); return 0.09 * x * env(n, 12)
def tom(f):
    n = int(0.3 * SR); tt = np.arange(n) / SR; return 0.35 * np.sin(2 * np.pi * np.cumsum(f * (1 + 0.6 * np.exp(-tt * 20))) / SR) * env(n, 10)
def sub808(f, d):
    n = int(d * SR); tt = np.arange(n) / SR; ph = 2 * np.pi * np.cumsum(f * (1 + 1.5 * np.exp(-tt * 30))) / SR
    return 0.55 * np.tanh(1.8 * np.sin(ph)) * env(n, 1.6)
def slap(f, d=0.22):
    n = int(d * SR); tt = np.arange(n) / SR
    return 0.32 * (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(4 * np.pi * f * tt) * env(n, 25)) * env(n, 9)
def pluck(f, d=0.35, br=0.995):
    n = int(d * SR); N_ = max(2, int(SR / f)); y = np.zeros(n + N_); y[:N_] = rng.uniform(-1, 1, N_)
    for i in range(N_, n + N_, N_):
        blk = y[i - N_:i]; nb = br * 0.5 * (blk + np.roll(blk, 1)); m = min(N_, n + N_ - i); y[i:i + m] = nb[:m]
    return 0.22 * y[N_:]
def piano(f, d=0.9):
    n = int(d * SR); tt = np.arange(n) / SR; o = 0
    for h, g in [(1, 1), (2, 0.45), (3, 0.22), (4, 0.12), (5, 0.06)]: o = o + g * np.sin(2 * np.pi * f * h * tt) * env(n, 2.5 + 1.8 * h)
    return 0.13 * o
def bell(f, d=0.7):
    n = int(d * SR); tt = np.arange(n) / SR
    return 0.12 * (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * f * 2.76 * tt) * env(n, 9)) * env(n, 4)
def marimba(f, d=0.35):
    n = int(d * SR); tt = np.arange(n) / SR
    return 0.2 * (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * f * 4 * tt) * env(n, 40)) * env(n, 11)
def pad(fs, d):
    n = int(d * SR); o = sum(saw(f, n, 0.006) for f in fs) / len(fs); o = lp(o, 0.06)
    e = np.minimum(1, np.arange(n) / (0.15 * SR)) * np.minimum(1, (n - np.arange(n)) / (0.1 * SR)); return 0.16 * o * e
def acid(f, d, cut):
    n = int(d * SR); x = saw(f, n); y = np.zeros(n); v1 = v2 = 0.0; e = env(n, 14)
    for i in range(n):
        al = 0.03 + cut * e[i]; v1 += al * (x[i] - v1 + 0.6 * (v1 - v2)); v2 += al * (v1 - v2); y[i] = v2
    return 0.18 * np.tanh(2 * y) * env(n, 6)
def bassesaw(f, d):
    n = int(d * SR); return 0.2 * lp(saw(f, n), 0.08) * env(n, 4)
def motif(p): return [i for i, c in enumerate(p) if c == "x"]

style = R.get("musique", "house")
if style in ("flash", "serenite", "confiance"):  # ambiances A, B, C (outils/musique/ambiances.py)
    sys.path.insert(0, os.path.join(ICI, "..", "musique")); import ambiances as AMB
    AMB.poser(muet, AMB.creer(style, n / FPS, coupes, R.get("variante", AMB.variante_de(R["scenes"]))), OUT)
    print(OUT, f"{total:.1f} s"); sys.exit()
BPM = {"house": 124, "synthwave": 100, "trap": 140, "funk": 106, "techno": 130, "pianopop": 118, "doux": 84}
bpm = R.get("bpm", BPM.get(style, 124)); beat = 60 / bpm; st = beat / 4; mesure = 16 * st
nb = int(math.ceil(total / mesure)) + 1
for m in range(nb):
    t0 = m * mesure
    if style == "house":
        notes = [55.0, 43.65, 65.41, 49.0]
        for i in range(4):
            add(kick(), t0 + i * beat); add(hat(), t0 + i * beat + beat / 2)
            if i % 2: add(clap(), t0 + i * beat)
        add(basse(notes[m % 4], beat * 3.5), t0)
    elif style == "synthwave":
        ch = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]][m % 4]
        for i in motif("x...x...x...x..."): add(kick(), t0 + i * st)
        for i in motif("....x.......x..."): add(snare(9, 200), t0 + i * st)
        for i in range(0, 16, 2): add(hat(), t0 + i * st)
        for i in range(8): add(bassesaw(mf(ch[0] - 24 + (12 if i % 2 else 0)), st * 2), t0 + i * 2 * st)
        add(pad([mf(x) for x in ch], mesure), t0)
        for i in range(16): add(0.5 * pluck(mf(ch[i % 3] + 12 + (12 if i % 8 >= 4 else 0)), 0.18, 0.99), t0 + i * st)
    elif style == "trap":
        r = [48, 48, 51, 46][m % 4]
        for i in motif("x.........x....."): add(kick(), t0 + i * st)
        add(sub808(mf(r - 12), 1.0), t0); add(sub808(mf(r - 12 + (3 if m % 2 else -2)), 0.6), t0 + 10 * st)
        add(clap(), t0 + 8 * st); add(snare(14, 220), t0 + 8 * st)
        for i in range(16):
            if i >= 12 and m % 2: add(hat(), t0 + i * st); add(0.7 * hat(), t0 + (i + 0.5) * st)
            else: add(hat(), t0 + i * st)
        for i, n_ in zip(motif("x..x..x...x.x..."), [0, 3, 7, 10, 7]): add(bell(mf(r + 24 + n_)), t0 + i * st)
    elif style == "funk":
        for i in motif("x.....x...x....."): add(kick(), t0 + i * st)
        for i in motif("....x.......x..x"): add(snare(20, 190), t0 + i * st)
        for i in range(16): add((1.3 if i % 4 == 2 else 0.6) * hat(), t0 + i * st)
        for i, n_ in zip(motif("x..x..x.x.x..x.."), [40, 40, 43, 45, 47, 45, 43]): add(slap(mf(n_)), t0 + i * st)
        for i in motif("..x...x...x...x."): [add(pluck(mf(x), 0.16, 0.97), t0 + i * st) for x in (64, 67, 71, 74)]
    elif style == "techno":
        for i in range(4):
            add(kick(), t0 + i * beat); add(0.6 * sub808(mf(33), beat * 0.45), t0 + i * beat + beat / 2); add(ohat(), t0 + i * beat + beat / 2)
        for i in motif("..x.......x..x.."): add(rim(), t0 + i * st)
        seq = [45, 45, 57, 45, 48, 45, 57, 52, 45, 45, 57, 45, 50, 48, 57, 55]
        for i, n_ in enumerate(seq): add(acid(mf(n_), st * 0.95, 0.05 + 0.35 * ((i + m * 5) % 7) / 7), t0 + i * st)
    elif style == "pianopop":
        ch = [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]][m % 4]
        for i in motif("x.......x......."): add(0.8 * kick(), t0 + i * st)
        for i in motif("....x.......x..."): add(clap(), t0 + i * st)
        for i in range(16): add(shaker(), t0 + i * st)
        for i in motif("x..x..x.x..x..x."): [add(piano(mf(x)), t0 + i * st) for x in ch]
        add(0.8 * sub808(mf(ch[0] - 24), mesure * 0.9), t0)
        for i, n_ in zip(motif("x.....x...x....."), [ch[2] + 12, ch[1] + 12, ch[0] + 12]): add(marimba(mf(n_)), t0 + i * st)
    elif style == "doux":  # fond discret sous une voix off : accords tenus et piano, sans percussion bruitée
        ch = [[60, 64, 67], [57, 60, 64], [53, 57, 60], [55, 59, 62]][m % 4]
        add(0.7 * pad([mf(x) for x in ch], mesure), t0)
        for i in motif("x.......x......."): [add(0.7 * piano(mf(x), 1.6), t0 + i * st) for x in ch]
        for i, n_ in zip(motif("..x...x...x...x."), [ch[2] + 12, ch[1] + 12, ch[0] + 12, ch[1] + 12]): add(0.35 * piano(mf(n_), 1.0), t0 + i * st)
for c in (coupes if R.get("impacts", True) else []):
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
