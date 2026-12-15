# Histoires vidéo réalistes (une par jour, FR + DE)

Décision de Gabriel du 07.12.2026 : en plus de la vidéo diapos du jour, une **mini-histoire réaliste** de 12 à 29,5 s en 9:16, générée par IA, FR + DE. Modèle : une personne débordée découvre Gestorent, puis retrouve du temps. Chaque jour un thème et des personnages différents (`02-REGLES-MARQUE.md` § 5) ; 7 histoires produites le vendredi soir avec le lot (mercredi → mardi), livré le samedi avant 8:00.

## Chaîne

1. **Écrire** `AAAA-MM-JJ/histoire.json` sur le modèle de `exemple-histoire.json` : 4 plans de 4 à 5 s (histoire complète ≤ 29,5 s, voir `02-REGLES-MARQUE.md` § 3.2), une phrase de voix et un sous-titre par plan en FR et en DE, une incrustation (`capture` du compte démo ou `notification` avec les mots exacts de l'app, `messages/*.json`), une fin.
2. **Clé Gemini** (jamais affichée) : sur le Mac, `grep '^GEMINI_API_KEY=' gestorent-app/.env > gestorent-nuit/reseaux/.tmp/g.env`, `device_stage_files` de ce fichier, puis le vider aussitôt (`: > …/g.env`). Le fichier reçu reste dans le dossier temporaire de la session, droits 600.
3. **Plans** (depuis le cloud, l'API Google y est joignable) :
   `python3 omni.py plans --env <g.env> --histoire histoire.json --dossier plans/`
   Les mêmes plans servent au FR et au DE. D'abord le portrait du personnage du jour (`omni.py portrait --prompt … --sortie ref.png`, référence de visage), puis les plans. Lancer au plus 3 histoires en parallèle : au-delà, Google renvoie 429 (limite de dépense) ; attendre quelques minutes et relancer le plan seul (`--ids p3`).
4. **Voix** selon `02-REGLES-MARQUE.md` § 4 (Vivienne ou autre), une par plan + la fin, sur le Mac (accord permanent du 06.12.2026) : `node --env-file=.env scripts/videos-voix.mts <texte.txt> <id-plan>-<langue>.mp3 [--langue de]`, dans `gestorent-nuit/reseaux/AAAA-MM-JJ/histoire/`.
5. **Captures** du compte démo local, FR et DE (`dashboard-fr.png`, `dashboard-de.png`, `notifications-*.png`) : `gestorent-nuit/reseaux/captures/`. À refaire si l'interface change.
6. **Montage** (2 montages en parallèle au plus, sinon manque de mémoire) : `python3 montage-histoire.py histoire.json <fr|de> plans/ voix/ captures/ histoire-<langue>.mp4`.
7. Audit `outils/audit-lot.py`, puis relecture (grille de `04-PROMPT-RELECTURE.md`), puis même circuit que les autres médias (brouillon Metricool, OK de Gabriel).

## Coûts et garde-fous

- Modèle vidéo : `gemini-omni-1.2-flash` (Veo n'est plus dans l'API depuis fin 2026), ~0,10 USD/s en 1080p. Une histoire ≈ 21 s de plans ≈ USD 2–3 ; 30 histoires ≈ CHF 70–120 par mois avec les reprises.
- **Une reprise au plus par plan.** Au-delà, on simplifie le plan.
- Crédits Google **prépayés** (projet AI Studio `gestorent-video`, compte gestorentsuisse@gmail.com), recharge automatique désactivée : si le solde est vide, l'API refuse et la chaîne s'arrête ; prévenir Gabriel, ne jamais acheter de crédits soi-même.
- `omni.py` imprime les secondes générées : les noter au journal (`secondes_ia`).
