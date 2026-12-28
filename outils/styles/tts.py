#!/usr/bin/env python3
"""Voix off par l'API Gemini TTS (voix variées, autres que Vivienne). Clé lue dans --env, jamais affichée.
Usage : tts.py --env F --voix Charon --langue fr --sortie x.wav --texte "..." [--style "..."]
Le texte s'écrit avec l'orthographe affichée (« Business ») : ../voix/prononciation.json donne la graphie envoyée à la voix.
--essai affiche le texte envoyé, sans appel ni clé. --graphie Gestorent=Dschestorent essaie une autre graphie que celle du dictionnaire."""
import argparse, base64, json, os, re, subprocess, sys, urllib.request
a = argparse.ArgumentParser(); a.add_argument("--env"); a.add_argument("--voix", default="Charon"); a.add_argument("--sortie"); a.add_argument("--texte")
a.add_argument("--style", default="")  # toute consigne de style est lue à voix haute : la laisser vide
a.add_argument("--modele", default="gemini-3.8-flash-tts"); a.add_argument("--langue", choices=["fr", "de"]); a.add_argument("--essai", action="store_true"); a.add_argument("--graphie", action="append", default=[], metavar="Mot=son"); o = a.parse_args()
DICO = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "voix", "prononciation.json"), encoding="utf-8"))
motif = lambda m: r"(?<![\w-])" + re.escape(m) + r"(?![\w-])"
if not o.langue and any(re.search(motif(m), o.texte) for d in DICO.values() for m in d):
    sys.exit("--langue fr|de obligatoire : le texte contient un mot du dictionnaire de prononciation.")
for m, son in {**DICO.get(o.langue, {}), **dict(g.split("=", 1) for g in o.graphie)}.items(): o.texte = re.sub(motif(m), son, o.texte)
print("Texte envoyé à la voix :", o.texte)
if o.essai: sys.exit()
k = [l.split("=", 1)[1].strip() for l in open(o.env) if l.startswith("GEMINI_API_KEY=")][0]
corps = {"contents": [{"parts": [{"text": f"{o.style} {o.texte}"}]}],
         "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": o.voix}}}}}
req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{o.modele}:generateContent", json.dumps(corps).encode(),
                             {"x-goog-api-key": k, "Content-Type": "application/json"})
d = json.load(urllib.request.urlopen(req, timeout=300))
p = d["candidates"][0]["content"]["parts"][0]["inlineData"]; pcm = base64.b64decode(p["data"])
rate = int(p.get("mimeType", "rate=24000").split("rate=")[-1].split(";")[0]) if "rate=" in p.get("mimeType", "") else 24000
# l'API renvoie soit un WAV complet (en-tête RIFF), soit du PCM brut : lire l'en-tête comme du son fait un claquement
entree = ["-i", "-"] if pcm[:4] == b"RIFF" else ["-f", "s16le", "-ar", str(rate), "-ac", "1", "-i", "-"]
subprocess.run(["ffmpeg", "-y", "-v", "error", *entree, "-af", "afade=t=in:d=0.02,areverse,afade=t=in:d=0.05,areverse", o.sortie], input=pcm, check=True)
print(o.sortie)
