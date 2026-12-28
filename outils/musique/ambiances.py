#!/usr/bin/env python3
"""Trois ambiances musicales Gestorent, synthétisées ici (aucun échantillon, aucun droit tiers).
  flash      A « Flash Moderne & Léger » : marimba et pluck, ~110 BPM, un accent à chaque changement d'écran (Reels sans voix)
  serenite   B « Sérénité & Clarté »     : Rhodes et piano feutré, 90 BPM (vidéos avec voix off)
  confiance  C « Confiance & Efficacité »: arpège doux et basse ronde, 100 BPM (QR-factures, camt.053, relevé fiscal)
Chaque ambiance a 4 variantes (0 à 3 : autre tonalité, autres accords) pour ne pas répéter la même boucle.

Usage :
  ambiances.py creer <ambiance> <duree_s> <sortie.wav> [--coupes 0,2,4,6] [--variante 0]
  ambiances.py mixer <ambiance> <voix.mp3|wav|mp4> <duree_s> <sortie.wav> [--retard 0.3] [--coupes …] [--variante 0]
  ambiances.py remplacer <video.mp4> <ambiance> <sortie.mp4> [--voix] [--coupes …] [--variante 0]
     remplace le son d'une vidéo ; --voix garde son audio actuel (voix seule) et met la musique dessous."""
import argparse, os, re, subprocess, tempfile, wave, zlib
import numpy as np

SR = 48000
AMBIANCES = ("flash", "serenite", "confiance")
FONDUS = {"flash": (0.08, 1.0), "serenite": (1.2, 2.0), "confiance": (0.5, 1.5)}  # entrée, sortie (s)
NIVEAU = -16.0          # LUFS, musique seule comme voix
SOUS_VOIX = -22.0       # dB sous la voix pendant qu'elle parle
PAUSE = -16.5           # dB sous la voix dans une pause courte (≈ 15 % de son volume)
SANS_VOIX = -9.0        # dB sous la voix quand elle se tait plus de 1 s (carte de fin)

# ---------- outils ----------
def mf(m): return 440 * 2 ** ((m - 69) / 12)
def T(d): return np.arange(int(d * SR)) / SR
def filtre(x, bas=None, haut=None, ordre=2):
    """Passe-haut `bas` et passe-bas `haut` (Hz), par FFT, avec marge contre le repli."""
    n = len(x) + 4096; X = np.fft.rfft(x, n); f = np.fft.rfftfreq(n, 1 / SR)
    if haut: X = X / np.sqrt(1 + (f / haut) ** (2 * ordre))
    if bas: X = X * np.sqrt((f / bas) ** (2 * ordre) / (1 + (f / bas) ** (2 * ordre)))
    return np.fft.irfft(X, n)[:len(x)]
def attaque(x, d):
    k = min(len(x), max(2, int(d * SR))); x[:k] *= 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, k)); return x
def finir(x, d=0.03):
    k = min(len(x), int(d * SR)); x[-k:] *= np.linspace(1, 0, k); return x

class Piste:
    """Bus stéréo : son direct + envoi vers une réverbération courte."""
    def __init__(s, total, graine):
        s.n = int(total * SR); s.sec = np.zeros((2, s.n)); s.env = np.zeros((2, s.n)); s.rng = np.random.default_rng(graine)
    def add(s, x, t, g=1.0, pan=0.0, rev=0.2):
        i = int(round(t * SR)); j = min(s.n, i + len(x))
        if i < 0 or j <= i: return
        for c, k in ((0, np.cos((pan + 1) * np.pi / 4)), (1, np.sin((pan + 1) * np.pi / 4))):
            s.sec[c, i:j] += g * k * x[:j - i]; s.env[c, i:j] += g * k * rev * x[:j - i]
    def rendu(s, queue=1.4, clair=5000):
        t = T(queue); m = s.n + len(t); o = s.sec.copy()
        for c in range(2):
            ri = filtre(s.rng.standard_normal(len(t)) * np.exp(-t * 6.9 / queue), 180, clair); attaque(ri, 0.012); ri /= np.sqrt(np.sum(ri ** 2))
            o[c] += np.fft.irfft(np.fft.rfft(s.env[c], m) * np.fft.rfft(ri, m), m)[:s.n]
        return o

# ---------- instruments ----------
def marimba(f, d=0.9):
    t = T(d); x = np.sin(2 * np.pi * f * t) * np.exp(-t * 6) + 0.22 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 22)
    if f * 9.2 < 14000: x += 0.06 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t * 55)
    return finir(attaque(x, 0.002))
def pluck(f, d=0.8, brillance=1.0):
    t = T(d); x = np.zeros(len(t))
    for h in range(1, 9):
        if f * h < 12000: x += brillance ** (h - 1) / h ** 1.3 * np.sin(2 * np.pi * f * h * t + h) * np.exp(-t * (4 + 3.2 * h))
    return finir(attaque(x, 0.004))
def rhodes(f, d=3.0):
    t = T(d); lame = 0.8 * np.exp(-t * 7) * np.sin(2 * np.pi * f * 7 * t) * min(1, 300 / f)
    x = np.sin(2 * np.pi * f * t + 0.35 * np.exp(-t * 1.6) * np.sin(2 * np.pi * f * t) + lame) * np.exp(-t * 0.9)
    return finir(attaque(x * (1 + 0.08 * np.sin(2 * np.pi * 4.2 * t)), 0.012), 0.25)
def piano_feutre(f, d=2.2):
    t = T(d); x = np.zeros(len(t))
    for h, g in enumerate((1, 0.32, 0.12, 0.05), 1): x += g * np.sin(2 * np.pi * f * h * (1 + 0.0003 * h * h) * t) * np.exp(-t * (1.6 + 1.3 * h))
    return finir(attaque(x, 0.014), 0.2)
def nappe(fs, d):
    t = T(d); x = np.zeros(len(t))
    for f in fs:
        for det in (-0.0025, 0.0025):
            for h in (1, 2, 3): x += np.sin(2 * np.pi * f * h * (1 + det) * t + f + h * det * 900) / h ** 2.2
    k = int(min(0.7, d / 3) * SR); e = np.ones(len(t)); r = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, k)); e[:k] = r; e[-k:] = r[::-1]
    return x * e / len(fs)
def basse(f, d):
    t = T(d); x = np.sin(2 * np.pi * f * t) + 0.28 * np.sin(4 * np.pi * f * t) + 0.08 * np.sin(6 * np.pi * f * t)
    return finir(attaque(x * np.exp(-t * 1.8), 0.012), 0.06)
def pouls(f0=52, saut=45, dec=13):
    t = T(0.4); return finir(attaque(np.sin(2 * np.pi * np.cumsum(f0 + saut * np.exp(-t * 35)) / SR) * np.exp(-t * dec), 0.004))
def grain(rng, d=0.06, bas=5000, haut=11000):
    n = int(d * SR); x = filtre(rng.standard_normal(n), bas, haut); return x / np.max(np.abs(x)) * np.sin(np.linspace(0, np.pi, n)) ** 2
def bois(f=900):
    t = T(0.09); return finir(attaque(np.sin(2 * np.pi * f * t) * np.exp(-t * 60) + 0.4 * np.sin(2 * np.pi * f * 2.4 * t) * np.exp(-t * 90), 0.001), 0.01)
def cloche(f, d=1.6):
    t = T(d); return finir(attaque((np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 4)) * np.exp(-t * 3), 0.003), 0.1)
def souffle(rng, d=0.3):
    n = int(d * SR); x = filtre(rng.standard_normal(n), 900, 4500); return finir(x / np.max(np.abs(x)) * np.linspace(0, 1, n) ** 2.5, 0.02)

# ---------- accords (la dernière mesure revient toujours sur la tonique) ----------
MAJ9, MIN9, SIX = (0, 4, 7, 11, 14), (0, 3, 7, 10, 14), (0, 4, 7, 9, 14)
SUITES = [[(0, MAJ9), (9, MIN9), (5, MAJ9), (7, SIX)], [(0, MAJ9), (5, MAJ9), (2, MIN9), (7, SIX)],
          [(0, SIX), (4, MIN9), (5, MAJ9), (7, SIX)], [(0, MAJ9), (7, SIX), (9, MIN9), (5, MAJ9)]]
TONS = {"flash": (62, 60, 64, 57), "serenite": (60, 58, 62, 57), "confiance": (55, 57, 53, 58)}
def placer(notes, bas, haut):
    """Replie chaque note entre `bas` et `haut` : accords serrés, sans sauts."""
    o = set()
    for m in notes:
        while m < bas: m += 12
        while m > haut: m -= 12
        o.add(m)
    return sorted(o)

def tempo_flash(segs):
    """Tempo constant de 102 à 118 BPM dont les croches tombent au plus près des coupes (110 à égalité)."""
    def cout(b): c = 30 / b; return sum(abs(d / c - round(d / c)) for d in segs) / len(segs) + abs(b - 110) / 60
    return min(np.arange(102, 118.01, 0.25), key=cout)

def flash(total, coupes, v):
    p = Piste(total, 11 + v); ton = TONS["flash"][v]; suite = SUITES[v]
    coupes = coupes if len(coupes) > 1 else [x for x in np.arange(0, total - 1.0, 2.0)]
    bornes = list(coupes) + [total]; segs = np.diff(bornes)
    pas_ref = 15 / tempo_flash(segs[:-1] if len(segs) > 1 else segs)
    for k, (t0, d) in enumerate(zip(bornes, segs)):
        dernier = k == len(segs) - 1; deg, ch = suite[0] if dernier else suite[k % 4]
        # la grille repart à la coupe ; nombre pair de doubles croches, étirées de quelques % pour tomber juste
        n = max(2, 2 * round(d / pas_ref / 2)); pas = pas_ref if dernier else d / n
        notes = placer([ton + deg + i for i in ch], 62, 81); fond = placer([ton + deg], 38, 49)[0]
        for i, m in enumerate(notes):
            p.add(marimba(mf(m), 1.2), t0 + i * 0.002, 0.23, (i - 2) * 0.25, 0.35); p.add(cloche(mf(m + 12)), t0, 0.035, (2 - i) * 0.3, 0.6)
        p.add(basse(mf(fond), min(d, 1.1)), t0, 0.26, 0, 0.05); p.add(pouls(), t0, 0.32, 0, 0.05); p.add(bois(), t0, 0.12, 0.15, 0.3)
        if k: p.add(souffle(p.rng), t0 - 0.3, 0.05, 0, 0.3)
        ordre = [0, 2, 4, 1, 3, 2, 4, 3] if v % 2 == 0 else [0, 3, 1, 4, 2, 3, 1, 2]; j = 0
        for i in range(1, n if not dernier else int(d / pas)):
            t = t0 + i * pas; vie = 1 - 0.4 * max(0, (t - (total - 1.8)) / 1.8) if dernier else 1
            if i % 3 == 0:
                j += 1; m = notes[ordre[j % 8] % len(notes)]; p.add(marimba(mf(m)), t, 0.27 * vie, 0.35 * (-1) ** j, 0.3)
                if j % 2: p.add(pluck(mf(m + 12), 0.5, 0.8), t, 0.09 * vie, -0.4 * (-1) ** j, 0.4)
            if i % 8 == 0 and i < n - 2: p.add(pouls(), t, 0.20 * vie, 0, 0.03)
            if i % 8 == 4 and i < n: p.add(bois(1150), t, 0.07 * vie, -0.2, 0.35)
            p.add(grain(p.rng), t, (0.040 if i % 4 == 2 else 0.018) * vie, 0.3, 0.05)
    return p.rendu(1.1, 6500)

def mesures(total, bpm):
    """Début de chaque mesure ; la dernière (tonique) laisse au moins 2,5 s pour s'éteindre."""
    m = 240 / bpm; n = max(1, int((total - 2.5) // m) + 1); return m, [i * m for i in range(n)]

def serenite(total, coupes, v):
    p = Piste(total, 21 + v); ton = TONS["serenite"][v]; suite = SUITES[v]; m, deb = mesures(total, 90); b = m / 4
    for k, t0 in enumerate(deb):
        dernier = k == len(deb) - 1; deg, ch = suite[0] if dernier else suite[k % 4]; d = total - t0 if dernier else m
        notes = placer([ton + deg + i for i in ch], 60, 77); fond = placer([ton + deg], 41, 52)[0]
        for i, x in enumerate(notes): p.add(rhodes(mf(x), min(d + 0.6, 4.5)), t0 + 0.014 * i, 0.15, (i - 2) * 0.22, 0.4)
        p.add(basse(mf(fond), min(d, 2.4)), t0, 0.10, 0, 0.1); p.add(nappe([mf(x) for x in notes[:4]], d + 0.7), t0, 0.05, 0, 0.4)
        for i, s in ((1.5, 2), (2.5, 4), (3.5, 3)) if k % 2 == 0 else ((2, 3), (3, 1)):
            if t0 + i * b < total - 1.5: p.add(piano_feutre(mf(notes[s % len(notes)] + 12)), t0 + i * b, 0.13, 0.3 if s % 2 else -0.3, 0.55)
        for i in range(4):
            if t0 + i * b < total - 1.2: p.add(pouls(55, 20, 16), t0 + i * b, 0.09 if i % 2 == 0 else 0.05, 0, 0.1)
    return p.rendu(2.2, 3500)

def confiance(total, coupes, v):
    p = Piste(total, 31 + v); ton = TONS["confiance"][v]; suite = SUITES[v]; m, deb = mesures(total, 100); st = m / 16
    for k, t0 in enumerate(deb):
        dernier = k == len(deb) - 1; deg, ch = suite[0] if dernier else suite[k % 4]; d = total - t0 if dernier else m
        notes = placer([ton + deg + i for i in ch], 64, 81); fond = placer([ton + deg], 38, 49)[0]
        p.add(nappe([mf(x) for x in notes[:4]], d + 0.6), t0, 0.05, 0, 0.35)
        for i, g, l in ((0, 0.17, 5), (6, 0.10, 2), (8, 0.14, 5), (14, 0.09, 2)):
            if t0 + i * st < total - 1.0 and not (dernier and i): p.add(basse(mf(fond), l * st), t0 + i * st, g, 0, 0.03)
        ordre = [0, 2, 3, 4, 2, 3, 1, 2] if v % 2 == 0 else [0, 1, 2, 4, 3, 2, 1, 3]
        for i in range(0, min(16, int((total - t0) / st)) if not dernier else 9):
            if i % 2 and (i + k) % 4 != 3: continue
            p.add(pluck(mf(notes[ordre[(i // 2 + k) % 8] % len(notes)]), 0.7, 0.75), t0 + i * st, (0.24 if i % 4 == 0 else 0.17) * (1 - 0.06 * i if dernier else 1), 0.4 * np.sin(i * 0.9), 0.4)
        if dernier:
            for i, x in enumerate(notes): p.add(rhodes(mf(x), 3.0), t0 + 0.012 * i, 0.07, (i - 2) * 0.2, 0.5)
            p.add(pouls(), t0, 0.22); continue
        for i in (0, 8): p.add(pouls(), t0 + i * st, 0.16, 0, 0.03)
        for i in (4, 12): p.add(bois(1000), t0 + i * st, 0.06, 0.1, 0.4)
        for i in range(2, 16, 4): p.add(grain(p.rng, 0.05), t0 + i * st, 0.028, -0.25, 0.1)
    for c in coupes[1:]:  # repère discret aux changements d'écran, accordé à l'harmonie du moment
        k = max(i for i, t0 in enumerate(deb) if t0 <= c + 1e-6); deg, ch = suite[0] if k == len(deb) - 1 else suite[k % 4]
        for x in placer([ton + deg + i for i in ch[:3]], 72, 84): p.add(cloche(mf(x)), c, 0.035, 0, 0.6)
    return p.rendu(1.5, 5500)

# ---------- niveaux ----------
def ecrire(a, f):
    a = np.atleast_2d(a); d = np.random.default_rng(0).uniform(-0.5, 0.5, a.shape) / 32768
    with wave.open(f, "wb") as w:
        w.setnchannels(len(a)); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(a + d, -1, 1) * 32767).astype("<i2").T.tobytes())
def lire(f):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], check=True, capture_output=True).stdout
    return np.frombuffer(r, "<f4").astype(float)
def lufs(a):
    """Volume perçu intégré (EBU R128), mesuré par ffmpeg."""
    a = np.atleast_2d(a).astype("<f4")
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(SR), "-ac", str(len(a)), "-i", "-", "-af", "ebur128", "-f", "null", "-"],
                       input=a.T.tobytes(), capture_output=True).stderr.decode()
    return float(re.findall(r"I:\s+(-?[\d.]+|-inf) LUFS", r)[-1])
def db(x): return 10 ** (x / 20)
def limiter(a, plafond=db(-2.0)):
    """Écrête en douceur : le gain baisse 5 ms avant la crête et remonte sans à-coup."""
    bloc = 48; n = a.shape[1]; m = int(np.ceil(n / bloc)); c = np.max(np.abs(np.pad(a, ((0, 0), (0, m * bloc - n)))), axis=0).reshape(m, bloc).max(1)
    g = np.minimum(1, plafond / np.maximum(c, 1e-9)); g = np.array([g[max(0, i - 6):i + 7].min() for i in range(m)]); g = np.convolve(np.pad(g, 5, "edge"), np.ones(11) / 11, "valid")
    return a * np.interp(np.arange(n), np.arange(m) * bloc + bloc / 2, g)

def creer(ambiance, total, coupes=(0,), variante=0):
    """Musique stéréo finie : fondus compris, à −16 LUFS, crêtes sous −2 dBFS."""
    a = {"flash": flash, "serenite": serenite, "confiance": confiance}[ambiance](total, [float(c) for c in coupes], variante % 4)
    a = np.stack([filtre(c, 30, 15000) for c in a]); n = a.shape[1]; e, s = FONDUS[ambiance]; e, s = int(e * SR), int(min(s, total / 3) * SR)
    f = np.ones(n); f[:e] = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, e)); f[-s:] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, s)); a = a * f
    for _ in range(3): a = limiter(a * db(NIVEAU - lufs(a)))
    return a

def courbe_voix(voix, niveau):
    """Gain (dB par rapport à la voix) de la musique, image par image de 10 ms."""
    h = SR // 100; m = len(voix) // h; r = 20 * np.log10(np.sqrt(np.mean(voix[:m * h].reshape(m, h) ** 2, axis=1)) + 1e-9)
    parle = r > niveau - 22; idx = np.flatnonzero(parle); cible = np.full(m, SANS_VOIX)
    if len(idx):
        for x, y in zip(idx, list(idx[1:]) + [None]):
            cible[max(0, x - 15):x + 12] = SOUS_VOIX                     # baisse 0,15 s avant chaque mot
            if y and 1 < y - x <= 100:
                trou = slice(x + 12, max(x + 12, y - 15)); cible[trou] = SOUS_VOIX if y - x < 40 else PAUSE
    g = np.empty(m); v = cible[0]
    for i in range(m): v += (cible[i] - v) * (0.25 if cible[i] < v else 0.035); g[i] = v  # descente ~40 ms, remontée ~0,3 s
    return np.interp(np.arange(len(voix)), np.arange(m) * h + h / 2, g), parle

def mixer(ambiance, f_voix, total, coupes=(0,), variante=0, retard=0.0, max_voix=None):
    """Voix à −16 LUFS au centre, musique dessous, baissée automatiquement."""
    v = lire(f_voix); v = v[:int(max_voix * SR)] if max_voix else v; n = int(total * SR); x = np.zeros(n); i = int(retard * SR)
    m = min(n - i, len(v)); x[i:i + m] = v[:m]; x = x * db(NIVEAU - lufs(np.stack([x, x])))
    g, _ = courbe_voix(x, NIVEAU); mus = creer(ambiance, total, coupes, variante)[:, :n]
    return limiter(np.stack([x, x]) + mus * db(g))

def variante_de(objet):
    """Variante stable tirée du contenu : deux vidéos différentes n'ont en général pas la même."""
    return zlib.crc32(repr(objet).encode()) % 4

def poser(muet, a, sortie):
    """Pose le son `a` sur une vidéo, image recopiée sans réencodage."""
    with tempfile.TemporaryDirectory() as t:
        ecrire(a, f"{t}/a.wav")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", muet, "-i", f"{t}/a.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-movflags", "+faststart", sortie], check=True)

if __name__ == "__main__":
    P = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); S = P.add_subparsers(dest="cmd", required=True)
    c = S.add_parser("creer"); c.add_argument("ambiance", choices=AMBIANCES); c.add_argument("duree", type=float); c.add_argument("sortie")
    x = S.add_parser("mixer"); x.add_argument("ambiance", choices=AMBIANCES); x.add_argument("voix"); x.add_argument("duree", type=float); x.add_argument("sortie"); x.add_argument("--retard", type=float, default=0.0)
    r = S.add_parser("remplacer"); r.add_argument("video"); r.add_argument("ambiance", choices=AMBIANCES); r.add_argument("sortie"); r.add_argument("--voix", action="store_true")
    for q in (c, x, r): q.add_argument("--coupes", default="0"); q.add_argument("--variante", type=int, default=0)
    o = P.parse_args(); cp = [float(k) for k in o.coupes.split(",")]
    if o.cmd == "creer": ecrire(creer(o.ambiance, o.duree, cp, o.variante), o.sortie)
    elif o.cmd == "mixer": ecrire(mixer(o.ambiance, o.voix, o.duree, cp, o.variante, o.retard), o.sortie)
    else:
        if os.path.exists(o.sortie) and os.path.samefile(o.video, o.sortie): P.error("la sortie doit être un autre fichier que l'original")
        d = float(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=duration", "-of", "csv=p=0", o.video]).decode().strip().strip(","))
        poser(o.video, mixer(o.ambiance, o.video, d, cp, o.variante) if o.voix else creer(o.ambiance, d, cp, o.variante), o.sortie)
    print(o.sortie)
