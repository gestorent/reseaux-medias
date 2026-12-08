#!/bin/bash
# Test de regénération complète depuis le seul dossier des réseaux (aucun recours au dépôt de l'app).
# Produit dans RESEAUX/essais/autonomie-<date>/ : voix Azure FR+DE, voix Gemini, portrait IA,
# une histoire remontée avec des voix neuves, un Reel, une présentation style H « baux ».
# Coût : quelques centimes (voix et une image). Aucun plan vidéo IA n'est regénéré (pour ça : outils/lancer.sh omni plans …).
# Usage : outils/verifier.sh [dossier-histoire]   (par défaut la dernière histoire de RESEAUX/histoires avec plans/)
set -euo pipefail
OUTILS="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; L="$OUTILS/lancer.sh"
export RESEAUX="${RESEAUX:-$(cd "$OUTILS/../.." && pwd)}"; export CAPTURES="${CAPTURES:-$RESEAUX/captures}"
PY="$RESEAUX/.venv/bin/python"
D="$RESEAUX/essais/autonomie-$(date +%Y%m%d-%H%M)"; mkdir -p "$D/voix-histoire" "$D/voix-h"
ok() { printf '✓ %s\n' "$*"; }
ko=0; rate() { printf '✗ %s\n' "$*"; ko=1; }
duree() { ffprobe -v error -show_entries format=duration -of csv=p=0 "$1" | cut -c1-5; }

echo "Bonjour, ici Gestorent, le logiciel suisse de gestion locative." > "$D/voix-fr.txt"
echo "Grüezi, hier ist Gestorent, die Schweizer Software für die Mietverwaltung." > "$D/voix-de.txt"
"$L" voix "$D/voix-fr.txt" "$D/voix-fr.mp3" >/dev/null && ok "Voix Azure FR ($(duree "$D/voix-fr.mp3") s)" || rate "Voix Azure FR"
"$L" voix "$D/voix-de.txt" "$D/voix-de.mp3" --langue de >/dev/null && ok "Voix Azure DE ($(duree "$D/voix-de.mp3") s)" || rate "Voix Azure DE"
"$L" tts --voix Charon --sortie "$D/voix-gemini.wav" --texte "Vos loyers rentrent, vos décomptes sortent." >/dev/null && ok "Voix Gemini Charon ($(duree "$D/voix-gemini.wav") s)" || rate "Voix Gemini Charon"
"$L" omni portrait --prompt "Photorealistic vertical portrait of a fictional Swiss man about 55 years old, natural light, friendly, in a bright apartment, no text." --sortie "$D/portrait.png" >/dev/null && ok "Portrait IA Gemini" || rate "Portrait IA Gemini"

H="${1:-$(ls -d "$RESEAUX"/histoires/*/ 2>/dev/null | while read -r d; do [ -f "$d/histoire.json" ] && [ -d "$d/plans" ] && echo "$d"; done | tail -1)}"
H="${H%/}"
"$PY" - "$H/histoire.json" "$D/voix-histoire" <<'PY'
import json, sys
h = json.load(open(sys.argv[1], encoding="utf-8"))
for p in h["plans"]:
    if p.get("voix", {}).get("fr"): open(f"{sys.argv[2]}/{p['id']}-fr.txt", "w").write(p["voix"]["fr"])
open(f"{sys.argv[2]}/fin-fr.txt", "w").write(h["fin"]["voix"]["fr"])
PY
for t in "$D"/voix-histoire/*.txt; do "$L" voix "$t" "${t%.txt}.mp3" >/dev/null; done
"$L" histoire "$H/histoire.json" fr "$H/plans" "$D/voix-histoire" "$CAPTURES" "$D/histoire-fr.mp4" >/dev/null && ok "Histoire $(basename "$H") remontée ($(duree "$D/histoire-fr.mp4") s)" || rate "Histoire"

"$L" reel "$OUTILS/../medias/2026-12-10/reel/reel.json" fr "$CAPTURES" "$D/reel-fr.mp4" >/dev/null && ok "Reel ($(duree "$D/reel-fr.mp4") s)" || rate "Reel"

"$PY" - "$OUTILS/styles/presentation.py" "$D/voix-h" <<'PY'
import ast, re, sys
src = open(sys.argv[1], encoding="utf-8").read()
progs = ast.literal_eval(re.search(r"PROGRAMMES = (\{.*?\]\})", src, re.S).group(1))
for i, (_, phrase) in enumerate(progs["baux"]): open(f"{sys.argv[2]}/v{i + 1}.txt", "w").write(phrase)
PY
for t in "$D"/voix-h/v*.txt; do "$L" tts --voix Charon --sortie "${t%.txt}.wav" --texte "$(cat "$t")" >/dev/null; done
"$L" presentation "$D/voix-h" "$D/presentation-baux-fr.mp4" baux >/dev/null && ok "Présentation style H « baux » ($(duree "$D/presentation-baux-fr.mp4") s)" || rate "Présentation style H « baux »"
echo "Résultats : $D"
exit $ko
