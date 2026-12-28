#!/usr/bin/env python3
"""Audit bloquant d'un lot de la semaine, avant toute relecture humaine.

Usage :
  python3 outils/audit-lot.py a-publier/AAAA-MM-JJ-semaine.json
  python3 outils/audit-lot.py LOT.json --sans-medias          # textes seulement
  python3 outils/audit-lot.py --sync-prix ../gestorent-app      # 01 == code de l'app ?
  python3 outils/audit-lot.py --auto-test                       # 01 == 02 ?

Lit 01-VERITE-PRODUIT.yaml (faits, CTA), 02-REGLES-MARQUE.md (bloc « lexique »)
et journal.json (rotation). Sortie : CONFORME, ou la liste des erreurs par
jour · format · langue. Code de sortie 1 s'il reste une erreur bloquante.
Besoin : Python 3.9+, PyYAML, ffprobe (pour les médias).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    sys.exit("PyYAML manquant : pip install pyyaml")

RACINE = Path(__file__).resolve().parent.parent
JOURS_REPOS = 42          # même (fonction_id, angle) : pas avant 42 jours (6 semaines). Modifiable.
FORMATS = ("publication", "reel", "histoire")
LANGUES = ("fr", "de")
ANGLES = {"douleur", "methode", "saison", "controle", "calcul", "erreur", "avant_apres", "question"}
THEMES_VISUELS = {"chocolat", "clair", "terracotta", "capture"}
DUREES = {"publication": (14.0, 29.5), "reel": (8.0, 11.5), "histoire": (12.0, 29.5)}
SOUS_TITRE_MAX, SOUS_TITRE_LIGNES = 38, 2
TITRE_YT_MAX = 60
SUFFIXE_YT = " | Gestorent"
# Rythme décidé par Gabriel le 20.12.2026 (02 § 3.5) : 1 format par jour, en FR et DE.
MIX_SEMAINE = {"reel": 3, "histoire": 3, "publication": 1}   # pour un lot de 7 jours
# Réseaux par jour de semaine (0 = lundi … 6 = dimanche).
RESEAUX_TOUS_LES_JOURS = {"instagram", "tiktok"}
RESEAUX_PAR_JOUR = {
    "linkedin": {0, 2, 4}, "facebook": {0, 2, 4},   # lundi, mercredi, vendredi
    "youtube": {1, 3, 5},                           # mardi, jeudi, samedi
    "google": {2},                                  # mercredi
}


def reseaux_attendus(date_iso: str) -> set[str]:
    jour = dt.date.fromisoformat(date_iso[:10]).weekday()
    return RESEAUX_TOUS_LES_JOURS | {r for r, jours in RESEAUX_PAR_JOUR.items() if jour in jours}
PALIER_CTA = {"decouverte": "CTA_GRATUIT", "pro": "CTA_ESSAI_PRO",
              "business": "CTA_ESSAI_BUSINESS", "palier_4": "CTA_ESSAI_P99"}
CANTONS = {"fr": "dans les cantons dont la formule est disponible dans Gestorent",
           "de": "in den Kantonen, deren Formular in Gestorent verfügbar ist"}
GESTE = {"fr": r"relisez, (le |la |l'avis )?signez et (l')?envoy\w*[^.\n]{0,25}vous-même",
         "de": r"prüfen, unter(schreiben|zeichnen) und versenden[^.\n]{0,15}selbst"}
DECLENCHEUR_FORMULE = {
    "fr": r"formule officielle|avis de fixation|avis de hausse|hausse de loyer|avis de majoration|congé sur formule",
    "de": r"amtliche[nms]? Formular|Anfangsmietzins|Mietzinserhöhung|Mitteilung des Anfangs|Kündigungsformular",
}
MENTION_IA = {"fr": "Scène fictive générée par IA", "de": "Fiktive Szene, mit KI erstellt"}
MENTION_VOIX_IA = {"fr": "Voix off générée par IA", "de": "KI-generierte Stimme"}
VOIX_NOM_AUTORISEE = "vivienne"
EMOJI = re.compile("[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0001F000-\U0001F2FF⭐⬆↔-⇿]")
# Point au bout d'une ligne (02 § 2.5) ; « … », « ... », « etc. » et les sigles (P.P.E.) passent.
POINT_FINAL = re.compile(r"(?<!\.)(?<!\betc)(?<!\b\w)\.[\s»\"”)]*$")
HASHTAG = re.compile(r"(?<![\w/])#(\w+)")


# ── Chargement ─────────────────────────────────────────────────────────────
def charger_verite() -> dict:
    return yaml.safe_load((RACINE / "01-VERITE-PRODUIT.yaml").read_text(encoding="utf-8"))


def charger_marque() -> tuple[list[dict], str]:
    texte = (RACINE / "02-REGLES-MARQUE.md").read_text(encoding="utf-8")
    bloc = re.search(r"```yaml\n(lexique:.*?)```", texte, re.S)
    if not bloc:
        sys.exit("02-REGLES-MARQUE.md : bloc ```yaml lexique: introuvable")
    return yaml.safe_load(bloc.group(1))["lexique"], texte


def charger_journal() -> list[dict]:
    p = RACINE / "journal.json"
    if not p.exists():
        return []
    return json.loads(p.read_text(encoding="utf-8")).get("historique", [])


# ── Rapport ────────────────────────────────────────────────────────────────
class Rapport:
    def __init__(self):
        self.lignes: list[tuple[str, str, str]] = []

    def bloque(self, ou: str, msg: str):
        self.lignes.append(("BLOQUANT", ou, msg))

    def alerte(self, ou: str, msg: str):
        self.lignes.append(("ALERTE", ou, msg))

    @property
    def nb_bloquants(self) -> int:
        return sum(1 for n, _, _ in self.lignes if n == "BLOQUANT")

    def afficher(self, titre: str) -> int:
        print(f"\n=== Audit · {titre} ===")
        if not self.lignes:
            print("CONFORME")
            return 0
        ou_prec = None
        for niveau, ou, msg in sorted(self.lignes, key=lambda x: (x[1], x[0])):
            if ou != ou_prec:
                print(f"\n{ou}")
                ou_prec = ou
            print(f"  {'✗' if niveau == 'BLOQUANT' else '!'} {niveau:9} {msg}")
        nb_a = len(self.lignes) - self.nb_bloquants
        verdict = "À CORRIGER" if self.nb_bloquants else "CONFORME (avec alertes)"
        print(f"\nVerdict : {verdict} · {self.nb_bloquants} bloquant(s), {nb_a} alerte(s)")
        return 1 if self.nb_bloquants else 0


# ── Contrôles de texte ─────────────────────────────────────────────────────
def norm(s: str) -> str:
    return unicodedata.normalize("NFC", s or "")


def phrases(texte: str) -> list[str]:
    return [p for p in re.split(r"(?<=[.!?])\s+|\n+", texte) if p.strip()]


def controle_lexique(r: Rapport, ou: str, champ: str, texte: str, langue: str, fonction_id: str, lexique: list[dict]):
    if not texte:
        return
    for regle in lexique:
        if regle.get("langue") and regle["langue"] != langue:
            continue
        if regle.get("fonctions") and fonction_id not in regle["fonctions"]:
            continue
        flags = 0 if regle.get("casse") else re.I
        motif = re.compile(regle["motif"], flags)
        sauf = re.compile(regle["sauf"], re.I) if regle.get("sauf") else None
        for ph in phrases(texte):
            m = motif.search(ph)
            if m and not (sauf and sauf.search(ph)):
                msg = f"{champ} : « {m.group(0)} » interdit ({regle['raison']})"
                (r.bloque if regle["niveau"] == "bloquant" else r.alerte)(ou, msg)
                break


def controle_point_final(r: Rapport, ou: str, f: dict):
    """02 § 2.5 : jamais de point au bout d'une ligne affichée. La voix off garde les siens."""
    affiches = [(c, f.get(c)) for c in ("texte", "texte_tiktok", "texte_image", "titre_youtube", "titre_tiktok", "alt")]
    affiches += [(f"écran {i}", "\n".join(str(v) for v in e.values())) for i, e in enumerate(f.get("ecrans", []), 1)]
    affiches += [(f"sous-titre {i}", str(st)) for i, st in enumerate(f.get("sous_titres", []), 1)]
    for champ, valeur in affiches:
        for l in re.split(r"\n|<br\s*/?>", norm(valeur or "")):
            if POINT_FINAL.search(l):
                (r.alerte if champ == "alt" else r.bloque)(ou, f"{champ} : point au bout de la ligne « …{l.strip()[-40:]} »")


def controle_cta(r: Rapport, ou: str, texte: str, langue: str, code: str, verite: dict):
    bloc = verite["cta"][code][langue]["texte"]
    lignes = [l.strip() for l in texte.splitlines()]
    try:
        i = lignes.index(bloc[0])
        ok = lignes[i + 1] == bloc[1]
    except (ValueError, IndexError):
        ok = False
    if not ok:
        r.bloque(ou, f"texte : bloc {code} absent ou modifié. Attendu, sur 2 lignes : « {bloc[0]} » / « {bloc[1]} »")
    autres = [c for c in verite["cta"] if c != code]
    for c in autres:
        for l in verite["cta"][c][langue]["texte"]:
            if l in lignes and l not in bloc:
                r.bloque(ou, f"texte : ligne du bloc {c} présente alors que la fonction impose {code}")
    for l in lignes:
        if re.search(r"sans carte|ohne Kreditkarte", l, re.I) and re.search(r"CHF|sans limite de durée|ohne zeitliche Begrenzung", l, re.I):
            r.bloque(ou, f"texte : « sans carte » sur la même ligne que le gratuit ou un prix : « {l} »")
        if re.search(r"sans limite de durée|ohne zeitliche Begrenzung", l, re.I) and re.search(r"\b(testez|essayez|testen)\b", l, re.I):
            r.bloque(ou, f"texte : « Testez/Essayez » à côté du gratuit à vie : « {l} »")


def controle_portee(r: Rapport, ou: str, f: dict, langue: str, fmt: str):
    texte = f.get("texte", "")
    ty = f.get("titre_youtube", "")
    if not ty:
        r.bloque(ou, "titre_youtube manquant")
    else:
        if len(ty) > TITRE_YT_MAX:
            r.bloque(ou, f"titre_youtube : {len(ty)} caractères (≤ {TITRE_YT_MAX}) « {ty} »")
        if not ty.endswith(SUFFIXE_YT):
            r.bloque(ou, f"titre_youtube : doit finir par « {SUFFIXE_YT.strip()} » « {ty} »")
    tt = f.get("titre_tiktok", "")
    attendu = ty[: -len(SUFFIXE_YT)] if ty.endswith(SUFFIXE_YT) else ty
    if not tt:
        r.bloque(ou, "titre_tiktok manquant (Metricool refuse le post TikTok)")
    elif tt != attendu:
        r.alerte(ou, f"titre_tiktok différent du titre YouTube sans « | Gestorent » : « {tt} »")
    n_emoji = len(EMOJI.findall(texte))
    if n_emoji > 2:
        r.bloque(ou, f"texte : {n_emoji} émojis (≤ 2)")
    tags = HASHTAG.findall(texte)
    if not 3 <= len(tags) <= 5:
        r.bloque(ou, f"texte : {len(tags)} hashtags (3 à 5)")
    for t in tags:
        if t.islower() and len(t) > 6:
            r.alerte(ou, f"hashtag #{t} : écrire en CamelCase")
    lien_ok = "gestorent.ch/de" if langue == "de" else "gestorent.ch"
    if lien_ok not in texte:
        r.bloque(ou, f"texte : lien {lien_ok} absent")
    if langue == "fr" and "gestorent.ch/de" in texte:
        r.bloque(ou, "texte FR : lien gestorent.ch/de")
    fg = f.get("fiche_google")
    if fg is not None:
        if len(fg) > 1500:
            r.bloque(ou, f"fiche_google : {len(fg)} caractères (≤ 1500)")
        if HASHTAG.search(fg):
            r.bloque(ou, "fiche_google : pas de hashtags")
        if f"https://{lien_ok}" not in fg:
            r.bloque(ou, f"fiche_google : lien https://{lien_ok} absent")
    if fmt == "publication" and f.get("media_image") and not f.get("alt"):
        r.bloque(ou, "alt (texte alternatif) manquant pour l'image")
    tags_yt = " ".join(f.get("tags_youtube", []))
    if re.search(r"Bexio|Abacus|AbaNinja|kDrive", tags_yt, re.I):
        r.bloque(ou, "tags_youtube : fonction retirée citée")


def controle_tiktok(r: Rapport, ou: str, o: dict, f: dict, langue: str, fid: str, attendu: str, verite: dict, lexique: list, legale: bool):
    """Légende TikTok (02 § 3.6) : mêmes règles que `texte`, plus accroche courte et longueur."""
    tt = f.get("texte_tiktok")
    if not tt:
        r.alerte(ou, "texte_tiktok absent : TikTok recevra `texte` (02 § 3.6)")
        return
    tt = norm(tt)
    ouT = f"{ou} · TikTok"
    controle_cta(r, ouT, tt, langue, attendu, verite)
    controle_lexique(r, ouT, "texte_tiktok", tt, langue, fid, lexique)
    g = dict(f, texte=tt, fiche_google=None, media_image=None)
    controle_portee(r, ouT, g, langue, "tiktok")
    controle_formule(r, ouT, g, langue, legale)
    controle_ia(r, ouT, o, g, langue)
    premiere = tt.strip().splitlines()[0]
    if len(premiere) > 70:
        r.bloque(ouT, f"texte_tiktok : 1re ligne de {len(premiere)} caractères (≤ 70) « {premiere} »")
    if len(tt) > 600:
        r.bloque(ouT, f"texte_tiktok : {len(tt)} caractères (≤ 600)")
    if "?" not in "\n".join(tt.splitlines()[1:]):
        r.alerte(ouT, "texte_tiktok : pas de question qui invite à commenter")


def controle_formule(r: Rapport, ou: str, f: dict, langue: str, obligatoire: bool):
    tout = "\n".join([f.get("texte", ""), f.get("voix_off", ""), f.get("fiche_google", "") or ""]
                     + [" ".join(str(v) for v in e.values()) for e in f.get("ecrans", [])])
    declenche = obligatoire or re.search(DECLENCHEUR_FORMULE[langue], tout, re.I)
    if not declenche:
        return
    if CANTONS[langue] not in f.get("texte", ""):
        r.bloque(ou, f"texte : formule officielle sans « {CANTONS[langue]} »")
    if not re.search(GESTE[langue], f.get("texte", ""), re.I):
        r.bloque(ou, "texte : le geste du propriétaire manque (relit, signe et envoie lui-même)")
    if f.get("ecrans") and not any(CANTONS[langue][:25].lower() in " ".join(str(v) for v in e.values()).lower()
                                   for e in f["ecrans"]):
        r.alerte(ou, "écrans : la clause des cantons n'apparaît sur aucun écran")


def controle_ecrans(r: Rapport, ou: str, f: dict, langue: str):
    ecrans = f.get("ecrans", [])
    surtitre = "Mit Gestorent" if langue == "de" else "Avec Gestorent"
    n = sum(1 for e in ecrans if str(e.get("k", "")).strip() == surtitre)
    if n > 1:
        r.bloque(ou, f"écrans : « {surtitre} » sur {n} écrans (1 seul, le 2e)")
    pays = "Schweiz" if langue == "de" else "Suisse"
    n = sum(1 for e in ecrans if pays.lower() in " ".join(str(v) for v in e.values()).lower())
    if n > 1:
        r.alerte(ou, f"écrans : « {pays} » répété sur {n} écrans")
    for i, st in enumerate(f.get("sous_titres", []), 1):
        lignes = str(st).split("\n")
        if len(lignes) > SOUS_TITRE_LIGNES:
            r.bloque(ou, f"sous-titre {i} : {len(lignes)} lignes (≤ {SOUS_TITRE_LIGNES})")
        for l in lignes:
            if len(l) > SOUS_TITRE_MAX:
                r.bloque(ou, f"sous-titre {i} : {len(l)} caractères sur une ligne (≤ {SOUS_TITRE_MAX}) « {l} »")


def controle_voix(r: Rapport, ou: str, fmt_obj: dict, f: dict, langue: str):
    vo = f.get("voix_off", "")
    if not vo:
        return
    voix = str(fmt_obj.get("voix", "")).lower()
    if VOIX_NOM_AUTORISEE not in voix and re.search(r"gestorent", vo, re.I):
        r.bloque(ou, f"voix_off : « Gestorent » prononcé par une voix autre que Vivienne ({fmt_obj.get('voix')})")
    if re.search(r"\bPPE\b", vo):
        r.bloque(ou, "voix_off : écrire « P.P.E. » (sinon « peup »)")
    if re.search(r"\bIPC\b|\bLTV\b", vo):
        r.bloque(ou, "voix_off : épeler « I.P.C. » / « L.T.V. »")
    if re.search(r"\bcamt\b", vo, re.I):
        r.bloque(ou, "voix_off : écrire « camte » (FR) / « kamt » (DE)")
    if re.search(r"CHF|\d", vo):
        r.alerte(ou, "voix_off : chiffres ou « CHF » à écrire en toutes lettres")
    if re.search(r"gestorent\.ch", vo, re.I):
        r.bloque(ou, "voix_off : écrire « gestorent point c h » / « gestorent punkt c h »")
    if langue == "de" and re.search(r"\bBanana\b(?! Buchhaltung)", vo):
        r.bloque(ou, "voix_off DE : écrire « Banana Buchhaltung »")


def controle_ia(r: Rapport, ou: str, fmt_obj: dict, f: dict, langue: str):
    texte = f.get("texte", "")
    if fmt_obj.get("ia") is True and MENTION_IA[langue] not in texte:
        r.bloque(ou, f"texte : mention « {MENTION_IA[langue]} » manquante (scène ou avatar IA)")
    if fmt_obj.get("voix_ia") is True and not fmt_obj.get("ia") and MENTION_VOIX_IA[langue] not in texte:
        r.alerte(ou, f"texte : mention « {MENTION_VOIX_IA[langue]} » attendue (voix IA)")


def controle_captures(r: Rapport, ou: str, f: dict, fonction: dict, verite: dict):
    cap = verite["captures"]
    for c in f.get("captures", []):
        nom = Path(c).name
        if nom in cap["interdites"]:
            r.bloque(ou, f"capture {nom} interdite (écran vide)")
        elif nom in cap["recadrage_obligatoire"]:
            r.alerte(ou, f"capture {nom} : vérifier que le bandeau « Lecture seule » est coupé")
        elif nom not in cap["valides"] and not re.search(r"-recadre|-crop", nom):
            r.bloque(ou, f"capture {nom} hors du compte démo (01 › captures)")
        if not fonction.get("capture_dispo"):
            r.bloque(ou, f"capture {nom} : la fonction {fonction['id']} n'a pas de capture (suivre alternative_visuelle)")


# ── Médias ─────────────────────────────────────────────────────────────────
def chemin_local(url: str, base: str) -> Path | None:
    if not url:
        return None
    if url.startswith("http"):
        if base and url.startswith(base):
            return RACINE / "medias" / url[len(base):]
        m = re.search(r"/main/(.+)$", url)
        return RACINE / m.group(1) if m else None
    return RACINE / url


def ffprobe(p: Path) -> tuple[int, int, float] | None:
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                              "stream=width,height:format=duration", "-of", "json", str(p)],
                             capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return None
    d = json.loads(out)
    s = d.get("streams", [{}])[0]
    return int(s.get("width", 0)), int(s.get("height", 0)), float(d.get("format", {}).get("duration", 0))


def controle_media(r: Rapport, ou: str, f: dict, fmt: str, base: str):
    url = f.get("media_video") or f.get("media")
    p = chemin_local(url, base)
    if not url:
        r.bloque(ou, "média vidéo manquant")
        return
    if p is None or not p.exists():
        r.bloque(ou, f"vidéo introuvable dans le dépôt : {url}")
        return
    info = ffprobe(p)
    if info is None:
        r.bloque(ou, f"ffprobe impossible sur {p.name}")
        return
    w, h, d = info
    if (w, h) != (1080, 1920):
        r.bloque(ou, f"{p.name} : {w}×{h} (attendu 1080×1920)")
    mini, maxi = DUREES[fmt]
    if d >= maxi:
        r.bloque(ou, f"{p.name} : {d:.1f} s (strictement < {maxi} s)")
    elif d < mini:
        r.alerte(ou, f"{p.name} : {d:.1f} s (≥ {mini} s attendu)")
    img = f.get("media_image")
    if img:
        pi = chemin_local(img, base)
        if pi is None or not pi.exists():
            r.bloque(ou, f"image introuvable dans le dépôt : {img}")
        else:
            info = ffprobe(pi)
            if info and (info[0], info[1]) != (1080, 1350):
                r.bloque(ou, f"{pi.name} : {info[0]}×{info[1]} (attendu 1080×1350)")


# ── Rotation ───────────────────────────────────────────────────────────────
def controle_rotation(r: Rapport, lot: dict, journal: list[dict]):
    entrees = list(journal)
    for j in lot.get("jours", []):
        for fmt in FORMATS:
            o = j.get("formats", {}).get(fmt)
            if o:
                entrees.append({"date": j["date"], "format": fmt, "fonction_id": o.get("fonction_id"),
                                "angle": o.get("angle"), "theme_visuel": o.get("theme_visuel"),
                                "style": o.get("style"), "voix": o.get("voix"), "_lot": True})
    par_date: dict[str, list[dict]] = {}
    for e in entrees:
        par_date.setdefault(e["date"][:10], []).append(e)

    def d(s):
        return dt.date.fromisoformat(s[:10])

    for e in [x for x in entrees if x.get("_lot")]:
        ou = f"{e['date']} · {e['format']}"
        jour = d(e["date"])
        for x in entrees:
            if x is e or not x.get("fonction_id"):
                continue
            ecart = (jour - d(x["date"])).days
            if x.get("_lot") and ecart < 0:
                continue
            if x["fonction_id"] == e["fonction_id"] and x.get("angle") == e["angle"] and 0 < ecart < JOURS_REPOS:
                r.bloque(ou, f"couple ({e['fonction_id']}, {e['angle']}) déjà publié le {x['date'][:10]} "
                             f"({x['format']}) : attendre {JOURS_REPOS} jours")
            if x["fonction_id"] == e["fonction_id"] and ecart == 0 and x["format"] != e["format"] and FORMATS.index(x["format"]) < FORMATS.index(e["format"]):
                r.bloque(ou, f"fonction {e['fonction_id']} déjà utilisée le même jour ({x['format']})")
            if x["fonction_id"] == e["fonction_id"] and ecart == 1:
                r.bloque(ou, f"fonction {e['fonction_id']} déjà utilisée la veille ({x['format']})")
            if ecart == 1 and x["format"] == e["format"]:
                for cle in ("theme_visuel", "style", "voix"):
                    if cle == "style" and e["format"] == "publication":
                        continue  # la publication est toujours en diapos : on varie thème visuel et voix
                    if cle == "voix" and "musique" in str(e.get(cle, "")).lower():
                        continue
                    a, b = str(e.get(cle) or "").lower(), str(x.get(cle) or "").lower()
                    if cle == "style":
                        a, b = a.split(" ")[0], b.split(" ")[0]
                    if a and b and a == b:
                        r.bloque(ou, f"{cle} « {e[cle]} » identique à la veille")
        if e["format"] == "histoire":
            reel = next((x for x in par_date[e["date"][:10]] if x["format"] == "reel" and x.get("_lot")), None)
            if reel and reel.get("style") and e.get("style") and reel["style"].split(" ")[0].lower() == e["style"].split(" ")[0].lower():
                r.bloque(ou, f"même style que le Reel du jour ({e['style']})")


# ── Lot ────────────────────────────────────────────────────────────────────
def auditer_lot(chemin: Path, sans_medias: bool) -> int:
    verite = charger_verite()
    lexique, _ = charger_marque()
    fonctions = {f["id"]: f for f in verite["fonctions"]}
    lot = json.loads(chemin.read_text(encoding="utf-8"))
    r = Rapport()
    if lot.get("version") != 2 or "jours" not in lot:
        r.bloque("lot", "format du lot non reconnu : « version »: 2 et « jours » attendus (voir 03-PROMPT-GENERATEUR.md § 6)")
        return r.afficher(chemin.name)
    base = lot.get("media_base", "")
    mix: dict[str, int] = {}
    for j in lot["jours"]:
        presents = [f for f in FORMATS if j.get("formats", {}).get(f)]
        inconnus = sorted(set(j.get("formats", {})) - set(FORMATS))
        if inconnus:
            r.bloque(str(j.get("date")), f"format(s) inconnu(s) : {inconnus}")
        if len(presents) != 1:
            r.bloque(str(j.get("date")), f"{len(presents)} formats ce jour-là : 1 seul par jour (02 § 3.5)")
        attendus = reseaux_attendus(str(j.get("date")))
        if "publication" in presents and not {"linkedin", "facebook"} & attendus:
            r.bloque(f"{j.get('date')} · publication", "la publication (image) tombe un jour LinkedIn/Facebook (lundi, mercredi, vendredi)")
        reseaux = set(j.get("reseaux") or [])
        if reseaux != attendus:
            r.bloque(str(j.get("date")), f"reseaux {sorted(reseaux)} ≠ attendu {sorted(attendus)} (02 § 3.5)")
        for fmt in presents:
            mix[fmt] = mix.get(fmt, 0) + 1
            o = j["formats"][fmt]
            ou0 = f"{j.get('date')} · {fmt}"
            fid = o.get("fonction_id")
            fonction = fonctions.get(fid)
            if not fonction:
                r.bloque(ou0, f"fonction_id « {fid} » inconnue de 01-VERITE-PRODUIT.yaml")
                continue
            if fonction.get("statut") == "bientot":
                r.bloque(ou0, f"fonction {fid} au statut « bientôt » : ne s'annonce pas comme disponible")
            attendu = fonction["cta"]
            if PALIER_CTA[fonction["palier_min"]] != attendu:
                r.bloque(ou0, f"01 incohérent : {fid} palier {fonction['palier_min']} mais cta {attendu}")
            if o.get("cta") != attendu:
                r.bloque(ou0, f"cta « {o.get('cta')} » ≠ {attendu} imposé par {fid} (palier {fonction['palier_min']})")
            if o.get("angle") not in ANGLES:
                r.bloque(ou0, f"angle « {o.get('angle')} » hors liste {sorted(ANGLES)}")
            if fmt == "publication" and o.get("theme_visuel") not in THEMES_VISUELS:
                r.bloque(ou0, f"theme_visuel « {o.get('theme_visuel')} » hors liste")
            for cle in ("style", "voix"):
                if not o.get(cle):
                    r.bloque(ou0, f"{cle} manquant")
            for langue in LANGUES:
                f = o.get(langue)
                ou = f"{ou0} · {langue.upper()}"
                if not f:
                    r.bloque(ou, "langue absente")
                    continue
                texte = norm(f.get("texte", ""))
                f["texte"] = texte
                controle_cta(r, ou, texte, langue, attendu, verite)
                for champ in ("texte", "titre_youtube", "titre_tiktok", "fiche_google", "alt", "voix_off"):
                    controle_lexique(r, ou, champ, norm(f.get(champ, "") or ""), langue, fid, lexique)
                for i, e in enumerate(f.get("ecrans", []), 1):
                    controle_lexique(r, ou, f"écran {i}", " ".join(str(v) for v in e.values()), langue, fid, lexique)
                for i, st in enumerate(f.get("sous_titres", []), 1):
                    controle_lexique(r, ou, f"sous-titre {i}", str(st), langue, fid, lexique)
                controle_point_final(r, ou, f)
                controle_portee(r, ou, f, langue, fmt)
                controle_formule(r, ou, f, langue, bool(fonction.get("mention_legale")))
                controle_ecrans(r, ou, f, langue)
                controle_voix(r, ou, o, f, langue)
                controle_ia(r, ou, o, f, langue)
                controle_captures(r, ou, f, fonction, verite)
                controle_tiktok(r, ou, o, f, langue, fid, attendu, verite, lexique, bool(fonction.get("mention_legale")))
                if not sans_medias:
                    controle_media(r, ou, f, fmt, base)
    if len(lot["jours"]) == 7 and mix != MIX_SEMAINE:
        r.bloque("semaine", f"répartition {mix} ≠ {MIX_SEMAINE} (02 § 3.5)")
    controle_rotation(r, lot, charger_journal())
    return r.afficher(chemin.name)


# ── Synchronisation avec le code de l'app ──────────────────────────────────
def sync_prix(app: Path) -> int:
    verite = charger_verite()
    r = Rapport()
    plans = (app / "src/lib/plans.ts").read_text(encoding="utf-8")
    bloc = plans[plans.index("export const PLANS"):]
    codes = {p["code"]: (nom, p) for nom, p in verite["paliers"].items()}
    for m in re.finditer(r'key:\s*"(\w+)"(.*?)(?=\n  \{\n    key:|\n\];)', bloc, re.S):
        code, corps = m.group(1), m.group(2)
        def val(cle):
            x = re.search(rf"\b{cle}:\s*(null|\d+)", re.sub(r"//.*", "", corps))
            return None if not x or x.group(1) == "null" else int(x.group(1))
        if code not in codes:
            r.bloque("prix", f"palier {code} du code absent de 01")
            continue
        nom, p = codes.pop(code)
        prix, inclus, plafond = val("priceTtcCents"), val("includedUnits"), val("maxUnits")
        au_dela = val("perLocationTtcCents")
        if prix is None or prix / 100 != p["prix_chf"]:
            r.bloque("prix", f"{nom} : code CHF {prix and prix / 100} ≠ 01 CHF {p['prix_chf']}")
        if inclus != p["inclus"]:
            r.bloque("prix", f"{nom} : code {inclus} locations incluses ≠ 01 {p['inclus']}")
        if plafond != p["plafond"]:
            r.bloque("prix", f"{nom} : code plafond {plafond} ≠ 01 {p['plafond']}")
        if (au_dela / 100 if au_dela is not None else None) != p["au_dela_chf"]:
            r.bloque("prix", f"{nom} : code {au_dela} ct au-delà ≠ 01 {p['au_dela_chf']}")
    for code in codes:
        r.bloque("prix", f"palier {code} de 01 absent du code")
    essai = re.search(r"TRIAL_DAYS\s*=\s*(\d+)", (app / "src/lib/billing/trial.ts").read_text(encoding="utf-8"))
    if not essai or int(essai.group(1)) != verite["essai"]["jours"]:
        r.bloque("essai", f"TRIAL_DAYS = {essai and essai.group(1)} ≠ 01 {verite['essai']['jours']}")
    for code, c in verite["cta"].items():
        for langue in LANGUES:
            t = " ".join(c[langue]["texte"])
            for n in re.findall(r"CHF (\d+)", t):
                if int(n) not in [p["prix_chf"] for p in verite["paliers"].values()]:
                    r.bloque("cta", f"{code} {langue} : CHF {n} ne correspond à aucun palier")
    return r.afficher(f"prix 01 ↔ {app}")


def auto_test() -> int:
    verite = charger_verite()
    lexique, texte02 = charger_marque()
    r = Rapport()
    for code, c in verite["cta"].items():
        for langue in LANGUES:
            if "\n".join(c[langue]["texte"]) not in texte02:
                r.bloque("02", f"bloc {code} {langue.upper()} de 02 différent de 01")
    for f in verite["fonctions"]:
        if PALIER_CTA[f["palier_min"]] != f["cta"]:
            r.bloque("01", f"{f['id']} : palier {f['palier_min']} mais cta {f['cta']}")
        for c in f.get("fichier_capture", []):
            if c not in verite["captures"]["valides"] + verite["captures"]["recadrage_obligatoire"]:
                r.bloque("01", f"{f['id']} : capture {c} hors liste")
    for regle in lexique:
        try:
            re.compile(regle["motif"])
        except re.error as e:
            r.bloque("02", f"motif invalide {regle['motif']} : {e}")
    return r.afficher("cohérence 01 ↔ 02")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("lot", nargs="?", type=Path)
    ap.add_argument("--sans-medias", action="store_true", help="ne contrôle pas les fichiers vidéo")
    ap.add_argument("--sync-prix", type=Path, metavar="DEPOT_APP", help="compare 01 au code de gestorent-app")
    ap.add_argument("--auto-test", action="store_true", help="vérifie la cohérence 01 ↔ 02")
    a = ap.parse_args()
    code = auto_test()
    if a.sync_prix:
        code |= sync_prix(a.sync_prix)
    if a.lot:
        code |= auditer_lot(a.lot, a.sans_medias)
    elif not (a.sync_prix or a.auto_test):
        ap.print_help()
    sys.exit(code)


if __name__ == "__main__":
    main()
