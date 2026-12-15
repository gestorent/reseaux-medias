# reseaux-medias

Médias publics des publications Gestorent sur les réseaux sociaux (Metricool lit les fichiers par leur adresse raw). **Dépôt public** : aucune donnée réelle de client, aucun secret, aucune donnée personnelle.

## Les règles (en cas de conflit, le numéro le plus bas gagne)

1. `01-VERITE-PRODUIT.yaml` : paliers et prix (recopiés du code de l'app), fonctions, palier et offre de chaque fonction, captures autorisées.
2. `02-REGLES-MARQUE.md` : blocs d'offre, lexique, contraintes chiffrées (textes, vidéos, captures), voix et prononciation, consignes IA, rotation, identité visuelle.
3. `03-PROMPT-GENERATEUR.md` : instructions du générateur du lot (livré le samedi avant 8:00, du mercredi au mardi qui suivent).
4. `04-PROMPT-RELECTURE.md` : instructions du projet de validation, grille en 8 points, aide-mémoire.

## Le reste

- `outils/audit-lot.py` : contrôle bloquant d'un lot avant la relecture humaine (`python3 outils/audit-lot.py a-publier/AAAA-MM-JJ-semaine.json`). Format du lot : `outils/exemple-lot-v2.json`.
- `journal.json` : `historique` (tous formats, pour la rotation) et `publications` (détail des posts publiés).
- `a-publier/` : les lots, avant et après validation. `medias/AAAA-MM-JJ/` : images et vidéos, une version par langue.
- `kit-liliane/` : captures du compte démo, charte complète, logos, exemples de styles vidéo, accès.
- `outils/` : fabrication des images, voix, Reels, histoires et présentations (`outils/LISEZMOI.md`).
- `_archives/` : anciennes règles, qui ne font plus foi.
