#!/usr/bin/env bash
# Monte une vidéo 9:16 à partir de 5 diapos (v-<langue>-0..4.png) et d'une voix MP3,
# en calant la durée des diapos sur la voix. Usage : montage-video.sh <langue> <voix.mp3> <sortie.mp4> [serenite|confiance]
# 4e argument facultatif : ambiance musicale posée sous la voix (outils/musique/ambiances.py).
set -euo pipefail
l="$1"; a="$2"; out="$3"
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$a")
T=$(python3 -c "print(round($D+1.2,2))")
read d0 d1 d2 d3 d4 <<<"$(python3 -c "
T=$T;x=0.5
d=[T*0.20+x,T*0.17+x,T*0.17+x,T*0.17+x]
print(*[round(v,2) for v in d],round(T-sum(v-x for v in d),2))")"
o1=$(python3 -c "print(round($d0-0.5,2))"); o2=$(python3 -c "print(round($d0+$d1-1.0,2))")
o3=$(python3 -c "print(round($d0+$d1+$d2-1.5,2))"); o4=$(python3 -c "print(round($d0+$d1+$d2+$d3-2.0,2))")
ffmpeg -y -loglevel error -loop 1 -t $d0 -i v-$l-0.png -loop 1 -t $d1 -i v-$l-1.png -loop 1 -t $d2 -i v-$l-2.png \
  -loop 1 -t $d3 -i v-$l-3.png -loop 1 -t $d4 -i v-$l-4.png -i "$a" -filter_complex \
  "[0][1]xfade=transition=slideleft:duration=0.5:offset=$o1[a];[a][2]xfade=transition=slideleft:duration=0.5:offset=$o2[b];[b][3]xfade=transition=slideleft:duration=0.5:offset=$o3[c];[c][4]xfade=transition=fade:duration=0.5:offset=$o4,format=yuv420p,fps=30[v];[5]adelay=300|300,apad,loudnorm=I=-16:TP=-1.5[au]" \
  -map "[v]" -map "[au]" -t $T -c:v libx264 -preset veryfast -crf 18 -c:a aac -b:a 160k -movflags +faststart "$out"
if [ -n "${4:-}" ]; then
  ici="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; v=$(( $(printf '%s' "$D" | cksum | cut -d' ' -f1) % 4 ))
  "${PY:-python3}" "$ici/musique/ambiances.py" remplacer "$out" "$4" "${out%.mp4}-musique.mp4" --voix --variante "$v"
  mv "${out%.mp4}-musique.mp4" "$out"
fi
