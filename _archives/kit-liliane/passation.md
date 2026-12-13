# Passation — réseaux sociaux Gestorent

État au 08.12.2026. Ce fichier résume les décisions prises par Gabriel dans le projet Claude « SaaS Gestorent ». Les règles qui font foi sont dans `../REGLES.md` ; ce fichier explique d'où elles viennent.

## 1. Où on publie

- **Outil** : Metricool, une seule marque « Gestorent » (identifiant de marque 8628323, fuseau Europe/Zurich).
- **Six réseaux reliés** : LinkedIn, Facebook, Instagram (`gestorentofficial`), TikTok (`gestorent`), YouTube (`@Gestorentofficial`), fiche Google de Gestorent Sàrl.
- **Langues** : chaque publication existe en français ET en allemand (Schweizer Hochdeutsch : « ss », jamais « ß »). Les textes sont adaptés, jamais traduits mot à mot.
- **Médias** : poussés dans ce dépôt (`medias/AAAA-MM-JJ/`), Metricool les lit par leur adresse `raw.githubusercontent.com/gestorent/reseaux-medias/main/...`.

Regroupements qui marchent dans Metricool : LinkedIn + Facebook (image) · Instagram Reel + TikTok (vidéo) · YouTube Short (le texte sert de description) · fiche Google (texte seul, ou la vidéo FR en « photo »).

## 2. Chronologie des décisions

| Date | Décision de Gabriel |
|---|---|
| 24.10.2026 | Première vidéo de présentation (45 s et Short) publiée sur tous les réseaux. Message : « 2 h de gestion par mois ramenées à 10 min ». Interdits posés : pas de ®, jamais « régie » ni « gérance » pour décrire Gestorent, aucun chiffre client ni avis, aucune promesse juridique, 2 émojis au plus. |
| 06.12.2026 | Metricool choisi et relié aux 6 réseaux. Règles écrites dans `REGLES.md` (rôles, grille de relecture, formats). Premier post « Vos loyers suivis, sans tableur ». |
| 06.12.2026 | **Une publication par jour**, 7 jours sur 7, dès le 07.12, FR + DE. Le contenu se produit **par lot de 7 jours** (lundi → dimanche) et se **valide en une fois le dimanche** pour la semaine suivante. |
| 14.12.2026 | Lot de 7 jours **du mercredi au mardi**, produit le **lundi soir** (19:54), prêt le **mardi avant 8:00**, validé par Liliane le **mardi**. Transition : mini-lot 21 → 22.12, puis 23 → 29.12. |
| 06.12.2026 | Chaque jour a son image ET sa vidéo 9:16 (voix off « Vivienne », la voix des vidéos d'aide). Gabriel veut tout voir produit avant de valider, vidéos comprises. Zéro geste manuel pour lui dans la chaîne. |
| 07.12.2026 | En plus : une **histoire vidéo réaliste par soir** (scène fictive générée par IA, personnages différents chaque jour, mention IA obligatoire). Jamais un faux témoignage. |
| 07.12.2026 | Retour sur la première série : **varier davantage les histoires** (pas toujours « papiers → écran → loisirs ») et **présenter tous les abonnements et toutes les fonctions**, pas seulement l'essai de 30 jours (voir § 4 et `fonctions-app.md`). |
| 08.12.2026 | En plus : un **Reel court et percutant par jour** (7 à 10 s, accroche dès la 1re seconde), FR + DE, avec une **musique différente** chaque jour de la semaine. |
| 08.12.2026 | **Styles en rotation** (avatars réalistes, messagerie, chiffre clé, animé…) et **voix variées** : Vivienne seulement de temps en temps. Jamais le même style deux jours de suite pour le même format. |
| 08.12.2026 | **Vidéo de présentation hebdomadaire** (style H) validée : fond pêche, cartes, voix off d'homme, musique douce, sur les **baux, avis de fixation du loyer initial, calcul des hausses de loyer et formules officielles**. Au moins une fois par semaine. Référence : `exemples-videos/style-h3-baux.mp4`. |
| 08.12.2026 | À partir du 13.12.2026, **Liliane valide, retravaille et peut refaire** les publications depuis le projet Claude « Réseaux Gestorent ». |

## 3. Le rythme d'une journée (depuis le 08.12.2026)

| Créneau (Zurich) | Format | Contenu |
|---|---|---|
| 12:00 FR / 12:10 DE | Publication du lot | Image 1080×1350 (LinkedIn, Facebook, fiche Google) + vidéo 9:16 (Reel, TikTok, Short) |
| 12:15 FR / 12:25 DE | Reel percutant | 7 à 10 s, typographie géante, vraie capture de l'app, musique |
| 19:30 FR / 19:40 DE | Histoire ou présentation | Mini-histoire IA, avatar, messagerie… ou la présentation hebdo (style H) |

Règles de base : jamais deux publications dans la même tranche de 10 minutes ; le thème d'un jour n'est pas repris par un autre format le même jour ; chaque publication a son entrée dans `journal.json`.

## 4. Ce qu'on dit de l'offre (vérifié dans le code de production le 08.12.2026)

- **Essai gratuit de 30 jours, sans carte bancaire.**
- **Découverte** (DE « Entdecken ») : **gratuit pour 1 location, sans limite de durée**. C'est la formulation exacte de la vitrine : « une location reste gratuite sans limite de durée ».
- **Pro** : CHF 25.– par mois, jusqu'à 10 locations.
- **Business** : CHF 59.– par mois, 30 locations incluses, puis CHF 0.50 par location.
- **4e palier** : CHF 99.– par mois, 50 locations incluses, puis CHF 0.50 par location. **En public, on le présente comme le palier des « petits gestionnaires immobiliers ». Jamais « Gérance » ni « Verwaltung » dans un post.**
- Chaque « gratuit », « sans carte », « sans engagement » dit **pour quoi** et **jusqu'à quand**. « Sans carte » ne va qu'avec l'essai, jamais avec un prix payant.

Avant chaque lot, ces chiffres se revérifient (voir `fonctions-app.md` § 1). Ne jamais les reprendre de mémoire.

## 5. Les styles vidéo en rotation

| Style | En bref | Exemple |
|---|---|---|
| A | Personnage animé 3D, **parfois** seulement | — |
| B | Scène filmée dans un cadre + gros chiffre clé | `exemples-videos/style-b.mp4` |
| C | Motion graphics (formes, icônes, typographie) | `style-c.mp4` |
| D | Avatar réaliste face caméra, chiffre clé, bandeau « Présentatrice virtuelle · IA » | `style-d.mp4` |
| E | Film sur les vrais écrans de l'app (étapes, curseur, clic) | `style-e.mp4` |
| F | Avatar + transcription surlignée mot à mot | `style-f.mp4` |
| G | Conversation façon messagerie (« Conversation fictive ») | `style-g.mp4` |
| H | Présentation de l'app, voix off d'homme, musique douce — au moins 1×/semaine | `style-h3-baux.mp4` |
| Histoire | Mini-histoire réaliste en plusieurs plans | voir `../medias/` |
| Choc | Reel percutant, typographie géante, coupes rapides | voir `../medias/` |

Règles des avatars et des histoires : personnes fictives, profils variés (âge, genre), bandeau IA visible tout le temps où elles parlent ; elles parlent en présentateur, **jamais en cliente** (« j'utilise… » interdit) ; enfants de dos ou de loin ; « Scène fictive · IA » / « Fiktive Szene · KI » à l'écran ; case « contenu généré par IA » cochée sur chaque réseau.

## 6. Qui fait quoi à partir du 13.12.2026

Décision de Gabriel du 08.12.2026 : **Liliane peut tout gérer et tout refaire** depuis le projet « Réseaux Gestorent ».

- **La production automatique du lundi soir** (lot du mercredi au mardi, validé le mardi, depuis le 14.12.2026) continue dans le projet « SaaS Gestorent » : le lot de la semaine suivante est déposé dans `../a-publier/` (textes FR + DE) et `../medias/` (images, vidéos), puis en **brouillon** dans Metricool.
- **Toi (Liliane)** : tu relis le lot avec la grille de `../REGLES.md` § 4, tu corriges les textes, et tu **fais refaire toi-même** ce qui ne va pas (voix, histoire, Reel, présentation, nouvelle capture) : ton Claude lance les outils sur le Mac, dans `~/Documents/gestorent-nuit/reseaux`, avec les clés de ce dossier (`../outils/LISEZMOI.md`). Puis tu valides et tu programmes.
- `../a-publier/demandes.md` reste disponible pour garder une trace d'une demande, ou pour la laisser au lot automatique du lundi suivant.
- **Rien ne part sans validation.**

## 7. Pièges déjà rencontrés

- Les posts refusés à la relecture l'ont été pour : une contradiction sur le gratuit (« 1 location gratuite · dès CHF 25.– »), une garantie de loyer présentée sans préciser « logements », une hausse de loyer sans « selon la formule du canton », une comparaison entrée/sortie d'état des lieux annoncée sans préciser le palier.
- Compte de démonstration : les états des lieux et les documents produits y sont vides, et le décompte affiche un bandeau « Lecture seule ». Une capture vide ou avec ce bandeau se recadre ou ne s'utilise pas.
- Dans les captures allemandes, les noms des biens de démonstration restent en français. C'est normal.
- Jamais « kDrive » : Gestorent range les documents dans OneDrive, Dropbox ou Google Drive.

## 8. Ce qui a été publié

Voir `../journal.json` (date, réseau, langue, thème, angle, texte, lien). Thèmes déjà traités au 08.12.2026 : vue d'ensemble (QR-factures, rapprochement, décomptes), rappels de loyer, hypothèques par tranches, QR-factures en 1 clic (Reel), premier studio (histoire). Programmés jusqu'au 13.12 : garantie de loyer, hausse de loyer, état des lieux, exports comptables, résiliation, plus un Reel et une histoire par jour.
