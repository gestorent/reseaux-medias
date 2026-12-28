# Outils de fabrication — autonomes sur le Mac

Tout tourne depuis le dossier des réseaux du Mac, `~/Documents/gestorent-nuit/reseaux`, sans le dépôt de l'application. Les clés vivent dans un `.env` propre à ce dossier, hors de tout dépôt, et ne sont jamais affichées.

## Le dossier

```
~/Documents/gestorent-nuit/reseaux/
  .env               clés : AZURE_SPEECH_KEY, AZURE_SPEECH_REGION, GEMINI_API_KEY (droits 600)
  .venv/             Python isolé avec Pillow et numpy (créé par outils/installer.sh)
  reseaux-medias/    clone de ce dépôt (git pull pour mettre les outils à jour)
  captures/          captures du compte démo : <écran>-fr.png, <écran>-de.png
  histoires/AAAA-MM-JJ/   histoire.json, ref.png, plans/ (plans vidéo IA)
  AAAA-MM-JJ/        travail du jour (textes, voix, montages)
  essais/            sorties de outils/verifier.sh
```

Pourquoi le Mac : les API Azure (voix Vivienne) et Google (Gemini) y répondent ; le Mac a déjà python3, node et ffmpeg (Homebrew, nvm). Les polices (Inter, Instrument Serif, DejaVu) sont dans `outils/polices/`, rien à installer.

## Mise en place (une fois)

```
cd ~/Documents/gestorent-nuit/reseaux
git clone https://github.com/gestorent/reseaux-medias.git
reseaux-medias/outils/installer.sh
```

`installer.sh` crée `.venv`, installe Pillow et numpy, met `.env` en 600 et dit quelles clés sont présentes (jamais leur valeur).

## Lancer un outil

Toujours par `reseaux-medias/outils/lancer.sh`, qui pose les chemins et lit les clés dans `.env` :

| Commande | Ce qu'elle fait | Coût |
|---|---|---|
| `lancer.sh voix <texte.txt> <sortie.mp3> [--langue de] [--voix xx-YY-NomNeural]` | Voix Azure (Vivienne par défaut, phonème « Gestorent ») | quota Azure |
| `lancer.sh tts --voix Charon --langue fr --sortie x.wav --texte "…"` | Autre voix (Gemini TTS) ; ne jamais mettre de consigne de style, elle est lue à voix haute | centimes |
| `lancer.sh omni portrait --prompt "…" --sortie ref.png` | Portrait de référence d'un personnage | centimes |
| `lancer.sh omni plans --histoire histoire.json --dossier plans/ [--ids p2]` | Plans vidéo IA d'une histoire (une reprise au plus par plan) | ~USD 0.10 par seconde |
| `lancer.sh histoire <histoire.json> <fr\|de> <plans/> <voix/> <captures/> <sortie.mp4>` | Montage d'une histoire (voix `<id>-<langue>.mp3` et `fin-<langue>.mp3`) | gratuit |
| `lancer.sh reel <reel.json> <fr\|de> <captures/> <sortie.mp4>` | Reel percutant, musique synthétisée (champ `musique`) | gratuit |
| `lancer.sh formats <format.json> <fr\|de> <sortie.mp4>` | Styles D (avatar) et G (messagerie) | gratuit |
| `lancer.sh presentation <dossier-voix> <sortie.mp4> <general\|baux>` | Style H (voix `v1.wav` … `vN.wav`) | gratuit |

Prononciation : on écrit toujours l'orthographe affichée (« Business ») dans le script, l'écran et les sous-titres. `outils/voix/prononciation.json` donne, par langue, la graphie envoyée à la voix (« Bizness » en FR, « Bizzness » en DE ; « Jéstorènte » / « Schestorent » pour Gestorent, que Vivienne dit par son phonème) ; `voix` et `tts` l'appliquent seuls. `tts … --essai` montre le texte envoyé, sans rien générer.

Les crédits Google sont prépayés, sans recharge automatique : si l'API refuse pour solde vide, prévenir Gabriel, ne jamais acheter soi-même. Google renvoie 429 au-delà de ~3 histoires en parallèle ; 2 montages en parallèle au plus.

## Vérifier que tout marche

```
reseaux-medias/outils/verifier.sh
```

Regénère depuis ce seul dossier : voix Azure FR et DE, voix Gemini, un portrait IA, la dernière histoire remontée avec des voix neuves, un Reel et la présentation « baux ». Résultats dans `essais/autonomie-<date>/`. Coût : quelques centimes.

## Publier

Les médias finis vont dans `medias/AAAA-MM-JJ/` de ce dépôt (push sur `main`), puis Metricool les lit par leur adresse raw. Rien de privé dans ce dépôt public : ni `.env`, ni donnée client, ni capture d'un vrai compte.
