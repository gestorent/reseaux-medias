#!/usr/bin/env python3
"""Essais de style « histoire » (08.12.2026), inspirés du format film animé / scène encadrée / motion graphics.
Usage : essais.py <a|b|c> <sortie.mp4>   (FR seulement, sans voix ; musique tirée de reels/reel.py)
Ressources : /mnt/project-files/reseaux/styles/ et captures du compte démo."""
import json, math, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ESSAI, OUT = sys.argv[1], sys.argv[2]
ICI = os.path.dirname(os.path.abspath(__file__)); RES = os.environ.get("RESEAUX", os.path.abspath(os.path.join(ICI, "..", "..", "..")))
CAP = os.environ.get("CAPTURES", f"{RES}/captures"); W, H, FPS = 1080, 1920, 30
CHOCO, CREME, TERRA, TERRA_C = (61, 36, 16), (241, 232, 219), (196, 106, 58), (224, 154, 110)
def inter(n, s): return ImageFont.truetype(os.path.join(ICI, "..", "polices", f"{n}.otf"), s)
def serif(s, it=False): return ImageFont.truetype(os.path.join(ICI, "..", "polices", f"InstrumentSerif-{'Italic' if it else 'Regular'}.woff"), s)
def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def pop(x):
    x = min(max(x, 0), 1); c = 1.70158; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def arrondi(im, r):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, *im.size), r, fill=255)
    o = Image.new("RGBA", im.size); o.paste(im, (0, 0), m); return o
def ombre(im, r, pad=40, a=120):
    o = Image.new("RGBA", (im.size[0] + 2 * pad, im.size[1] + 2 * pad))
    sh = arrondi(Image.new("RGBA", im.size, (0, 0, 0, a)), r); o.paste(sh, (pad, pad + 18), sh)
    o = o.filter(ImageFilter.GaussianBlur(20)); o.alpha_composite(im, (pad, pad)); return o
def coller(base, im, cx, cy, s=1.0, alpha=1.0):
    if s != 1.0: im = im.resize((max(1, int(im.size[0] * s)), max(1, int(im.size[1] * s))), Image.LANCZOS)
    if alpha < 1: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda p: int(p * alpha)))
    base.alpha_composite(im, (int(cx - im.size[0] / 2), int(cy - im.size[1] / 2)))
def texte_mixte(parts, couleur_def):
    """parts = [(texte, police, couleur|None)] sur une ligne, base commune."""
    d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    w = sum(d.textlength(t, font=f) for t, f, _ in parts); asc = max(f.getmetrics()[0] for _, f, _ in parts)
    hh = asc + max(f.getmetrics()[1] for _, f, _ in parts)
    im = Image.new("RGBA", (int(w) + 20, hh + 20)); dd = ImageDraw.Draw(im); x = 10
    for t, f, c in parts:
        dd.text((x, 10 + asc - f.getmetrics()[0]), t, font=f, fill=c or couleur_def); x += dd.textlength(t, font=f)
    return im
def chip(t, fg=(230, 220, 205), bord=(120, 90, 70), taille=34):
    f = inter("Inter-Medium", taille); w = int(ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(t, font=f))
    im = Image.new("RGBA", (w + 48, taille + 30)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((1, 1, w + 46, taille + 28), (taille + 30) // 2, outline=bord, width=2, fill=(255, 255, 255, 14))
    d.text((24, 12), t, font=f, fill=fg); return im
def logo_pill(w=300):
    lg = Image.open(os.path.join(ICI, "..", "reels", "logo-clair.png")).convert("RGBA")
    lg = lg.resize((w, int(w * lg.size[1] / lg.size[0])), Image.LANCZOS)
    p = arrondi(Image.new("RGBA", (lg.size[0] + 56, lg.size[1] + 36), (255, 255, 255, 236)), (lg.size[1] + 36) // 2)
    p.alpha_composite(lg, (28, 18)); return p
class lecteur:
    """Lit une vidéo image par image (1080x1920) ; garde la dernière quand elle est finie."""
    def __init__(s, f):
        s.p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", f, "-vf", f"scale={W}:{H},fps={FPS}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                               stdout=subprocess.PIPE); s.der = None
    def suivante(s):
        b = s.p.stdout.read(W * H * 3)
        if len(b) == W * H * 3: s.der = Image.frombytes("RGB", (W, H), b)
        return s.der
def fond_grille(c1, c2, t=0):
    im = Image.new("RGBA", (W, H), c1 + (255,)); d = ImageDraw.Draw(im)
    for x in range(0, W, 90): d.line((x, 0, x, H), fill=c2 + (255,), width=1)
    for y in range(0, H, 90): d.line((0, y, W, y), fill=c2 + (255,), width=1)
    for k in range(3):  # ondes douces
        pts = [(x, 1500 + 60 * k + 40 * math.sin(x / 160 + t * 1.2 + k)) for x in range(0, W + 20, 20)]
        d.line(pts, fill=(c2[0] + 30, c2[1] + 22, c2[2] + 15, 255), width=2)
    return im
def fin_carte(t, offre, fond=CHOCO):
    im = Image.new("RGBA", (W, H), fond + (255,))
    lg = Image.open(os.path.join(ICI, "..", "reels", "logo-sombre.png")).convert("RGBA"); lg = lg.resize((720, int(720 * lg.size[1] / lg.size[0])))
    a = ease(t / 0.35); coller(im, lg, W / 2, 600, 0.9 + 0.1 * a, a)
    y = 780
    for i, (l, f, c) in enumerate(offre):
        ti = t - 0.2 - i * 0.15
        if ti > 0: li = texte_mixte([(l, f, c)], CREME); coller(im, li, W / 2, y + li.size[1] / 2 + 30 * (1 - ease(ti / 0.3)), 1, ease(ti / 0.3))
        y += f.size * 1.15
    tp = t - 0.7
    if tp > 0:
        f = inter("InterDisplay-Black", 76); w = int(ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength("gestorent.ch", font=f))
        p = Image.new("RGBA", (w + 130, 148)); d = ImageDraw.Draw(p); d.rounded_rectangle((0, 0, w + 129, 147), 74, fill=TERRA_C + (255,))
        d.text((65, 26), "gestorent.ch", font=f, fill=CHOCO)
        coller(im, p, W / 2, y + 150, (1 + 0.4 * (1 - pop(tp / 0.25)) if tp < 0.25 else 1) * (1 + 0.03 * math.sin(tp * 6)))
    return im

# ---------------- essai A : film animé 3D ----------------
def essai_a():
    D = f"{RES}/styles/test-a/plans"; segs = [(lecteur(f"{D}/p{i}.mp4"), d) for i, d in [(1, 5.2), (2, 4.6), (3, 4.4)]]
    cap = arrondi(Image.open(f"{CAP}/loyers-fr.png").convert("RGBA").crop((1300, 170, 2390, 1260)).resize((640, 640), Image.LANCZOS), 26)
    cap = ombre(cap, 26)
    def titre(t, lignes, y0):
        im = Image.new("RGBA", (W, H))
        for i, parts in enumerate(lignes):
            ti = t - i * 0.35; a = ease(ti / 0.5)
            if ti > 0:
                li = texte_mixte(parts, (255, 250, 240)); sh = Image.new("RGBA", li.size, (0, 0, 0, 0)); sh.putalpha(li.getchannel("A").point(lambda p: int(p * 0.75)))
                sh = sh.filter(ImageFilter.GaussianBlur(10)); y = y0 + i * 104 + 30 * (1 - a)
                coller(im, sh, W / 2 + 3, y + 5, 1, a); coller(im, li, W / 2, y, 1, a)
        return im
    def voile(fr, haut=True):
        g = np.linspace(0.62, 0, 700) if haut else np.linspace(0, 0.62, 700)
        a = np.asarray(fr).astype(np.float32); zone = slice(0, 700) if haut else slice(H - 700, H)
        a[zone] *= (1 - g)[:, None, None]; return Image.fromarray(a.astype(np.uint8)).convert("RGBA")
    S, I = serif(96), serif(96, True)
    def gen():
        t0 = 0
        for k, (frames, d) in enumerate(segs):
            for i in range(int(d * FPS)):
                t = i / FPS; fr = frames.suivante().copy()
                if k == 0:
                    im = voile(fr); im.alpha_composite(titre(t - 0.3, [[("Rencontrez ", S, None), ("Bernard.", I, TERRA_C)],
                                                                    [("Il loue trois", I, None)], [("appartements à Fribourg.", I, None)]], 230))
                elif k == 1:
                    im = voile(fr, False); a = ease((t - 0.3) / 0.5)
                    if t > 0.3: coller(im, cap, W / 2, 1150 + 120 * (1 - a), 0.92 + 0.08 * a, a)
                    im.alpha_composite(titre(t - 0.2, [[("Ses loyers ", S, None), ("en un coup d'œil.", I, TERRA_C)]], 1620))
                else:
                    im = voile(fr); im.alpha_composite(titre(t - 0.3, [[("Et le reste du temps,", S, None)], [("c'est pour lui.", I, TERRA_C)]], 230))
                f = inter("Inter-Medium", 30); dd = ImageDraw.Draw(im)
                dd.rounded_rectangle((W - 330, H - 120, W - 40, H - 66), 27, fill=(0, 0, 0, 120)); dd.text((W - 308, H - 112), "Scène fictive · IA", font=f, fill="white")
                yield im
        offre = [("Gratuit pour 1 location", inter("InterDisplay-Black", 82), CREME), ("sans limite de durée", inter("InterDisplay-Bold", 58), TERRA_C)]
        for i in range(int(2.8 * FPS)): yield fin_carte(i / FPS, offre)
    return gen(), 5.2 + 4.6 + 4.4 + 2.8, "pianopop", [0, 5.2, 9.8, 14.2]

# ---------------- essai B : scène encadrée + chiffre clé ----------------
def essai_b():
    frames = lecteur(f"{RES}/histoires/2026-12-12/plans/p2.mp4")
    cap = Image.open(f"{CAP}/loyers-retard-fr.png").convert("RGB").crop((1300, 170, 2390, 1260))
    CW, CH = 900, 700; FOND, GR = (38, 24, 12), (58, 40, 24)
    def carte(src_img, t):
        im = src_img
        if im.size == (W, H): im = im.crop((0, 560, W, 560 + int(W * CH / CW)))
        else: im = im.crop((0, 120, im.size[0], 120 + int(im.size[0] * CH / CW)))
        im = im.resize((CW, CH), Image.LANCZOS).convert("RGBA"); im = arrondi(im, 30)
        c = Image.new("RGBA", (CW + 12, CH + 12)); ImageDraw.Draw(c).rounded_rectangle((0, 0, CW + 11, CH + 11), 34, fill=TERRA_C + (255,))
        c.alpha_composite(im, (6, 6)); return ombre(c, 34, a=160)
    tag = Image.new("RGBA", (330, 92)); d = ImageDraw.Draw(tag); d.rounded_rectangle((0, 0, 329, 91), 18, fill=(255, 250, 244, 240))
    d.text((22, 12), "Scène fictive", font=inter("Inter-Bold", 30), fill=CHOCO); d.text((22, 50), "générée par IA", font=inter("Inter-Regular", 26), fill=(110, 95, 85))
    def bloc_chiffre(num, l1, l2, chips, t):
        im = Image.new("RGBA", (W, H)); a = pop(t / 0.3) if t < 0.3 else 1
        n = texte_mixte([(num, inter("InterDisplay-Black", 330 if len(num) < 2 else 280), TERRA)], TERRA)
        x0 = 70; coller(im, n, x0 + n.size[0] / 2, 1330, 0.4 + 0.6 * a); xt = x0 + n.size[0] + 10
        for i, l in enumerate([l1, l2]):
            ti = t - 0.15 - i * 0.12
            if ti > 0: li = texte_mixte([(l, serif(92, i == 1), None)], CREME); im.alpha_composite(li, (int(xt), int(1215 + i * 96 + 20 * (1 - ease(ti / 0.3)))))
        x, y = xt + 10, 1440
        for i, c in enumerate(chips):
            ti = t - 0.4 - i * 0.1; ch = chip(c)
            if x + ch.size[0] > W - 40: x, y = xt + 10, y + ch.size[1] + 12
            if ti > 0: im.alpha_composite(ch, (int(x), int(y)))
            x += ch.size[0] + 14
        return im
    def phrase(parts, t):
        im = Image.new("RGBA", (W, H)); a = ease(t / 0.35)
        if t > 0: li = texte_mixte(parts, CREME); coller(im, li, W / 2, 1740 + 20 * (1 - a), 1, a)
        return im
    B = inter("InterDisplay-Bold", 62)
    def gen():
        for i in range(int(5.6 * FPS)):
            t = i / FPS; im = fond_grille(FOND, GR, t); a = ease(t / 0.45)
            c = carte(frames.suivante(), t); coller(im, c, W / 2, 640 + 80 * (1 - a), 0.94 + 0.06 * a, a)
            if t > 0.5: im.alpha_composite(tag, (120, 900))
            im.alpha_composite(bloc_chiffre("1", "loyer en retard ?", "vu tout de suite.", ["Loyers", "Retards", "Rappels"], t - 0.7))
            im.alpha_composite(phrase([("Le rappel est ", B, None), ("déjà prêt.", B, TERRA_C)], t - 1.8)); yield im
        for i in range(int(4.4 * FPS)):
            t = i / FPS; im = fond_grille(FOND, GR, t + 5.6)
            c = carte(cap, t); coller(im, c, W / 2, 640, 1.0 + 0.03 * t)
            im.alpha_composite(bloc_chiffre("30", "jours d'essai", "gratuits.", ["Toutes les fonctions", "Sans carte"], t - 0.3))
            im.alpha_composite(phrase([("Ensuite, ", B, None), ("1 location reste gratuite.", B, TERRA_C)], t - 1.2)); yield im
        offre = [("Essai gratuit 30 jours", inter("InterDisplay-Black", 82), CREME), ("sans carte bancaire", inter("InterDisplay-Bold", 58), TERRA_C)]
        for i in range(int(2.6 * FPS)): yield fin_carte(i / FPS, offre, FOND)
    return gen(), 5.6 + 4.4 + 2.6, "synthwave", [0, 5.6, 10.0]

# ---------------- essai C : motion graphics ----------------
def essai_c():
    noms = ["Loyers", "Banque", "Rappels", "Documents", "Hypothèques"]
    ico = Image.open(os.path.join(ICI, "..", "histoires", "icone.png")).convert("RGBA").resize((300, 300), Image.LANCZOS); ico = arrondi(ico, 66)
    def fond(t):
        y, x = np.mgrid[0:H, 0:W]; r = np.sqrt((x - W / 2) ** 2 + (y - 980) ** 2) / 900
        g = np.clip(1 - r, 0, 1) ** 1.6 * (0.85 + 0.15 * math.sin(t * 2))
        a = np.empty((H, W, 3)); base = np.array([30, 16, 8.]); hi = np.array([150, 70, 30.])
        a[:] = base + (hi - base) * g[..., None]; return Image.fromarray(a.astype(np.uint8)).convert("RGBA")
    FONDS = [fond(k * 0.2) for k in range(32)]
    def carre(k, s=1.0):
        im = Image.new("RGBA", (120, 120)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, 119, 119), 26, fill=(255, 196, 120, 255) if k % 2 == 0 else TERRA_C + (255,)); return im
    S, I = serif(120), serif(120, True); B = inter("InterDisplay-Bold", 58)
    def gen():
        n = int(9.0 * FPS)
        for i in range(n):
            t = i / FPS; im = FONDS[i % 32].copy(); d = ImageDraw.Draw(im)
            # titre
            if t < 4.6:
                l1 = texte_mixte([("Loyers, banque,", S, None)], CREME); l2 = texte_mixte([("rappels, documents…", I, TERRA_C)], CREME)
                coller(im, l1, W / 2, 330, 1, ease(t / 0.5)); coller(im, l2, W / 2, 450, 1, ease((t - 0.3) / 0.5))
            else:
                tt = t - 4.6
                l1 = texte_mixte([("Tout votre parc,", S, None)], CREME); l2 = texte_mixte([("au même endroit.", I, TERRA_C)], CREME)
                coller(im, l1, W / 2, 330 + 30 * (1 - ease(tt / 0.4)), 1, ease(tt / 0.4)); coller(im, l2, W / 2, 450, 1, ease((tt - 0.25) / 0.4))
            cx, cy, R = W / 2, 1000, 330
            fusion = ease((t - 3.8) / 0.7)
            if fusion < 1:
                d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=(255, 220, 180, int(160 * (1 - fusion))), width=4)
            for k, nm in enumerate(noms):
                tk = t - 0.4 - k * 0.18
                if tk < 0: continue
                ang = -math.pi / 2 + k * 2 * math.pi / 5 + t * 0.35
                rr = R * (1 - fusion); x, y = cx + rr * math.cos(ang), cy + rr * math.sin(ang)
                s = (pop(tk / 0.3) if tk < 0.3 else 1) * (1 - 0.6 * fusion)
                coller(im, carre(k), x, y, s, 1 - fusion * 0.9)
                if fusion < 0.3 and tk > 0.3:
                    ch = chip(nm, fg=CREME, bord=(220, 170, 130), taille=32)
                    coller(im, ch, x, y + (95 if math.sin(ang) > -0.2 else -95), 1, ease((tk - 0.3) / 0.3) * (1 - fusion / 0.3))
            if t > 4.3:
                tt = t - 4.3; coller(im, ico, cx, cy, (pop(tt / 0.35) if tt < 0.35 else 1) * (1 + 0.02 * math.sin(tt * 5)))
            if t > 5.6:
                tt = t - 5.6
                for j, parts in enumerate([[("1", inter("InterDisplay-Black", 96), TERRA_C), (" application. ", B, None),
                                            ("0", inter("InterDisplay-Black", 96), TERRA_C), (" tableur.", B, None)]]):
                    li = texte_mixte(parts, CREME); coller(im, li, W / 2, 1520 + 25 * (1 - ease(tt / 0.4)), 1, ease(tt / 0.4))
            if t > 6.6:
                tt = t - 6.6; li = texte_mixte([("Gratuit pour 1 location, sans limite de durée", inter("InterDisplay-Medium", 42), None)], (235, 215, 195))
                coller(im, li, W / 2, 1650, 1, ease(tt / 0.4))
                f = inter("InterDisplay-Black", 70); w = int(ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength("gestorent.ch", font=f))
                p = Image.new("RGBA", (w + 120, 136)); dd = ImageDraw.Draw(p); dd.rounded_rectangle((0, 0, w + 119, 135), 68, fill=TERRA_C + (255,))
                dd.text((60, 24), "gestorent.ch", font=f, fill=CHOCO); coller(im, p, W / 2, 1790, 1 + 0.3 * (1 - pop(tt / 0.25)) if tt < 0.25 else 1)
            coller(im, logo_pill(220), W / 2, 130, 1, 0.95)
            yield im
    return gen(), 9.0, "techno", [0, 4.3]

gen, total, musique, coupes = {"a": essai_a, "b": essai_b, "c": essai_c}[ESSAI]()
tmp = tempfile.mkdtemp(); muet = f"{tmp}/v.mp4"
ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", muet], stdin=subprocess.PIPE)
for im in gen: ff.stdin.write(im.convert("RGB").tobytes())
ff.stdin.close(); ff.wait()
# musique : on emprunte le synthétiseur de reels/reel.py (scènes factices de même découpage)
sc = [{"type": "choc", "d": b - a, "fond": "choco", "lignes": {"fr": ["."]}, "logo": False} for a, b in zip(coupes, coupes[1:] + [total])]
json.dump({"scenes": sc, "musique": musique}, open(f"{tmp}/m.json", "w"))
subprocess.run([sys.executable, os.path.join(ICI, "..", "reels", "reel.py"), f"{tmp}/m.json", "fr", CAP, f"{tmp}/m.mp4"], check=True, capture_output=True)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", muet, "-i", f"{tmp}/m.mp4", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
                "-b:a", "192k", "-af", "volume=0.8", "-shortest", "-movflags", "+faststart", OUT], check=True)
print(OUT, f"{total:.1f} s")
