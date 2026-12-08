#!/usr/bin/env python3
"""Monte une histoire Gestorent 9:16 (≈25 s) dans une langue.
Usage : montage-histoire.py <histoire.json> <langue fr|de> <dossier-plans> <dossier-voix> <dossier-captures> <sortie.mp4>
- dossier-plans  : <id-plan>.mp4 générés par omni.py (mêmes plans pour FR et DE)
- dossier-voix   : <id-plan>-<langue>.mp3 et fin-<langue>.mp3 (voix Vivienne, une par plan)
- dossier-captures : captures du compte démo (ex. dashboard-de.png), 2400×1260
Chaque voix démarre 0,3 s après le début de son plan ; le plan dure au moins sa voix + 0,4 s."""
import json, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter
h = json.load(open(sys.argv[1], encoding="utf-8")); L = sys.argv[2]
DP, DV, DC, OUT = sys.argv[3:7]
ICI = os.path.dirname(os.path.abspath(__file__)); TMP = tempfile.mkdtemp()
F = os.path.join(ICI, "..", "polices", "Inter-%s.otf")
def font(w, s): return ImageFont.truetype(F % w, s)
CHOCO, CREME, TERRA = (61,36,16), (241,232,219), (196,106,58)
def duree(f): return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]).decode())
def arrondi(im, r):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0,0,*im.size), r, fill=255)
    o = Image.new("RGBA", im.size); o.paste(im, (0,0), m); return o
def ombre(im, r, pad=30):
    o = Image.new("RGBA", (im.size[0]+2*pad, im.size[1]+2*pad)); sh = arrondi(Image.new("RGBA", im.size, (0,0,0,100)), r)
    o.paste(sh, (pad, pad+12), sh); o = o.filter(ImageFilter.GaussianBlur(14)); o.paste(im, (pad, pad), im); return o
def carte_capture(nom, sortie):
    c = arrondi(Image.open(os.path.join(DC, nom)).convert("RGBA").resize((960,504)), 28); ombre(c, 28).save(sortie)
def notif(titre, ligne, sortie):
    W, H = 960, 230; im = Image.new("RGBA", (W,H), (255,255,255,242)); d = ImageDraw.Draw(im)
    ic = arrondi(Image.open(os.path.join(ICI,"icone.png")).convert("RGBA").resize((96,96)), 22); im.paste(ic, (32,34), ic)
    d.text((150,34), "GESTORENT · E-MAIL", font=font("SemiBold",28), fill=(110,100,92))
    d.text((W-200,34), {"fr":"maintenant","de":"jetzt"}[L], font=font("Regular",28), fill=(130,120,112))
    d.text((150,78), titre, font=font("Bold",40), fill=CHOCO)
    fl = font("Regular",30); mots = ligne.split(); l1 = ""
    while mots and d.textlength((l1 + " " + mots[0]).strip(), font=fl) <= W - 190: l1 = (l1 + " " + mots.pop(0)).strip()
    d.text((150,132), l1, font=fl, fill=(60,52,46)); d.text((150,170), " ".join(mots), font=fl, fill=(60,52,46))
    ombre(arrondi(im,44), 44).save(sortie)
def fin(sortie):
    W, H = 1080, 1920; im = Image.new("RGB", (W,H), CREME); d = ImageDraw.Draw(im)
    lg = Image.open(os.path.join(ICI,"logo.png")).convert("RGBA"); lg = lg.resize((640, int(640*lg.size[1]/lg.size[0]))); im.paste(lg, ((W-640)//2,700), lg)
    det = [x for x in h["fin"][L].get("detail","").split("|") if x]
    lignes = [(h["fin"][L]["titre"], font("Bold",64), 880, CHOCO)] + [(x, font("Regular",42), 975 + 56*i, CHOCO) for i, x in enumerate(det)]
    lignes += [(h["fin"][L]["lien"], font("Bold",56), 980 + (56*len(det) + 30 if det else 0), TERRA),
               ({"fr":"Scène fictive générée par IA","de":"Fiktive, KI-generierte Szene"}[L], font("Regular",34), 1760, (120,100,85))]
    for txt, f, y, c in lignes:
        d.text(((W-d.textlength(txt, font=f))/2, y), txt, font=f, fill=c)
    im.save(sortie)

# Durées : chaque plan dure max(durée générée, voix + 0,7 s) — on ralentit l'image si besoin
segs, t = [], 0.0
for p in h["plans"]:
    v = os.path.join(DV, f"{p['id']}-{L}.mp3"); dv = duree(v) if os.path.exists(v) else 0
    dp = duree(os.path.join(DP, f"{p['id']}.mp4")); d = max(dp, dv + 0.7)
    segs.append(dict(p=p, v=v if dv else None, dv=dv, dp=dp, d=d, t=t)); t += d
vf = os.path.join(DV, f"fin-{L}.mp3"); dfin = max(3.0, duree(vf) + 0.8); total = t + dfin
def ts(x): return f"0:{int(x//60):02d}:{x%60:05.2f}"
ev = [f"Dialogue: 0,{ts(0)},{ts(t)},Ia,,0,0,0,,{ {'fr':'Scène fictive · IA','de':'Fiktive Szene · KI'}[L] }"]
for s in segs:
    st = s["p"].get("sous_titres", {}).get(L)
    if st and s["v"]: ev.append(f"Dialogue: 0,{ts(s['t']+0.3)},{ts(s['t']+0.3+s['dv']+0.2)},Sub,,0,0,0,,{st.replace('|', chr(92)+'N')}")
open(f"{TMP}/s.ass","w",encoding="utf-8").write("""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Inter,60,&H00DBE8F1,&H00DBE8F1,&H00102A3D,&H64102A3D,-1,0,0,0,100,100,0,0,3,20,0,2,70,70,260,1
Style: Ia,Inter,32,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,0,0,3,10,0,9,40,40,60,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n")
fin(f"{TMP}/fin.png")
ins, f = [], []
for i, s in enumerate(segs):
    ralenti = s["d"] / s["dp"]
    ins += ["-i", os.path.join(DP, f"{s['p']['id']}.mp4")]
    f.append(f"[{i}:v]setpts={ralenti:.4f}*(PTS-STARTPTS),scale=1080:1920,fps=25,trim=0:{s['d']:.3f},setpts=PTS-STARTPTS,format=yuv420p[v{i}];"
             f"[{i}:a]atrim=0:{s['dp']:.3f},asetpts=PTS-STARTPTS,volume=0.22,apad,atrim=0:{s['d']:.3f}[a{i}]")
n = len(segs); ins += ["-loop","1","-t",f"{dfin:.2f}","-i",f"{TMP}/fin.png"]
f.append(f"[{n}:v]scale=1080:1920,fps=25,format=yuv420p,fade=t=in:st=0:d=0.4[v{n}];anullsrc=r=48000:cl=stereo,atrim=0:{dfin:.2f}[a{n}]")
f.append("".join(f"[v{i}][a{i}]" for i in range(n+1)) + f"concat=n={n+1}:v=1:a=1[vb][ab]")
k = n + 1; cur = "vb"
lg = Image.open(os.path.join(ICI,"logo.png")).convert("RGBA"); lg = lg.resize((420, int(420*lg.size[1]/lg.size[0])))
pas = Image.new("RGBA", (lg.size[0]+64, lg.size[1]+36), (255,255,255,0)); ImageDraw.Draw(pas).rounded_rectangle((0,0,pas.size[0]-1,pas.size[1]-1), radius=(lg.size[1]+36)//2, fill=(255,255,255,235))
pas.paste(lg, (32,18), lg); pas.save(f"{TMP}/logo-pastille.png")
ins += ["-loop","1","-framerate","25","-i",f"{TMP}/logo-pastille.png"]
f.append(f"[{k}:v]format=rgba[lg];[{cur}][lg]overlay=x=(W-w)/2:y=100:enable='lt(t,3)'[o{k}]"); cur = f"o{k}"; k += 1
for s in segs:
    inc = s["p"].get("incrustation")
    if not inc: continue
    a, b = s["t"] + 0.3, s["t"] + s["d"] - 0.2; img = f"{TMP}/inc-{s['p']['id']}.png"
    if inc["type"] == "capture": carte_capture(inc["capture"].replace("{langue}", L), img); y = "330"
    else: a = max(a, 3.1); notif(inc["titre"][L], inc["ligne"][L], img); y = f"if(lt(t,{a+0.3:.2f}),180-({a+0.3:.2f}-t)*800,180)"
    ins += ["-loop","1","-framerate","25","-i",img]
    f.append(f"[{k}:v]format=rgba[i{k}];[{cur}][i{k}]overlay=x=(W-w)/2:y='{y}':enable='between(t,{a:.2f},{b:.2f})'[o{k}]"); cur = f"o{k}"; k += 1
f.append(f"[{cur}]ass={TMP}/s.ass[v]")
voix = []
for s in segs + [dict(v=vf, t=t)]:
    if not s.get("v"): continue
    ins += ["-i", s["v"]]; ms = int((s["t"]+0.3)*1000)
    f.append(f"[{k}:a]adelay={ms}|{ms}[s{k}]"); voix.append(f"[s{k}]"); k += 1
f.append(f"[ab]{''.join(voix)}amix=inputs={len(voix)+1}:normalize=0,loudnorm=I=-16:TP=-1.5[a]")
subprocess.run(["ffmpeg","-y","-loglevel","error",*ins,"-filter_complex",";".join(f),"-map","[v]","-map","[a]","-t",f"{total:.2f}",
    "-c:v","libx264","-preset","medium","-crf","21","-c:a","aac","-b:a","160k","-ar","48000","-movflags","+faststart",OUT], check=True)
print(OUT, round(total,1), "s")
