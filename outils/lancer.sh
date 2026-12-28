#!/bin/bash
# Lance un outil des réseaux depuis le dossier des réseaux du Mac, sans dépendre du dépôt de l'app.
# Usage : outils/lancer.sh <outil> [arguments]
#   outil = voix | tts | omni | histoire | reel | musique | formats | presentation | essais | essais2
# Dossier attendu (RESEAUX, par défaut le dossier qui contient le clone reseaux-medias) :
#   RESEAUX/.env        clés (AZURE_SPEECH_KEY, AZURE_SPEECH_REGION, GEMINI_API_KEY), droits 600, jamais affichées
#   RESEAUX/.venv       Python avec Pillow et numpy (outils/installer.sh)
#   RESEAUX/captures    captures du compte démo, <écran>-<fr|de>.png
set -euo pipefail
OUTILS="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export RESEAUX="${RESEAUX:-$(cd "$OUTILS/../.." && pwd)}"
export CAPTURES="${CAPTURES:-$RESEAUX/captures}"
ENV="$RESEAUX/.env"
PY="$RESEAUX/.venv/bin/python"
[ -x "$PY" ] || PY="$(command -v python3)"
outil="${1:-}"; shift || true
case "$outil" in
  voix)         exec node --env-file="$ENV" "$OUTILS/voix/voix.mjs" "$@" ;;
  tts)          exec "$PY" "$OUTILS/styles/tts.py" --env "$ENV" "$@" ;;
  omni)         sub="$1"; shift; exec "$PY" "$OUTILS/histoires/omni.py" "$sub" --env "$ENV" "$@" ;;
  histoire)     exec "$PY" "$OUTILS/histoires/montage-histoire.py" "$@" ;;
  reel)         exec "$PY" "$OUTILS/reels/reel.py" "$@" ;;
  musique)      exec "$PY" "$OUTILS/musique/ambiances.py" "$@" ;;
  formats)      exec "$PY" "$OUTILS/styles/formats.py" "$@" ;;
  presentation) exec "$PY" "$OUTILS/styles/presentation.py" "$@" ;;
  essais)       exec "$PY" "$OUTILS/styles/essais.py" "$@" ;;
  essais2)      exec "$PY" "$OUTILS/styles/essais2.py" "$@" ;;
  *) echo "Usage : outils/lancer.sh <voix|tts|omni|histoire|reel|musique|formats|presentation|essais|essais2> [arguments]" >&2; exit 2 ;;
esac
