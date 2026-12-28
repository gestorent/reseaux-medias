#!/usr/bin/env python3
"""Vidéos de production dans les styles D (avatar face caméra) et G (messagerie), en FR ou en DE.
Usage : formats.py <video.json> <fr|de> <sortie.mp4>
Le JSON décrit le style ("style": "d" ou "g") et tous les textes par langue ; voir 02-REGLES-MARQUE.md.
Chemins relatifs : par rapport au dossier du JSON ; captures : /mnt/project-files/reseaux/histoires/captures/."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import essais2 as E
from essais2 import W, H, FPS, CHOCO, CREME, TERRA, TERRA_C, inter, serif, ease, pop, coller, mixte, chip, cadre, badge_nom, fond_grille, capture, lecteur, parole, sous_titre, sans_point, arrondi, tl
from PIL import Image, ImageDraw, ImageFont

FJ, L, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
J = json.load(open(FJ)); ICI = os.path.dirname(os.path.abspath(FJ))
def tx(v): return v[L] if isinstance(v, dict) else v
def chemin(p): p = p.replace("{L}", L); return p if os.path.isabs(p) else os.path.join(ICI, p)

def fin_carte(t, offre, fond, lien):
    """Image de fin : logo, offre, pastille du lien."""
    im = Image.new("RGBA", (W, H), fond + (255,)); sombre = sum(fond) < 400
    lg = Image.open(os.path.join(E.ICI, "..", "reels", "logo-sombre.png" if sombre else "logo-clair.png")).convert("RGBA"); lg = lg.resize((720, int(720 * lg.size[1] / lg.size[0])))
    a = ease(t / 0.35); coller(im, lg, W / 2, 600, 0.9 + 0.1 * a, a); y = 780
    for i, (l, f, c) in enumerate(offre):
        ti = t - 0.2 - i * 0.15
        if ti > 0: li = mixte([(l, f, c)], c); coller(im, li, W / 2, y + li.size[1] / 2 + 30 * (1 - ease(ti / 0.3)), 1, ease(ti / 0.3))
        y += f.size * 1.15
    tp = t - 0.7
    if tp > 0:
        f = inter("InterDisplay-Black", 76 if len(lien) < 14 else 66); w = int(tl(lien, f)); p = Image.new("RGBA", (w + 130, 148)); d = ImageDraw.Draw(p)
        d.rounded_rectangle((0, 0, w + 129, 147), 74, fill=(168, 94, 55, 255)); d.text((65, 74), lien, font=f, fill=(255, 255, 255), anchor="lm")
        coller(im, p, W / 2, y + 150, (1 + 0.4 * (1 - pop(tp / 0.25)) if tp < 0.25 else 1) * (1 + 0.03 * math.sin(tp * 6)))
    return im

def offre_lignes(sombre):
    o = tx(J["offre"]); c1, c2 = (CREME, TERRA_C) if sombre else (CHOCO, TERRA)
    tailles = [("InterDisplay-Black", 82, c1), ("InterDisplay-Bold", 58, c2), ("InterDisplay-Medium", 40, c1)]
    return [(l, inter(n, s), c) for l, (n, s, c) in zip(o, tailles)]

def coche(h):
    im = Image.new("RGBA", (h * 4, h * 4)); e = h * 4
    ImageDraw.Draw(im).line([(e * .12, e * .55), (e * .40, e * .82), (e * .90, e * .22)], fill=TERRA + (255,), width=int(e * .15), joint="curve")
    return im.resize((h, h), Image.LANCZOS)

def style_d():
    src = chemin(J["avatar"]); deb, finp = parole(src); rd = lecteur(src); dv = J.get("duree_avatar", 8.0)
    crop = tuple(J.get("cadrage", [60, 330, 1020, 1330])); hv = int(900 * (crop[3] - crop[1]) / (crop[2] - crop[0]))
    C = J["capture"]; cap = capture(C["image"].replace("{L}", L), tuple(tx(C["zone"])), 940); sc = 940 / (tx(C["zone"])[2] - tx(C["zone"])[0])
    tag = badge_nom(J["nom"], tx(J["role"])); mots = tx(J["texte"]).split()
    dc, df = 3.2, J.get("duree_fin", 3.0); ch = J["chiffre"]; chl = tx(J["chiffre_lignes"]); chips = tx(J["pastilles"])
    def gen():
        for i in range(int(dv * FPS)):
            t = i / FPS; im = fond_grille(t); v = rd.suivante().crop(crop).resize((900, hv), Image.LANCZOS)
            a = ease(t / 0.4); cy = 160 + hv / 2; coller(im, cadre(v), W / 2, cy + 60 * (1 - a), 0.95 + 0.05 * a, a); im.alpha_composite(tag, (110, int(cy + hv / 2 - 140)))
            tc = t - (deb + (finp - deb) * J.get("chiffre_moment", 0.45)); yb = int(cy + hv / 2 + 70)
            if tc > 0:
                n = coche(300) if ch == "✓" else mixte([(ch, inter("InterDisplay-Black", 330), TERRA)], TERRA); coller(im, n, 70 + n.size[0] / 2, yb + 130, 0.4 + 0.6 * (pop(tc / 0.3) if tc < 0.3 else 1))
                xt = 70 + n.size[0] + 10
                for j, l in enumerate(chl):
                    tj = tc - 0.15 - j * 0.12
                    if tj > 0: im.alpha_composite(mixte([(l, serif(84, j == 1), None)], CREME), (int(xt), int(yb + j * 90 + 20 * (1 - ease(tj / 0.3)))))
                x, rg = xt + 10, 0
                if J.get("pastilles_colonne"):  # étapes numérotées, une par ligne
                    for j, c in enumerate(chips):
                        if tc - 0.6 - j * 0.45 > 0: im.alpha_composite(chip(c, taille=40), (int(x), yb + 240 + 84 * j))
                else:
                  for j, c in enumerate(chips):
                      cw = chip(c, taille=30).size[0]
                      if x + cw > W - 40 and x > xt + 10: x, rg = xt + 10, rg + 1  # pastille trop large : ligne suivante
                      if tc - 0.45 - j * 0.1 > 0: im.alpha_composite(chip(c, taille=30), (int(x), yb + 200 + 62 * rg))
                      x += cw + 12
            if deb <= t <= finp + 0.3:
                if J.get("sous_titres"):  # lignes choisies, début de chacune dans sous_titres_t (sinon au prorata des caractères)
                    sts = tx(J["sous_titres"]); n = [len(x) for x in sts]
                    ds = tx(J["sous_titres_t"]) if J.get("sous_titres_t") else [deb + (finp - deb) * sum(n[:j]) / sum(n) for j in range(len(n))]
                    sous_titre(im, sts[max(0, sum(t >= d for d in ds) - 1)])
                else:
                    k = min(len(mots) - 1, int((t - deb) / max(0.1, finp - deb) * len(mots))); g = k // 5
                    sous_titre(im, " ".join(mots[g * 5:g * 5 + 5]))
            yield im
        l1, l2 = tx(J["capture_texte"])
        for i in range(int(dc * FPS)):
            t = i / FPS; im = fond_grille(t + dv); coller(im, cadre(cap), W / 2, 680, 1 + 0.02 * t)
            if t > 0.4 and C.get("surligne"):
                s = C["surligne"]; p = 0.5 + 0.5 * math.sin((t - 0.4) * 8); x0 = W / 2 - 470 + (s[0] - tx(C["zone"])[0]) * sc; y0 = 680 - cap.size[1] / 2 + (s[1] - tx(C["zone"])[1]) * sc
                ImageDraw.Draw(im).rounded_rectangle((x0, y0, x0 + (s[2] - s[0]) * sc, y0 + (s[3] - s[1]) * sc), 18, outline=TERRA_C + (int(140 + 115 * p),), width=9)
            yt = 680 + cap.size[1] / 2 + 160
            li = mixte([(l1[0], inter("InterDisplay-Bold", 64), None), (l1[1], inter("InterDisplay-Bold", 64), TERRA_C)], CREME)
            coller(im, li, W / 2, yt + 30 * (1 - ease(t / 0.4)), min(1, 1000 / li.size[0]), ease(t / 0.4))
            li2 = mixte([(l2, serif(80, True), None)], CREME); coller(im, li2, W / 2, yt + 125, min(1, 1000 / li2.size[0]), ease((t - 0.4) / 0.4))
            yield im
        off = offre_lignes(True)
        for i in range(int(df * FPS)): yield fin_carte(i / FPS, off, E.FOND, tx(J["lien"]))
    return gen(), dv + dc + df, J["musique"], [0, dv, dv + dc], src

def style_g():
    BG = (248, 244, 238); GRIS = (234, 228, 220); C = J["capture"]
    cap = capture(C["image"].replace("{L}", L), tuple(tx(C["zone"])), C.get("largeur", 680)); fm = inter("Inter-Medium", 46)
    msgs = [(m["t"], m["cote"], sans_point(tx(m["texte"])) if "texte" in m else m["type"].upper()) for m in J["messages"]]
    def bulle(txt, cote):
        if txt == "CAPTURE": return arrondi(cap, 30)
        lignes, cur = [], ""
        for m in txt.split():
            if tl((cur + " " + m).strip(), fm) > 660: lignes.append(cur); cur = m
            else: cur = (cur + " " + m).strip()
        lignes.append(cur); w = int(max(tl(l, fm) for l in lignes)) + 64; h = 36 + 62 * len(lignes)
        im = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, w - 1, h - 1), 38, fill=(TERRA if cote == "d" else GRIS) + (255,))
        for j, l in enumerate(lignes): d.text((32, 18 + 62 * j), l, font=fm, fill="white" if cote == "d" else CHOCO, embedded_color=True)
        return im
    bulles = [(t0, c, bulle(x, c)) for t0, c, x in msgs]; total_c = J["duree_conversation"]; reac = J.get("reaction")
    nom = tx(J["contact"]); sous = tx(J["mention"]); df = J.get("duree_fin", 2.6); bas = J.get("bas_bulles", 1680)
    def gen():
        for i in range(int(total_c * FPS)):
            t = i / FPS; im = Image.new("RGBA", (W, H), BG + (255,)); d = ImageDraw.Draw(im)
            d.rectangle((0, 0, W, 230), fill=(255, 255, 255, 255)); d.line((0, 230, W, 230), fill=(225, 215, 205), width=2)
            d.ellipse((60, 90, 160, 190), fill=TERRA_C); d.text((110, 140), nom[0], font=inter("Inter-Bold", 48), fill="white", anchor="mm")
            d.text((190, 100), nom, font=inter("Inter-SemiBold", 42), fill=CHOCO); d.text((190, 152), sous, font=inter("Inter-Regular", 30), fill=(140, 125, 112))
            vis = [(k, t0, c, b) for k, (t0, c, b) in enumerate(bulles) if t >= t0]
            hs = sum(b.size[1] + 28 for *_, b in vis); y = max(290, bas - hs)
            for k, t0, c, b in vis:
                a = ease((t - t0) / 0.25); s = 0.85 + 0.15 * (pop((t - t0) / 0.3) if t - t0 < 0.3 else 1)
                x = 60 + b.size[0] / 2 if c == "g" else W - 60 - b.size[0] / 2
                coller(im, b, x, y + b.size[1] / 2 + 30 * (1 - a), s, a); y += b.size[1] + 28
                if reac and k == reac["message"] and t > reac["t"]:
                    hr = Image.new("RGBA", (70, 70)); hd = ImageDraw.Draw(hr); hd.ellipse((0, 0, 69, 69), fill="white", outline=(225, 215, 205), width=2)
                    hd.text((35, 37), "♥", font=ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "polices", "DejaVuSans.ttf"), 40), fill=(220, 60, 70), anchor="mm")
                    coller(im, hr, x + b.size[0] / 2 - 10, y - 30, pop((t - reac["t"]) / 0.3) if t < reac["t"] + 0.3 else 1)
            for t0, c, b in bulles:
                if c == "d" and t0 - J.get("frappe", 0.6) < t < t0:
                    yy = min(bas - 20, y) + 4; dd = ImageDraw.Draw(im); dd.rounded_rectangle((W - 220, yy, W - 60, yy + 80), 40, fill=GRIS + (255,))
                    for j in range(3): r = 9 + 3 * math.sin(t * 10 + j); dd.ellipse((W - 190 + j * 40 - r, yy + 40 - r, W - 190 + j * 40 + r, yy + 40 + r), fill=(150, 135, 122))
            d.rectangle((0, 1770, W, H), fill=(255, 255, 255, 255)); d.rounded_rectangle((50, 1795, W - 160, 1885), 45, outline=(220, 210, 200), width=2)
            d.text((90, 1820), "Message" if L == "fr" else "Nachricht", font=inter("Inter-Regular", 36), fill=(170, 160, 150)); d.ellipse((W - 135, 1795, W - 45, 1885), fill=TERRA)
            yield im
        off = offre_lignes(False)
        for i in range(int(df * FPS)): yield fin_carte(i / FPS, off, CREME, tx(J["lien"]))
    return gen(), total_c + df, J["musique"], [0, total_c], None

E.rendre(*{"d": style_d, "g": style_g}[J["style"]](), OUT)
