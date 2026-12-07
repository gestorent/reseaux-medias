#!/usr/bin/env python3
"""Génère les plans d'une histoire Gestorent avec Gemini Omni Flash (API Interactions) et le portrait de référence.
GEMINI_API_KEY lue dans l'environnement ou dans --env (jamais affichée).
  omni.py portrait --env F --prompt "..." --sortie ref.png
  omni.py plans --env F --histoire histoire.json --dossier sortie/ [--ids p1,p3]"""
import argparse, base64, json, os, sys, time, urllib.request, urllib.error
BASE = "https://generativelanguage.googleapis.com/v1beta"
MODELE_VIDEO = "gemini-omni-1.2-flash"
MODELE_IMAGE = "gemini-3.1-flash-image"

def cle(env):
    k = os.environ.get("GEMINI_API_KEY")
    if not k and env:
        for l in open(env, encoding="utf-8"):
            if l.startswith("GEMINI_API_KEY="): k = l.split("=", 1)[1].strip()
    if not k: sys.exit("GEMINI_API_KEY absente.")
    return k

def http(k, url, corps=None, brut=False, timeout=900):
    url = url if url.startswith("http") else f"{BASE}/{url}"
    req = urllib.request.Request(url, data=json.dumps(corps).encode() if corps is not None else None,
                                 headers={"x-goog-api-key": k, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            d = r.read(); return d if brut else json.loads(d)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code} : {e.read().decode()[:700]}")

def portrait(k, prompt, sortie):
    d = http(k, f"models/{MODELE_IMAGE}:generateContent",
             {"contents": [{"parts": [{"text": prompt}]}],
              "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": "9:16"}}})
    for p in d["candidates"][0]["content"]["parts"]:
        if "inlineData" in p:
            open(sortie, "wb").write(base64.b64decode(p["inlineData"]["data"])); print("portrait ->", sortie); return
    sys.exit("Aucune image : " + json.dumps(d)[:400])

def video_de(k, d, f):
    for s in d.get("steps", []):
        for c in s.get("content", []) or []:
            if c.get("type") == "video":
                if c.get("data"):
                    open(f, "wb").write(base64.b64decode(c["data"])); return True
                uri = c.get("uri") or c.get("file_uri")
                if uri:
                    for _ in range(60):
                        try:
                            data = http(k, uri + ("&" if "?" in uri else "?") + "alt=media", brut=True)
                            if data[:8].find(b"ftyp") >= 0 or len(data) > 100000:
                                open(f, "wb").write(data); return True
                        except RuntimeError as e:
                            print("  attente fichier…", str(e)[:120])
                        time.sleep(5)
    return False

def plans(k, fhist, dossier, ids):
    h = json.load(open(fhist, encoding="utf-8")); os.makedirs(dossier, exist_ok=True)
    base_dir = os.path.dirname(os.path.abspath(fhist))
    refs = []
    for r in h.get("references", []):
        refs.append({"type": "image", "mime_type": "image/png",
                     "data": base64.b64encode(open(os.path.join(base_dir, r), "rb").read()).decode()})
    total = 0
    for p in h["plans"]:
        if ids and p["id"] not in ids: continue
        entree = (refs if p.get("avec_reference", True) else []) + [{"type": "text", "text": p["prompt"]}]
        corps = {"model": MODELE_VIDEO, "input": entree,
                 "response_format": {"type": "video", "aspect_ratio": "9:16", "resolution": p.get("resolution", "1080p"),
                                     "duration": f"{p.get('duree', 6)}s", "delivery": "uri"}}
        t0 = time.time()
        try:
            d = http(k, "interactions", corps)
        except RuntimeError as e:
            print(p["id"], "ÉCHEC", e); continue
        f = os.path.join(dossier, f"{p['id']}.mp4")
        if video_de(k, d, f):
            total += p.get("duree", 6); print(p["id"], f"OK -> {f} ({int(time.time()-t0)} s)")
        else:
            print(p["id"], "AUCUNE VIDÉO :", json.dumps({kk: d.get(kk) for kk in ("status", "id")}),
                  json.dumps(d)[:600])
    print("Secondes générées :", total)

a = argparse.ArgumentParser()
a.add_argument("action"); a.add_argument("--env"); a.add_argument("--prompt"); a.add_argument("--sortie")
a.add_argument("--histoire"); a.add_argument("--dossier"); a.add_argument("--ids")
o = a.parse_args(); k = cle(o.env)
if o.action == "portrait": portrait(k, o.prompt, o.sortie)
else: plans(k, o.histoire, o.dossier, set(o.ids.split(",")) if o.ids else None)
