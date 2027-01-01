#!/usr/bin/env python3
"""Style H : présentation de l'app, fond chaud dégradé, cartes centrées, sous-titre en pastille,
voix off (Gemini TTS, voix d'homme ou autre que Vivienne) et petite musique douce dessous.
Usage : presentation.py <dossier> <sortie.mp4> [programme] [fr|de]
Le dossier contient v1.wav … vN.wav (une phrase par plan, voir PROGRAMMES)."""
import os, subprocess, sys, math, tempfile, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import essais2 as E
from essais2 import W, H, FPS, CHOCO, CREME, TERRA, TERRA_C, inter, serif, ease, pop, coller, mixte, arrondi, ombre, tl
from PIL import Image, ImageDraw, ImageFilter

DOS, OUT = sys.argv[1], sys.argv[2]
CAP = E.CAP
PROGRAMMES = {
 "general": [("titre", "Vous êtes propriétaire. Pas secrétaire."),
             ("papiers", "Pourtant, chaque loyer se suit encore à la main."),
             ("logo", "Voici l'application suisse de gestion locative."),
             ("ia", "Déposez un document : l'IA suisse le lit et remplit les champs. Vous validez."),
             ("suite", "QR-factures, rappels, décompte de charges : le reste se fait presque sans vous."),
             ("offre", "Une location gratuite, sans limite de durée."),
             ("fin", "Essayez gratuitement.")],
 "baux": [("titre", "Vous êtes propriétaire. Pas juriste."),
          ("papiers", "Pourtant, baux, avis officiels et hausses de loyer se préparent encore à la main."),
          ("logo", "Voici l'application suisse de gestion locative."),
          ("baux", "Vos baux à loyer, tous au même endroit, avec leurs avis officiels."),
          ("fixation", "L'avis de fixation du loyer initial se prépare en trois étapes."),
          ("hausse", "Une hausse de loyer ? Taux de référence, renchérissement, coûts : le calcul se fait en direct."),
          ("formules", "La formule officielle est remplie. Vous vérifiez, puis vous l'envoyez."),
          ("offre", "Une location gratuite, sans limite de durée."),
          ("fin", "Essayez gratuitement.")]}
PROGRAMMES["baux-de"] = [("titre", "Sie sind Vermieter. Kein Jurist."),
          ("papiers", "Trotzdem werden Mietverträge, amtliche Formulare und Mietzinserhöhungen noch von Hand vorbereitet."),
          ("logo", "Das ist die Schweizer App für Vermieter."),
          ("baux", "Ihre Mietverträge an einem Ort, mit den amtlichen Formularen."),
          ("fixation", "Die Mitteilung des Anfangsmietzinses ist in drei Schritten vorbereitet."),
          ("hausse", "Eine Mietzinserhöhung? Referenzzinssatz, Teuerung, Kosten: Die Berechnung erfolgt direkt."),
          ("formules", "Das amtliche Formular wird ausgefüllt. Sie prüfen und versenden es."),
          ("offre", "Eine Vermietung gratis, ohne zeitliche Begrenzung."),
          ("fin", "Jetzt kostenlos testen.")]
# Programme conforme (REGLES v2) : contrat de bail en PDF, angle avant/après, fin = bloc écran du CTA + bouton terracotta
PROGRAMMES["bailpdf"] = [("titre", "Vous êtes propriétaire. Pas rédacteur de contrats."),
          ("papiers", "Avant, un vieux modèle de bail, recopié et corrigé à la main."),
          ("logo", "Maintenant, une application de gestion locative s'en charge."),
          ("baux", "Vos baux sont listés, chacun avec sa fiche."),
          ("pdf", "Habitation ou locaux commerciaux, le contrat sort en PDF avec ses conditions générales."),
          ("relis", "Vous le relisez, le signez et l'envoyez vous-même."),
          ("fin", "Gratuit pour une location, sans limite de durée.")]
PROGRAMMES["bailpdf-de"] = [("titre", "Sie sind Vermieter. Kein Vertragsjurist."),
          ("papiers", "Früher: eine alte Vorlage, von Hand korrigiert."),
          ("logo", "Heute übernimmt das eine App für Vermieter."),
          ("baux", "Ihre Mietverträge sind aufgelistet, jeder mit seiner Übersicht."),
          ("pdf", "Wohnung oder Geschäftsraum: Vertrag als PDF, mit allgemeinen Bedingungen."),
          ("relis", "Sie lesen ihn durch, unterschreiben und versenden ihn selbst."),
          ("fin", "Gratis für eine Vermietung, ohne zeitliche Begrenzung.")]
# Programme conforme : décompte de charges (Pro), angle erreur, même fin que « bailpdf » avec le CTA Pro
PROGRAMMES["decomptes"] = [("titre", "Vous êtes propriétaire. Pas comptable."),
          ("papiers", "Une erreur dans la répartition, et tout le décompte est à refaire."),
          ("logo", "Maintenant, une application de gestion locative vous aide."),
          ("decompte", "Vos décomptes de charges sont listés, avec leur état."),
          ("repartition", "La répartition s'affiche avant l'enregistrement, aux millièmes ou au compteur."),
          ("verifie", "Vous vérifiez, puis vous enregistrez."),
          ("fin", "Essai gratuit de trente jours, sans carte bancaire. Ensuite, Pro à vingt-cinq francs par mois.")]
PROGRAMMES["decomptes-de"] = [("titre", "Sie sind Vermieter. Kein Rechenkünstler."),
          ("papiers", "Ein Fehler in der Verteilung, und die ganze Abrechnung ist neu zu machen."),
          ("logo", "Heute hilft Ihnen eine App für Vermieter."),
          ("decompte", "Ihre Nebenkostenabrechnungen sind aufgelistet, mit ihrem Status."),
          ("repartition", "Die Verteilung sehen Sie vor dem Speichern, nach Tausendsteln oder nach Zähler."),
          ("verifie", "Sie prüfen und speichern dann."),
          ("fin", "Dreissig Tage gratis testen, ohne Kreditkarte. Danach Pro für fünfundzwanzig Franken pro Monat.")]
# Programme conforme : rapprochement camt (Découverte), angle erreur, fin = bloc écran CTA_GRATUIT
PROGRAMMES["rapprochement"] = [("titre", "Vous êtes propriétaire. Pas détective."),
          ("papiers", "Un versement rattaché au mauvais bail, et vos comptes ne collent plus."),
          ("logo", "Maintenant, une application de gestion locative vous aide."),
          ("depot", "Vous déposez le relevé de votre e-banking, un fichier camt."),
          ("rattache", "Chaque versement est rattaché à son bail."),
          ("controle", "Ce qui reste à classer, vous le contrôlez vous-même."),
          ("fin", "Gratuit pour une location, sans limite de durée.")]
PROGRAMMES["rapprochement-de"] = [("titre", "Sie sind Vermieter. Kein Detektiv."),
          ("papiers", "Eine Zahlung beim falschen Mietvertrag, und die Zahlen stimmen nicht mehr."),
          ("logo", "Heute hilft Ihnen eine App für Vermieter."),
          ("depot", "Sie laden den Kontoauszug aus dem E-Banking hoch, eine camt-Datei."),
          ("rattache", "Jede Zahlung wird ihrem Mietvertrag zugeordnet."),
          ("controle", "Was offen bleibt, prüfen Sie selbst."),
          ("fin", "Gratis für eine Vermietung, ohne zeitliche Begrenzung.")]
PROG = sys.argv[3] if len(sys.argv) > 3 else "general"
L = sys.argv[4] if len(sys.argv) > 4 else "fr"  # le DE n'existe que pour « baux » (programme baux-de)
if L == "de": PROG = PROG + "-de"
SEQ = [k for k, _ in PROGRAMMES[PROG]]; PHRASES = [p for _, p in PROGRAMMES[PROG]]; NP = len(SEQ)
TX = {"fr": {"vous": "Vous êtes", "proprio": "propriétaire", "main": "à la main", "slogan": "La gestion locative en Suisse",
             "ia": "IA suisse · lu et rempli", "valide": "✓ Vous validez", "suite": ["QR-factures", "Rappels", "Décompte de charges"],
             "loc": "Une location", "gratuit": "gratuite", "duree": "sans limite de durée", "etape": "Étape 1 sur 3",
             "justifie": "Hausse calculée", "formules": ["Avis de fixation", "Avis de hausse", "Résiliation"],
             "envoyez": "✓ Vous vérifiez et envoyez", "essai": "Essayez gratuitement", "mention": "Voix off générée par IA"},
      "de": {"vous": "Sie sind", "proprio": "Vermieter", "main": "von Hand", "slogan": "Die Schweizer App für Vermieter",
             "ia": "Schweizer KI · gelesen und ausgefüllt", "valide": "✓ Sie bestätigen", "suite": ["QR-Rechnungen", "Mahnungen", "Nebenkostenabrechnung"],
             "loc": "Eine Vermietung", "gratuit": "gratis", "duree": "ohne zeitliche Begrenzung", "etape": "Schritt 1 von 3",
             "justifie": "Erhöhung berechnet", "formules": ["Anfangsmietzins", "Mietzinserhöhung", "Kündigung"],
             "envoyez": "✓ Sie prüfen und versenden", "essai": "Kostenlos testen", "mention": "Sprecherstimme mit KI erzeugt"}}[L]
if PROG.startswith("bailpdf"):
    TX.update({"fr": {"pdf": ["Habitation", "Locaux commerciaux", "Conditions générales"], "relis": "✓ Vous relisez, signez et envoyez",
                      "cta": ["Gratuit pour 1 location", "Sans limite de durée"], "lien": "gestorent.ch", "mention": "Voix off générée par IA"},
               "de": {"pdf": ["Wohnung", "Geschäftsraum", "Allgemeine Bedingungen"], "relis": "✓ Sie lesen, unterschreiben, versenden",
                      "cta": ["Gratis für 1 Vermietung", "Ohne zeitliche Begrenzung"], "lien": "gestorent.ch/de", "mention": "KI-generierte Stimme"}}[L])
if PROG.startswith("decomptes"):
    TX.update({"fr": {"proprio": "propriétaire", "rep": ["Millièmes", "Compteur", "Avant l'enregistrement"], "verifie": "✓ Vous vérifiez, puis enregistrez",
                      "cta": ["Essai gratuit de 30 jours", "Ensuite Pro : CHF 25.– / mois"], "lien": "gestorent.ch", "mention": "Voix off générée par IA"},
               "de": {"proprio": "Vermieter", "rep": ["Tausendstel", "Zähler", "Vor dem Speichern"], "verifie": "✓ Sie prüfen, dann speichern",
                      "cta": ["30 Tage gratis testen", "Danach Pro: CHF 25.– pro Monat"], "lien": "gestorent.ch/de", "mention": "KI-generierte Stimme"}}[L])
if PROG.startswith("rapprochement"):
    TX.update({"fr": {"proprio": "propriétaire", "depot": ["Relevé e-banking", "camt.053", "camt.054"], "rattache": "✓ Rattaché à son bail",
                      "controle": "✓ Vous contrôlez le reste", "cta": ["Gratuit pour 1 location", "Sans limite de durée"], "lien": "gestorent.ch", "mention": "Voix off générée par IA"},
               "de": {"proprio": "Vermieter", "depot": ["E-Banking-Auszug", "camt.053", "camt.054"], "rattache": "✓ Dem Mietvertrag zugeordnet",
                      "controle": "✓ Den Rest prüfen Sie", "cta": ["Gratis für 1 Vermietung", "Ohne zeitliche Begrenzung"], "lien": "gestorent.ch/de", "mention": "KI-generierte Stimme"}}[L])
CONFORME = PROG.startswith(("bailpdf", "decomptes", "rapprochement"))
def duree(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
D = [duree(f"{DOS}/v{i + 1}.wav") + 0.45 for i in range(NP)]; D[-1] += 1.6

# fond : dégradé pêche qui respire doucement
yy, xx = [a.astype("float32") for a in __import__("numpy").mgrid[0:H, 0:W]]
np = __import__("numpy")
def fond(t):
    cx, cy = W * (0.35 + 0.1 * math.sin(t * 0.4)), H * (0.3 + 0.05 * math.cos(t * 0.3))
    r = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / 1500; r = np.clip(r, 0, 1)[..., None]
    a, b = np.array([252, 240, 228], "float32"), np.array([236, 196, 168], "float32")
    return Image.fromarray((a * (1 - r) + b * r).astype("uint8")).convert("RGBA")
FONDS = [fond(k * 0.5) for k in range(0, 40)]  # précalcul, interpolation au plus proche
def fd(t): return FONDS[int(t * 2) % len(FONDS)].copy()

def carte(img, r=34): return ombre(arrondi(img.convert("RGBA"), r), r, pad=50, a=70)
def legende(im, txt, t):
    f = inter("Inter-SemiBold", 42); mots = txt.split(); lignes, cur = [], ""
    for m in mots:
        if tl((cur + " " + m).strip(), f) > 880: lignes.append(cur); cur = m
        else: cur = (cur + " " + m).strip()
    lignes.append(cur); a = ease(t / 0.25); d = ImageDraw.Draw(im); y0 = 1640 - 30 * len(lignes)
    w = max(tl(l, f) for l in lignes); d.rounded_rectangle((W / 2 - w / 2 - 30, y0 - 18, W / 2 + w / 2 + 30, y0 + 58 * len(lignes) + 8), 22, fill=(40, 28, 20, int(200 * a)))
    for j, l in enumerate(lignes): d.text((W / 2, y0 + 58 * j + 26), l, font=f, fill=(255, 255, 255, int(255 * a)), anchor="mm")
def cap(nom, zone=None, w=940):
    c = Image.open(f"{CAP}/{nom}").convert("RGBA")
    if zone: c = c.crop(zone)
    return c.resize((w, int(c.size[1] * w / c.size[0])), Image.LANCZOS)
def logo(w=560):
    lg = Image.open(os.path.join(E.ICI, "..", "reels", "logo-clair.png")).convert("RGBA"); return lg.resize((w, int(w * lg.size[1] / lg.size[0])), Image.LANCZOS)
def papier(k):
    p = Image.new("RGBA", (420, 560), (255, 253, 249, 255)); d = ImageDraw.Draw(p)
    for j in range(14): d.rounded_rectangle((40, 60 + j * 34, 380 - (j * 37 % 120), 72 + j * 34), 5, fill=(222, 210, 196, 255))
    return ombre(p.rotate(0, expand=True), 8, pad=30, a=60)

DOCS = cap(f"documents-carte-{L}.png", None, 940); DEC = cap(f"decompte-carte-{L}.png", None, 900); LOY = cap(f"loyers-{L}.png", (1300, 170, 2390, 1260), 760)
DASH = cap(f"dashboard-{L}.png", None, 1500).filter(ImageFilter.GaussianBlur(6))
def pastille(im, s, fondc, cx, cy, tt):
    f = inter("Inter-Bold", 40); w = tl(s, f); c = Image.new("RGBA", (int(w) + 70, 84)); dd = ImageDraw.Draw(c)
    dd.rounded_rectangle((0, 0, w + 69, 83), 42, fill=fondc + (255,)); dd.text((35, 42), s, font=f, fill="white", anchor="lm")
    coller(im, c, cx, cy, pop(tt / 0.3) if tt < 0.3 else 1)
BAUXL = cap(f"bail-liste-{L}.png", (520, 180, 1900, 1150), 960); BAUXF = cap(f"bail-fiche-{L}.png", (520, 180, 2370, 720), 960)
FIX = cap(f"avis-fixation-{L}.png", (330, 160, 1550, 1080), 980); HAU1 = cap(f"hausse-calcul-{L}.png", (330, 100, 2080, 1160), 1000)
HAU2 = cap(f"hausse-calcul-detail-{L}.png", (370, 470, 1500, 840), 1000); FICHE = cap(f"bail-fiche-{L}.png", (520, 180, 2370, 720), 960)
BOUTONS = cap(f"bail-fiche-{L}.png", (1200, 330, 2370, 430), 1000)
if PROG.startswith("decomptes"):
    _t, _r = Image.open(f"{CAP}/decompte-{L}.png").convert("RGBA").crop((520, 370, 2370, 590)), Image.open(f"{CAP}/decompte-{L}.png").convert("RGBA").crop((520, 806, 2370, 1005))
    DLIST = Image.new("RGBA", (1850, 220 + 199), (250, 248, 244, 255)); DLIST.alpha_composite(_t, (0, 0)); DLIST.alpha_composite(_r, (0, 220))
    DLIST = DLIST.resize((1010, int(DLIST.size[1] * 1010 / 1850)), Image.LANCZOS)  # titre + onglets + ligne, sans l'en-tête du tableau
    DTIT = cap(f"decompte-detail-{L}.png", (520, 360, 2370, 680), 980)
    DMONT = cap(f"decompte-detail-{L}.png", (1460, 720, 2370, 1150), 820)
if PROG.startswith("rapprochement"):
    RTIT = cap(f"rapprochement-{L}.png", (490, 170, 1460, 500), 980)      # titre Banque + onglets, sans la barre latérale
    RLIST = cap(f"rapprochement-{L}.png", (528, 690, 2352, 1170), 1000)   # 3 versements rattachés
    RVIDE = cap(f"rapprochement-file-{L}.png", (960, 600, 1920, 900), 900) # « Rien à rapprocher »
GEN = cap(f"bail-fiche-{L}.png", {"fr": (2030, 235, 2370, 340), "de": (2050, 330, 2370, 435)}[L], 520)
def plan(k, t, T):
    im = fd(T); K = SEQ[k]
    if K == "titre":
        l1 = mixte([(TX["vous"], inter("InterDisplay-Medium", 74), CHOCO)], CHOCO); coller(im, l1, W / 2, 780 + 30 * (1 - ease(t / 0.4)), 1, ease(t / 0.4))
        l2 = mixte([(TX["proprio"], inter("InterDisplay-Black", 150), TERRA)], TERRA); coller(im, l2, W / 2, 910, 0.8 + 0.2 * (pop((t - 0.2) / 0.35) if t < 0.55 else 1), ease((t - 0.2) / 0.3))
    elif K == "papiers":
        for j, (dx, rot) in enumerate([(-170, -9), (0, 3), (170, 11)]):
            tj = t - j * 0.25
            if tj > 0: p = papier(j).rotate(rot, expand=True, resample=Image.BICUBIC); coller(im, p, W / 2 + dx, 860 + 80 * (1 - ease(tj / 0.4)), 1, ease(tj / 0.3))
        if t > 1.2:
            d = ImageDraw.Draw(im); f = inter("InterDisplay-Black", 64); d.text((W / 2, 1300), TX["main"], font=f, fill=CHOCO + (int(255 * ease((t - 1.2) / 0.3)),), anchor="mm")
    elif K == "logo":
        bg = DASH.copy(); bg.putalpha(150); coller(im, arrondi(bg, 40), W / 2, 860, 1.0 + 0.03 * t)
        ov = Image.new("RGBA", (W, H), (60, 36, 18, 90)); im.alpha_composite(ov)
        lg = logo(560); pl = arrondi(Image.new("RGBA", (lg.size[0] + 120, lg.size[1] + 90), (255, 255, 255, 250)), 40); pl.alpha_composite(lg, (60, 45))
        coller(im, ombre(pl, 40, a=90), W / 2, 820, 0.85 + 0.15 * (pop(t / 0.4) if t < 0.4 else 1), ease(t / 0.3))
        if t > 0.6:
            f = inter("Inter-SemiBold", 44); s = TX["slogan"]; w = tl(s, f); c = Image.new("RGBA", (int(w) + 70, 90)); dd = ImageDraw.Draw(c)
            dd.rounded_rectangle((0, 0, w + 69, 89), 45, fill=(255, 250, 244, 245)); dd.text((35, 45), s, font=f, fill=CHOCO, anchor="lm"); coller(im, c, W / 2, 1010, 1, ease((t - 0.6) / 0.3))
    elif K == "ia":
        a = ease(t / 0.4); coller(im, carte(DOCS), W / 2, 860 + 60 * (1 - a), 0.96 + 0.04 * a + 0.01 * t, a)
        if t > 1.0:  # pastille « lu par l'IA suisse »
            f = inter("Inter-Bold", 38); s = TX["ia"]; w = tl(s, f); c = Image.new("RGBA", (int(w) + 70, 80)); dd = ImageDraw.Draw(c)
            dd.rounded_rectangle((0, 0, w + 69, 79), 40, fill=TERRA + (255,)); dd.text((35, 40), s, font=f, fill="white", anchor="lm"); coller(im, c, W / 2 + 180, 560, pop((t - 1.0) / 0.3) if t < 1.3 else 1)
        if t > 2.6:
            f = inter("Inter-Bold", 38); s = TX["valide"]; w = tl(s, f); c = Image.new("RGBA", (int(w) + 70, 80)); dd = ImageDraw.Draw(c)
            dd.rounded_rectangle((0, 0, w + 69, 79), 40, fill=(60, 130, 80, 255)); dd.text((35, 40), s, font=f, fill="white", anchor="lm"); coller(im, c, W / 2 - 200, 1150, pop((t - 2.6) / 0.3) if t < 2.9 else 1)
    elif K == "suite":
        sl = [(LOY, -150, 760, -5), (DEC, 120, 980, 4)]
        for j, (img, dx, y, rot) in enumerate(sl):
            tj = t - j * 0.9
            if tj > 0: c = carte(img).rotate(rot, expand=True, resample=Image.BICUBIC); coller(im, c, W / 2 + dx * ease(tj / 0.5), y + 60 * (1 - ease(tj / 0.4)), 0.8, ease(tj / 0.3))
        for j, s in enumerate(TX["suite"]):
            tj = t - 0.4 - j * 0.9
            if tj > 0:
                f = inter("Inter-Bold", 40); w = tl(s, f); c = Image.new("RGBA", (int(w) + 70, 84)); dd = ImageDraw.Draw(c)
                dd.rounded_rectangle((0, 0, w + 69, 83), 42, fill=(255, 250, 244, 250), outline=TERRA_C + (255,), width=3); dd.text((35, 42), s, font=f, fill=CHOCO, anchor="lm")
                coller(im, c, 120 + c.size[0] / 2, 380 + j * 100, pop(tj / 0.3) if tj < 0.3 else 1)
    elif K == "offre":
        c = arrondi(Image.new("RGBA", (900, 520), (255, 255, 255, 255)), 40); d = ImageDraw.Draw(c)
        d.text((450, 170), TX["loc"], font=inter("InterDisplay-Black", 84), fill=CHOCO, anchor="mm"); d.text((450, 270), TX["gratuit"], font=inter("InterDisplay-Black", 84), fill=TERRA, anchor="mm")
        f = inter("Inter-SemiBold", 40); s = TX["duree"]; w = tl(s, f); d.rounded_rectangle((450 - w / 2 - 30, 350, 450 + w / 2 + 30, 420), 35, fill=(250, 226, 208)); d.text((450, 385), s, font=f, fill=TERRA, anchor="mm")
        coller(im, ombre(c, 40, a=70), W / 2, 880 + 50 * (1 - ease(t / 0.4)), 1, ease(t / 0.35))
    elif K == "baux":
        a = ease(t / 0.4); coller(im, carte(BAUXL), W / 2, 640 + 60 * (1 - a), 1, a)
        tb = t - 1.3
        if tb > 0: b = carte(BAUXF).rotate(-2, expand=True, resample=Image.BICUBIC); coller(im, b, W / 2, 1230 + 60 * (1 - ease(tb / 0.4)), 1, ease(tb / 0.3))
    elif K == "fixation":
        a = ease(t / 0.4); coller(im, carte(FIX), W / 2, 860 + 60 * (1 - a), 0.97 + 0.03 * a + 0.01 * t, a)
        if t > 1.0: pastille(im, TX["etape"], TERRA, W / 2 + 230, 520, t - 1.0)
    elif K == "hausse":
        a = ease(t / 0.4); coller(im, carte(HAU1), W / 2, 640 + 60 * (1 - a), 1, a)
        tb = t - 1.6
        if tb > 0: coller(im, carte(HAU2), W / 2, 1200 + 50 * (1 - ease(tb / 0.4)), 1.0, ease(tb / 0.3))
        if t > 3.2: pastille(im, TX["justifie"], (60, 130, 80), W / 2, 1440, t - 3.2)
    elif K == "formules":
        a = ease(t / 0.4); coller(im, carte(FICHE), W / 2, 640 + 60 * (1 - a), 1, a)
        if t > 0.3: coller(im, carte(BOUTONS, 24), W / 2, 1000 + 40 * (1 - ease((t - 0.3) / 0.4)), 1, ease((t - 0.3) / 0.3))
        for j, s_ in enumerate(TX["formules"]):
            tj = t - 0.5 - j * 0.45
            if tj > 0: pastille(im, s_, TERRA if j == 0 else CHOCO, W / 2, 1180 + j * 95, tj)
        if t > 2.4: pastille(im, TX["envoyez"], (60, 130, 80), W / 2, 1480, t - 2.4)
    elif K == "pdf":
        a = ease(t / 0.4); coller(im, carte(FICHE), W / 2, 640 + 60 * (1 - a), 1, a)
        if t > 0.4: coller(im, carte(GEN, 24), W / 2, 1000 + 40 * (1 - ease((t - 0.4) / 0.4)), 1, ease((t - 0.4) / 0.3))
        for j, s_ in enumerate(TX["pdf"]):
            tj = t - 0.9 - j * 0.45
            if tj > 0: pastille(im, s_, TERRA if j == 0 else CHOCO, W / 2, 1200 + j * 95, tj)
    elif K == "relis":
        a = ease(t / 0.4); coller(im, carte(BAUXF), W / 2, 760 + 60 * (1 - a), 1, a)
        if t > 0.8: pastille(im, TX["relis"], (60, 130, 80), W / 2, 1160, t - 0.8)
    elif K == "decompte":
        a = ease(t / 0.4); coller(im, carte(DLIST), W / 2, 820 + 60 * (1 - a), 0.97 + 0.03 * a + 0.01 * t, a)
    elif K == "repartition":
        a = ease(t / 0.4); coller(im, carte(DTIT), W / 2, 470 + 60 * (1 - a), 1, a)
        tb = t - 0.5
        if tb > 0: coller(im, carte(DMONT), W / 2, 880 + 50 * (1 - ease(tb / 0.4)), 1, ease(tb / 0.3))
        for j, s_ in enumerate(TX["rep"]):
            tj = t - 1.4 - j * 0.5
            if tj > 0: pastille(im, s_, TERRA if j < 2 else CHOCO, W / 2, 1200 + j * 95, tj)
    elif K == "verifie":
        a = ease(t / 0.4); coller(im, carte(DMONT), W / 2, 820 + 60 * (1 - a), 1, a)
        if t > 0.6: pastille(im, TX["verifie"], (60, 130, 80), W / 2, 1240, t - 0.6)
    elif K == "depot":
        a = ease(t / 0.4); coller(im, carte(RTIT), W / 2, 760 + 60 * (1 - a), 0.97 + 0.03 * a + 0.01 * t, a)
        for j, s_ in enumerate(TX["depot"]):
            tj = t - 0.8 - j * 0.45
            if tj > 0: pastille(im, s_, CHOCO if j == 0 else TERRA, W / 2, 1060 + j * 95, tj)
    elif K == "rattache":
        a = ease(t / 0.4); coller(im, carte(RLIST), W / 2, 800 + 60 * (1 - a), 0.97 + 0.03 * a + 0.01 * t, a)
        if t > 1.0: pastille(im, TX["rattache"], (60, 130, 80), W / 2, 1330, t - 1.0)
    elif K == "controle":
        a = ease(t / 0.4); coller(im, carte(RVIDE), W / 2, 800 + 60 * (1 - a), 1, a)
        if t > 0.7: pastille(im, TX["controle"], (60, 130, 80), W / 2, 1240, t - 0.7)
    elif K == "fin" and CONFORME:
        c = arrondi(Image.new("RGBA", (900, 640), (255, 255, 255, 255)), 40); d = ImageDraw.Draw(c); lg = logo(520); c.alpha_composite(lg, (190, 80))
        d.text((450, 270), TX["cta"][0], font=inter("InterDisplay-Bold", 62), fill=CHOCO, anchor="mm")
        d.text((450, 350), TX["cta"][1], font=inter("Inter-SemiBold", 44), fill=TERRA, anchor="mm")
        f = inter("Inter-Bold", 50); w = tl(TX["lien"], f); d.rounded_rectangle((450 - w / 2 - 50, 440, 450 + w / 2 + 50, 540), 50, fill=(0xA8, 0x5E, 0x37)); d.text((450, 490), TX["lien"], font=f, fill="white", anchor="mm")
        coller(im, ombre(c, 40, a=70), W / 2, 880, 0.94 + 0.06 * ease(t / 0.4), ease(t / 0.3))
        d2 = ImageDraw.Draw(im); d2.text((W / 2, 1800), TX["mention"], font=inter("Inter-Regular", 28), fill=(140, 110, 90), anchor="mm")
    else:
        c = arrondi(Image.new("RGBA", (900, 560), (255, 255, 255, 255)), 40); d = ImageDraw.Draw(c); lg = logo(520); c.alpha_composite(lg, (190, 90))
        d.text((450, 300), TX["essai"], font=inter("InterDisplay-Bold", 66), fill=CHOCO, anchor="mm")
        if t > 0.5: d.line((450 - 330 * ease((t - 0.5) / 0.5), 350, 450 + 330 * ease((t - 0.5) / 0.5), 350), fill=TERRA, width=6)
        d.text((450, 440), "gestorent.ch", font=inter("Inter-SemiBold", 52), fill=TERRA, anchor="mm")
        coller(im, ombre(c, 40, a=70), W / 2, 880, 0.94 + 0.06 * ease(t / 0.4), ease(t / 0.3))
        d2 = ImageDraw.Draw(im); d2.text((W / 2, 1800), TX["mention"], font=inter("Inter-Regular", 28), fill=(140, 110, 90), anchor="mm")
    if K != "fin": legende(im, E.sans_point(PHRASES[k]), t)
    return im

def gen():
    T = 0
    for k, dk in enumerate(D):
        for i in range(int(dk * FPS)):
            t = i / FPS; yield plan(k, t, T + t)
        T += dk
total = sum(D); coupes = [sum(D[:k]) for k in range(NP)]
# voix : chaque phrase posée au début de son plan
tmp = tempfile.mkdtemp(); voix = f"{tmp}/voix.wav"
ins = sum([["-i", f"{DOS}/v{i + 1}.wav"] for i in range(NP)], [])
flt = "".join(f"[{i}:a]adelay={int((coupes[i] + 0.15) * 1000)}|{int((coupes[i] + 0.15) * 1000)}[a{i}];" for i in range(NP)) + "".join(f"[a{i}]" for i in range(NP)) + f"amix=inputs={NP}:normalize=0,apad,atrim=0:{total}[v]"
subprocess.run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", flt, "-map", "[v]", "-ac", "1", voix], check=True)
# rendre() de essais2 mixe la voix (8 s par défaut) : on lui passe une voix déjà calée sur toute la durée
E_rendre_src = E.rendre
def rendre(gen, total, musique, coupes, voix, OUT):
    tmp2 = tempfile.mkdtemp(); muet = f"{tmp2}/v.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", muet], stdin=subprocess.PIPE)
    for im in gen: ff.stdin.write(im.convert("RGB").tobytes())
    ff.stdin.close(); ff.wait()
    sc = [{"type": "choc", "d": b - a, "fond": "choco", "lignes": {"fr": ["."]}, "logo": False} for a, b in zip(coupes, coupes[1:] + [total])]
    json.dump({"scenes": sc, "musique": musique, "impacts": False}, open(f"{tmp2}/m.json", "w"))
    subprocess.run([sys.executable, os.path.join(E.ICI, "..", "reels", "reel.py"), f"{tmp2}/m.json", "fr", CAP, f"{tmp2}/m.mp4"], check=True, capture_output=True)
    flt = f"[1:a]volume=0.18,atrim=0:{total},lowpass=f=6000,afade=t=in:d=0.6[m];[2:a]volume=1.25[v];[m][v]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89[a]"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", muet, "-i", f"{tmp2}/m.mp4", "-i", voix, "-filter_complex", flt, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT], check=True)
    print(OUT, f"{total:.1f} s")
rendre(gen(), total, "doux", [0], voix, OUT)
