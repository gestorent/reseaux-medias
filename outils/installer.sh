#!/bin/bash
# Prépare le dossier des réseaux sur le Mac : Python isolé (.venv) avec Pillow et numpy.
# ffmpeg, node et python3 viennent de Homebrew / nvm (déjà installés sur le Mac de Gestorent).
# N'affiche ni ne lit aucune clé.
set -euo pipefail
OUTILS="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RESEAUX="${RESEAUX:-$(cd "$OUTILS/../.." && pwd)}"
for x in python3 node ffmpeg ffprobe; do command -v "$x" >/dev/null || { echo "Manque : $x" >&2; exit 1; }; done
[ -d "$RESEAUX/.venv" ] || python3 -m venv "$RESEAUX/.venv"
"$RESEAUX/.venv/bin/python" -m pip install -q --upgrade pip
"$RESEAUX/.venv/bin/python" -m pip install -q pillow numpy
"$RESEAUX/.venv/bin/python" -c "import PIL, numpy; print('Python prêt : Pillow', PIL.__version__, '· numpy', numpy.__version__)"
if [ -f "$RESEAUX/.env" ]; then
  chmod 600 "$RESEAUX/.env"
  for k in AZURE_SPEECH_KEY AZURE_SPEECH_REGION GEMINI_API_KEY; do
    grep -q "^$k=." "$RESEAUX/.env" && echo "Clé présente : $k" || echo "Clé ABSENTE : $k"
  done
else
  echo "Pas de $RESEAUX/.env : le créer (voir outils/LISEZMOI.md)."
fi
