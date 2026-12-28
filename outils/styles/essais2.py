#!/usr/bin/env python3
"""Essais de style, série 2 (08.12.2026) : avatars réalistes et vrais écrans.
Usage : essais2.py <d|e|f|g> <sortie.mp4>
  d : avatar face caméra dans un cadre stylé, chiffre clé, bandeau nom
  e : film de lancement avec les vrais écrans de l'app (curseur, étapes numérotées)
  f : avatar et transcription surlignée
  g : conversation verticale style messagerie
Ressources : /mnt/project-files/reseaux/styles/avatars/ (plans parlants générés par omni.py) et captures du compte démo."""
import json, math, os, re, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ICI = os.path.dirname(os.path.abspath(__file__)); RES = os.environ.get("RESEAUX", os.path.abspath(os.path.join(ICI, "..", "..", "..")))
CAP = os.environ.get("CAPTURES", f"{RES}/captures"); AV = f"{RES}/styles/avatars/plans"; W, H, FPS = 1080, 1920, 30
CHOCO, CREME, TERRA, TERRA_C = (61, 36, 16), (241, 232, 219), (196, 106, 58), (224, 154, 110)
FOND, GR = (38, 24, 12), (56, 38, 22)
def inter(n, s): return ImageFont.truetype(os.path.join(ICI, "..", "polices", f"{n}.otf"), s)
def serif(s, it=False): return ImageFont.truetype(os.path.join(ICI, "..", "polices", f"InstrumentSerif-{'Italic' if it else 'Regular'}.woff"), s)
def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def pop(x):
    x = min(max(x, 0), 1); c = 1.70158; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def arrondi(im, r):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, *im.size), r, fill=255)
    o = Image.new("RGBA", im.size); o.paste(im, (0, 0), m); return o
def ombre(im, r, pad=40, a=130):
    o = Image.new("RGBA", (im.size[0] + 2 * pad, im.size[1] + 2 * pad))
    sh = arrondi(Image.new("RGBA", im.size, (0, 0, 0, a)), r); o.paste(sh, (pad, pad + 18), sh)
    o = o.filter(ImageFilter.GaussianBlur(20)); o.alpha_composite(im, (pad, pad)); return o
def coller(base, im, cx, cy, s=1.0, alpha=1.0):
    if s != 1.0: im = im.resize((max(1, int(im.size[0] * s)), max(1, int(im.size[1] * s))), Image.LANCZOS)
    if alpha < 1: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda p: int(p * alpha)))
    base.alpha_composite(im, (int(cx - im.size[0] / 2), int(cy - im.size[1] / 2)))
def tl(t, f):
    return ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(t, font=f)
def mixte(parts, c0):
    w = sum(tl(t, f) for t, f, _ in parts); asc = max(f.getmetrics()[0] for _, f, _ in parts); hh = asc + max(f.getmetrics()[1] for _, f, _ in parts)
    im = Image.new("RGBA", (int(w) + 20, hh + 20)); d = ImageDraw.Draw(im); x = 10
    for t, f, c in parts: d.text((x, 10 + asc - f.getmetrics()[0]), t, font=f, fill=c or c0); x += tl(t, f)
    return im
def chip(t, fg=(230, 220, 205), bord=(130, 98, 74), taille=34, fond=(255, 255, 255, 14)):
    f = inter("Inter-Medium", taille); w = int(tl(t, f)); im = Image.new("RGBA", (w + 48, taille + 30)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((1, 1, w + 46, taille + 28), (taille + 30) // 2, outline=bord, width=2, fill=fond); d.text((24, 12), t, font=f, fill=fg); return im
def logo_pill(w=240):
    lg = Image.open(os.path.join(ICI, "..", "reels", "logo-clair.png")).convert("RGBA"); lg = lg.resize((w, int(w * lg.size[1] / lg.size[0])), Image.LANCZOS)
    p = arrondi(Image.new("RGBA", (lg.size[0] + 56, lg.size[1] + 36), (255, 255, 255, 236)), (lg.size[1] + 36) // 2); p.alpha_composite(lg, (28, 18)); return p
class lecteur:
    def __init__(s, f):
        s.p = subprocess.Popen(["ffmpeg", "-v", "quiet", "-i", f, "-vf", f"scale={W}:{H},fps={FPS}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE); s.der = None
    def suivante(s):
        b = s.p.stdout.read(W * H * 3)
        if len(b) == W * H * 3: s.der = Image.frombytes("RGB", (W, H), b)
        return s.der
def fond_grille(t):
    im = Image.new("RGBA", (W, H), FOND + (255,)); d = ImageDraw.Draw(im)
    for x in range(0, W, 90): d.line((x, 0, x, H), fill=GR + (255,), width=1)
    for y in range(0, H, 90): d.line((0, y, W, y), fill=GR + (255,), width=1)
    for k in range(3):
        pts = [(x, 1560 + 50 * k + 45 * math.sin(x / 170 + t * 1.1 + k * 1.7)) for x in range(0, W + 20, 20)]
        d.line(pts, fill=(96, 62, 40, 255), width=2)
    return im
def capture(nom, zone, w):
    c = Image.open(f"{CAP}/{nom}").convert("RGBA").crop(zone); return c.resize((w, int(c.size[1] * w / c.size[0])), Image.LANCZOS)
def cadre(img, r=30, bord=TERRA_C):
    c = Image.new("RGBA", (img.size[0] + 12, img.size[1] + 12)); ImageDraw.Draw(c).rounded_rectangle((0, 0, c.size[0] - 1, c.size[1] - 1), r + 4, fill=bord + (255,))
    c.alpha_composite(arrondi(img.convert("RGBA"), r), (6, 6)); return ombre(c, r + 4, a=160)
def badge_nom(nom, role):
    f1, f2 = inter("Inter-Bold", 34), inter("Inter-Regular", 26); w = int(max(tl(nom, f1), tl(role, f2))) + 48
    im = Image.new("RGBA", (w, 100)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, w - 1, 99), 18, fill=(255, 250, 244, 242))
    d.text((24, 12), nom, font=f1, fill=CHOCO); d.text((24, 56), role, font=f2, fill=(110, 95, 85)); return im
def fin_carte(t, offre, fond=FOND):
    im = Image.new("RGBA", (W, H), fond + (255,))
    lg = Image.open(os.path.join(ICI, "..", "reels", "logo-sombre.png" if sum(fond) < 400 else "logo-clair.png")).convert("RGBA"); lg = lg.resize((720, int(720 * lg.size[1] / lg.size[0])))
    a = ease(t / 0.35); coller(im, lg, W / 2, 600, 0.9 + 0.1 * a, a); y = 780
    c0 = CREME if sum(fond) < 400 else CHOCO
    for i, (l, f, c) in enumerate(offre):
        ti = t - 0.2 - i * 0.15
        if ti > 0: li = mixte([(l, f, c)], c0); coller(im, li, W / 2, y + li.size[1] / 2 + 30 * (1 - ease(ti / 0.3)), 1, ease(ti / 0.3))
        y += f.size * 1.15
    tp = t - 0.7
    if tp > 0:
        f = inter("InterDisplay-Black", 76); w = int(tl("gestorent.ch", f)); p = Image.new("RGBA", (w + 130, 148)); d = ImageDraw.Draw(p)
        d.rounded_rectangle((0, 0, w + 129, 147), 74, fill=(TERRA_C if sum(fond) < 400 else TERRA) + (255,)); d.text((65, 26), "gestorent.ch", font=f, fill=CHOCO if sum(fond) < 400 else (255, 255, 255))
        coller(im, p, W / 2, y + 150, (1 + 0.4 * (1 - pop(tp / 0.25)) if tp < 0.25 else 1) * (1 + 0.03 * math.sin(tp * 6)))
    return im
def parole(f):
    """Début et fin de la parole dans un plan (silencedetect)."""
    out = subprocess.run(["ffmpeg", "-i", f, "-af", "silencedetect=n=-32dB:d=0.25", "-f", "null", "-"], capture_output=True, text=True).stderr
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", out)]; starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", out)]
    deb = ends[0] if ends and (not starts or starts[0] < 0.2) else 0.2
    fin = [s for s in starts if s > deb + 1]; return deb, (fin[-1] if fin else 7.6)
def sous_titre(im, txt, y=1800):
    f = inter("InterDisplay-Bold", 46); w = tl(txt, f); d = ImageDraw.Draw(im)
    d.rounded_rectangle((W / 2 - w / 2 - 26, y - 14, W / 2 + w / 2 + 26, y + 62), 20, fill=(0, 0, 0, 150)); d.text((W / 2 - w / 2, y), txt, font=f, fill="white")

# ---------- D : face caméra stylé ----------
def essai_d():
    src = f"{AV}/lea.mp4"; deb, finp = parole(src); fr = lecteur(src); dv = 8.0
    retard = capture("loyers-retard-fr.png", (1300, 170, 2390, 1260), 900)
    tag = badge_nom("Léa", "Présentatrice virtuelle · IA")
    mots = "Vous louez un appartement ? Alors il y a un chiffre à regarder en premier : vos loyers en retard.".split()
    def gen():
        for i in range(int(dv * FPS)):
            t = i / FPS; im = fond_grille(t); v = fr.suivante().crop((60, 330, 1020, 1330)).resize((900, 938), Image.LANCZOS)
            a = ease(t / 0.4); coller(im, cadre(v), W / 2, 640 + 60 * (1 - a), 0.95 + 0.05 * a, a); im.alpha_composite(tag, (110, 1000))
            tc = t - (deb + (finp - deb) * 0.45)
            if tc > 0:
                n = mixte([("1", inter("InterDisplay-Black", 330), TERRA)], TERRA); coller(im, n, 70 + n.size[0] / 2, 1340, 0.4 + 0.6 * (pop(tc / 0.3) if tc < 0.3 else 1))
                xt = 70 + n.size[0] + 10
                for j, (l, it) in enumerate([("chiffre à suivre", False), ("en premier.", True)]):
                    tj = tc - 0.15 - j * 0.12
                    if tj > 0: im.alpha_composite(mixte([(l, serif(92, it), None)], CREME), (int(xt), int(1215 + j * 96 + 20 * (1 - ease(tj / 0.3)))))
                x = xt + 10
                for j, c in enumerate(["Loyers", "Retards", "Rappels"]):
                    if tc - 0.45 - j * 0.1 > 0: ch = chip(c); im.alpha_composite(ch, (int(x), 1440))
                    x += chip(c).size[0] + 14
            # sous-titres par tranches de 4 mots
            if deb <= t <= finp + 0.3:
                k = min(len(mots) - 1, int((t - deb) / (finp - deb) * len(mots))); g = k // 5
                sous_titre(im, " ".join(mots[g * 5:g * 5 + 5]))
            yield im
        for i in range(int(3.0 * FPS)):
            t = i / FPS; im = fond_grille(t + dv); coller(im, cadre(retard), W / 2, 640, 1 + 0.02 * t)
            d = ImageDraw.Draw(im)
            if t > 0.4:
                p = 0.5 + 0.5 * math.sin((t - 0.4) * 8); x0 = 135 + int((1950 - 1300) * 900 / 1090); d.rounded_rectangle((x0, 360, x0 + 190, 1010), 22, outline=TERRA_C + (int(140 + 115 * p),), width=10)
            li = mixte([("Le rappel est ", inter("InterDisplay-Bold", 66), None), ("déjà prêt.", inter("InterDisplay-Bold", 66), TERRA_C)], CREME)
            coller(im, li, W / 2, 1350 + 30 * (1 - ease(t / 0.4)), 1, ease(t / 0.4))
            li2 = mixte([("Un clic, et il part.", serif(88, True), None)], CREME); coller(im, li2, W / 2, 1480, 1, ease((t - 0.4) / 0.4))
            yield im
        offre = [("Gratuit pour 1 location", inter("InterDisplay-Black", 82), CREME), ("sans limite de durée", inter("InterDisplay-Bold", 58), TERRA_C)]
        for i in range(int(2.6 * FPS)): yield fin_carte(i / FPS, offre)
    return gen(), dv + 3.0 + 2.6, "pianopop", [0, dv, dv + 3.0], src

# ---------- E : film de lancement, vrais écrans ----------
def essai_e():
    etapes = [("1", "Tout votre parc,", "sur un écran.", "dashboard-fr.png", (520, 180, 2400, 1260), (1980, 1140)),
              ("2", "Les QR-factures", "en un clic.", "loyers-fr.png", (900, 170, 2390, 1260), (2262, 232)),
              ("3", "Le relevé bancaire,", "rapproché seul.", "rapprochement-file-fr.png", (900, 170, 2390, 980), (2120, 232)),
              ("4", "Un loyer en retard ?", "Rappel prêt.", "loyers-retard-fr.png", (1300, 170, 2390, 1260), (2090, 870))]
    DE = 3.2
    caps = [(Image.open(f"{CAP}/{n}").convert("RGBA").crop(z), z, c) for *_, n, z, c in etapes]
    curs = Image.new("RGBA", (60, 80)); d = ImageDraw.Draw(curs); d.polygon([(4, 4), (4, 64), (20, 50), (32, 76), (42, 72), (30, 46), (52, 46)], fill="white", outline=CHOCO); d.line([(4, 4), (4, 64)], fill=CHOCO, width=3)
    def gen():
        for k, (num, l1, l2, *_r) in enumerate(etapes):
            src, z, (cxs, cys) = caps[k]
            for i in range(int(DE * FPS)):
                t = i / FPS; im = fond_grille(t + k * DE)
                # écran : zoom progressif vers le point d'action
                zoom = 1.0 + 0.55 * ease((t - 0.5) / 1.8); cw = 1000
                sc = cw / src.size[0]; px, py = (cxs - z[0]) * sc, (cys - z[1]) * sc
                fen = src.resize((int(src.size[0] * sc * zoom), int(src.size[1] * sc * zoom)), Image.LANCZOS)
                vw, vh = 1000, min(int(src.size[1] * sc), 760)
                ox = min(max(px * zoom - vw / 2, 0), fen.size[0] - vw) if zoom > 1.01 else 0; oy = min(max(py * zoom - vh / 2, 0), max(0, fen.size[1] - vh)) if zoom > 1.01 else 0
                vue = fen.crop((int(ox), int(oy), int(ox) + vw, int(oy) + vh))
                a = ease(t / 0.35); xoff = 700 * (1 - a)
                c = cadre(vue, 26, (90, 62, 42)); coller(im, c, W / 2 + xoff, 1050, 1)
                # curseur et clic
                cx = W / 2 - vw / 2 + (px * zoom - ox); cy = 1050 - vh / 2 + (py * zoom - oy)
                tc = (t - 0.6) / 1.4; sx, sy = W / 2 + 300, 1500
                xcur = sx + (cx - sx) * ease(tc); ycur = sy + (cy - sy) * ease(tc)
                if t > 2.05:
                    r = (t - 2.05) * 220; dd = ImageDraw.Draw(im); al = max(0, int(200 * (1 - (t - 2.05) / 0.6)))
                    dd.ellipse((cx - r, cy - r, cx + r, cy + r), outline=TERRA_C + (al,), width=6)
                if t > 0.5: im.alpha_composite(curs, (int(xcur), int(ycur)))
                # étape numérotée
                b = Image.new("RGBA", (84, 84)); ImageDraw.Draw(b).ellipse((0, 0, 83, 83), fill=TERRA + (255,)); ImageDraw.Draw(b).text((42, 40), num, font=inter("InterDisplay-Black", 52), fill="white", anchor="mm")
                coller(im, b, 120, 380, pop(t / 0.3) if t < 0.3 else 1)
                im.alpha_composite(mixte([(l1, serif(100), None)], CREME), (180, int(318 + 20 * (1 - ease(t / 0.4)))))
                im.alpha_composite(mixte([(l2, serif(100, True), TERRA_C)], CREME), (180, int(420 + 20 * (1 - ease((t - 0.15) / 0.4)))))
                # barre de progression des étapes
                dd = ImageDraw.Draw(im)
                for j in range(4):
                    x0 = 120 + j * 220; dd.rounded_rectangle((x0, 1720, x0 + 200, 1730), 5, fill=(90, 62, 42, 255))
                    pr = 1 if j < k else (t / DE if j == k else 0)
                    if pr > 0: dd.rounded_rectangle((x0, 1720, x0 + int(200 * pr), 1730), 5, fill=TERRA_C + (255,))
                coller(im, logo_pill(220), W / 2, 130, 1, 0.95)
                yield im
        offre = [("Gratuit pour 1 location", inter("InterDisplay-Black", 82), CREME), ("sans limite de durée", inter("InterDisplay-Bold", 58), TERRA_C)]
        for i in range(int(2.6 * FPS)): yield fin_carte(i / FPS, offre)
    return gen(), 4 * DE + 2.6, "funk", [0, DE, 2 * DE, 3 * DE, 4 * DE], None

# ---------- F : avatar et transcription surlignée ----------
def essai_f():
    src = f"{AV}/marc.mp4"; deb, finp = parole(src); fr = lecteur(src); dv = 8.0
    texte = "Chaque mois, une QR-facture par loyer. L'application les prépare toutes d'un coup. Vous vérifiez, et c'est prêt."
    mots = texte.split(); fl = inter("Inter-Regular", 44); fb = inter("Inter-SemiBold", 44)
    lignes, cur = [], []
    for m in mots:
        if tl(" ".join(cur + [m]), fl) > 880: lignes.append(cur); cur = []
        cur.append(m)
    lignes.append(cur)
    tag = badge_nom("Marc", "Présentateur virtuel · IA")
    def gen():
        for i in range(int(dv * FPS)):
            t = i / FPS; im = Image.new("RGBA", (W, H), CREME + (255,))
            v = fr.suivante().crop((0, 260, 1080, 1160)); im.paste(v, (0, 0)); im.alpha_composite(tag, (40, 760))
            d = ImageDraw.Draw(im); d.rounded_rectangle((40, 940, W - 40, H - 150), 30, fill=(255, 253, 249, 255), outline=(225, 210, 192, 255), width=2)
            d.text((90, 985), "TRANSCRIPTION", font=inter("Inter-SemiBold", 26), fill=(150, 120, 95))
            d.text((90, 1030), "Une QR-facture, un clic", font=serif(70), fill=CHOCO)
            d.text((90, 1140), "Marc", font=inter("Inter-SemiBold", 30), fill=TERRA)
            k = int((t - deb) / max(0.1, finp - deb) * len(mots)) if t >= deb else -1; idx = 0; y = 1190
            for li in lignes:
                x = 90
                for m in li:
                    f = fb if idx == k else fl; w = tl(m, f)
                    if idx == k: d.rounded_rectangle((x - 8, y - 4, x + w + 8, y + 56), 10, fill=(246, 214, 190, 255))
                    d.text((x, y), m, font=f, fill=CHOCO if idx <= k else (150, 135, 122)); x += w + tl(" ", fl); idx += 1
                y += 68
            if t > finp:
                tt = t - finp; d.text((90, y + 30), "Gestorent", font=inter("Inter-SemiBold", 30), fill=TERRA)
                if tt > 0.2: d.text((90, y + 75), "Gratuit pour 1 location, sans limite de durée.", font=fl, fill=CHOCO)
            yield im
        offre = [("Gratuit pour 1 location", inter("InterDisplay-Black", 82), CHOCO), ("sans limite de durée", inter("InterDisplay-Bold", 58), TERRA)]
        for i in range(int(2.6 * FPS)): yield fin_carte(i / FPS, offre, CREME)
    return gen(), dv + 2.6, "house", [0, dv], src

# ---------- G : messagerie ----------
def essai_g():
    BG = (248, 244, 238); GRIS = (234, 228, 220)
    msgs = [(0.6, "g", "Le loyer de décembre est arrivé ?"), (2.0, "d", "Je regarde…"), (3.2, "d", "CAPTURE"),
            (4.6, "d", "Payé ✓ Rapproché tout seul depuis la banque."), (6.2, "g", "Parfait, merci !"), (7.4, "g", "VOCAL")]
    cap = capture("loyers-fr.png", (1300, 600, 2390, 1100), 640)
    fm = inter("Inter-Medium", 44)
    def bulle(txt, cote):
        if txt == "CAPTURE":
            return arrondi(cap, 30)
        if txt == "VOCAL":
            im = Image.new("RGBA", (600, 120)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, 599, 119), 40, fill=GRIS + (255,))
            d.ellipse((24, 26, 92, 94), fill=CHOCO); d.rectangle((48, 44, 54, 76), fill="white"); d.rectangle((62, 44, 68, 76), fill="white")
            for j in range(26):
                hgt = 10 + 34 * abs(math.sin(j * 1.3)) ; x = 120 + j * 17; d.rounded_rectangle((x, 60 - hgt / 2, x + 8, 60 + hgt / 2), 4, fill=(120, 100, 85))
            return im
        lignes, cur = [], ""
        for m in txt.split():
            if tl((cur + " " + m).strip(), fm) > 640: lignes.append(cur); cur = m
            else: cur = (cur + " " + m).strip()
        lignes.append(cur); w = int(max(tl(l, fm) for l in lignes)) + 64; h = 36 + 60 * len(lignes)
        im = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, w - 1, h - 1), 38, fill=(TERRA if cote == "d" else GRIS) + (255,))
        for j, l in enumerate(lignes): d.text((32, 18 + 60 * j), l, font=fm, fill="white" if cote == "d" else CHOCO)
        return im
    bulles = [(t0, c, bulle(x, c)) for t0, c, x in msgs]; total_c = 9.6
    def gen():
        for i in range(int(total_c * FPS)):
            t = i / FPS; im = Image.new("RGBA", (W, H), BG + (255,)); d = ImageDraw.Draw(im)
            d.rectangle((0, 0, W, 230), fill=(255, 255, 255, 255)); d.line((0, 230, W, 230), fill=(225, 215, 205), width=2)
            d.ellipse((60, 90, 160, 190), fill=TERRA_C); d.text((110, 140), "C", font=inter("Inter-Bold", 48), fill="white", anchor="mm")
            d.text((190, 100), "Claire (copropriétaire)", font=inter("Inter-SemiBold", 42), fill=CHOCO); d.text((190, 152), "Conversation fictive", font=inter("Inter-Regular", 30), fill=(140, 125, 112))
            visibles = [(t0, c, b) for t0, c, b in bulles if t >= t0]
            hs = sum(b.size[1] + 28 for _, _, b in visibles); y = max(300, 1650 - hs)
            for t0, c, b in visibles:
                a = ease((t - t0) / 0.25); s = 0.85 + 0.15 * (pop((t - t0) / 0.3) if t - t0 < 0.3 else 1)
                x = 60 + b.size[0] / 2 if c == "g" else W - 60 - b.size[0] / 2
                coller(im, b, x, y + b.size[1] / 2 + 30 * (1 - a), s, a); y += b.size[1] + 28
                if b is bulles[4][2] and t > 6.8:  # réaction
                    hr = Image.new("RGBA", (70, 70)); hd = ImageDraw.Draw(hr); hd.ellipse((0, 0, 69, 69), fill="white", outline=(225, 215, 205), width=2)
                    hd.text((35, 37), "♥", font=ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "polices", "DejaVuSans.ttf"), 40), fill=(220, 60, 70), anchor="mm")
                    coller(im, hr, x + b.size[0] / 2 - 10, y - 30, pop((t - 6.8) / 0.3) if t < 7.1 else 1)
            # indicateur de saisie avant les messages de droite
            for t0, c, b in bulles:
                if c == "d" and t0 - 0.7 < t < t0:
                    yy = min(1650, y) + 10; dd = ImageDraw.Draw(im); dd.rounded_rectangle((W - 220, yy, W - 60, yy + 80), 40, fill=GRIS + (255,))
                    for j in range(3): r = 9 + 3 * math.sin(t * 10 + j); dd.ellipse((W - 190 + j * 40 - r, yy + 40 - r, W - 190 + j * 40 + r, yy + 40 + r), fill=(150, 135, 122))
            d.rectangle((0, 1760, W, H), fill=(255, 255, 255, 255)); d.rounded_rectangle((50, 1790, W - 160, 1880), 45, outline=(220, 210, 200), width=2)
            d.text((90, 1815), "Message", font=inter("Inter-Regular", 36), fill=(170, 160, 150)); d.ellipse((W - 135, 1790, W - 45, 1880), fill=TERRA)
            yield im
        offre = [("Vos loyers rapprochés", inter("InterDisplay-Black", 82), CHOCO), ("depuis votre relevé bancaire", inter("InterDisplay-Bold", 56), TERRA), ("Gratuit pour 1 location, sans limite de durée", inter("InterDisplay-Medium", 40), CHOCO)]
        for i in range(int(2.8 * FPS)): yield fin_carte(i / FPS, offre, CREME)
    return gen(), total_c + 2.8, "pianopop", [0, total_c], None

def rendre(gen, total, musique, coupes, voix, OUT, langue="fr"):
    tmp = tempfile.mkdtemp(); muet = f"{tmp}/v.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", muet], stdin=subprocess.PIPE)
    for im in gen: ff.stdin.write(im.convert("RGB").tobytes())
    ff.stdin.close(); ff.wait()
    if musique in ("flash", "serenite", "confiance"):  # ambiances A, B, C : baisse automatique sous la voix
        sys.path.insert(0, os.path.join(ICI, "..", "musique")); import ambiances as AMB
        va = AMB.variante_de([musique, coupes, total])
        AMB.poser(muet, AMB.mixer(musique, voix, total, coupes, va, max_voix=8) if voix else AMB.creer(musique, total, coupes, va), OUT)
        print(OUT, f"{total:.1f} s"); return
    sc = [{"type": "choc", "d": b - a, "fond": "choco", "lignes": {"fr": ["."], "de": ["."]}, "logo": False} for a, b in zip(coupes, coupes[1:] + [total])]
    json.dump({"scenes": sc, "musique": musique}, open(f"{tmp}/m.json", "w"))
    subprocess.run([sys.executable, os.path.join(ICI, "..", "reels", "reel.py"), f"{tmp}/m.json", "fr", CAP, f"{tmp}/m.mp4"], check=True, capture_output=True)
    if voix:  # voix de l'avatar devant, musique basse dessous pendant qu'il parle
        flt = f"[1:a]volume=0.22,atrim=0:{total}[m];[2:a]atrim=0:8,apad,atrim=0:{total},volume=1.6[v];[m][v]amix=inputs=2:duration=first:normalize=0[a]"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", muet, "-i", f"{tmp}/m.mp4", "-i", voix, "-filter_complex", flt, "-map", "0:v", "-map", "[a]",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT], check=True)
    else:
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", muet, "-i", f"{tmp}/m.mp4", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
                        "-b:a", "192k", "-af", "volume=0.8", "-shortest", "-movflags", "+faststart", OUT], check=True)
    print(OUT, f"{total:.1f} s")

if __name__ == "__main__":
    ESSAI, OUT = sys.argv[1], sys.argv[2]
    rendre(*{"d": essai_d, "e": essai_e, "f": essai_f, "g": essai_g}[ESSAI](), OUT)
