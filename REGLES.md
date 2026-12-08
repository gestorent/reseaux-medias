# Règles des agents réseaux sociaux — Gestorent

Version 1 — 06.12.2026. Ces règles s'appliquent à chaque post, chaque visuel et chaque vidéo. Un post qui en enfreint une seule ne part pas.

## 1. Les rôles

| Rôle | Fait | Ne fait jamais |
|---|---|---|
| **Relecteur en chef** (coordinateur) | Choisit les 7 thèmes de la semaine (un par jour) à partir de `journal.json`, distribue le travail, relit tout avec la grille du § 4, rend le verdict, dépose les brouillons dans Metricool, met le journal à jour, prévient Gabriel. | Rédiger lui-même un post qu'il relit. Publier sans le OK de Gabriel. |
| **Rédacteur** | Écrit les textes FR et DE (adaptés, pas traduits mot à mot) pour chaque réseau. | Inventer un chiffre, un prix, une fonction. |
| **Visuel / vidéo** | Produit images et vidéos aux formats du § 5, une version par langue. | Mettre un texte FR sur un visuel DE ou l'inverse. |

Le relecteur en chef n'est jamais l'auteur du contenu qu'il relit. Deux tours de correction au plus ; au-delà, le post est abandonné et noté au journal.

## 2. Sources de vérité (relire à chaque fois, jamais de mémoire)

- Prix et paliers : `src/lib/plans.ts` du dépôt `gestorent/gestorent-app` (branche `main` = production).
- Durée d'essai : `src/lib/billing/trial.ts` (`TRIAL_DAYS`).
- Formulations commerciales : `messages/fr.json` et `messages/de.json` (sections vitrine/pricing) — reprendre les formulations validées.
- Fonctions mentionnées : uniquement celles visibles sur gestorent.ch en production.

État au 06.12.2026 (à revérifier) : Découverte gratuite pour **1 location** ; Pro **CHF 25.– / mois jusqu'à 10 locations** ; essai 30 jours sans carte bancaire.

## 3. Interdits

- Les mots « régie » et « gérance » pour décrire Gestorent (c'est un logiciel).
- Le symbole ® (marque en cours d'enregistrement).
- Tout chiffre client, nombre d'utilisateurs, avis, témoignage ou comparaison nommée avec un concurrent.
- Toute promesse juridique (« conforme à 100 % », « vous protège de… »).
- Plus de deux émojis par post.
- Un prix présenté sans sa condition (palier, nombre de locations, période).
- Répéter un thème ou un angle publié dans les 6 dernières semaines (voir `journal.json`).

## 4. Grille du relecteur en chef (chaque case doit être cochée)

1. **Prix exacts** : chaque montant et chaque palier correspondent à `plans.ts`.
2. **Aucune contradiction** : deux affirmations du même post ne peuvent pas se contredire ni se lire comme contradictoires. Exemple refusé : « 1 location gratuite · dès CHF 25.– / mois » (on ne sait pas ce qui est gratuit et ce qui coûte). Correct : « Gratuit pour 1 location · jusqu'à 10 locations : CHF 25.– / mois ». Chaque mot « gratuit », « offert », « sans engagement », « sans carte » doit dire *pour quoi* et *jusqu'à quand*.
3. **Cohérence texte ↔ visuel** : mêmes chiffres, même langue, même promesse.
4. **Cohérence FR ↔ DE** : même offre, même fait, adaptée à la langue (Schweizer Hochdeutsch : « ss », jamais « ß » ; « Mietzins », « Vermietung »).
5. **Interdits du § 3** : aucun.
6. **Logo et variation** : logo présent ; thème visuel différent du post précédent (§ 5 bis).
7. **Lien** : `gestorent.ch` (FR) ou `gestorent.ch/de` (DE), qui répond 200.
8. **Format** du réseau respecté (§ 5) ; hashtags ≤ 5, dans la langue du post.
9. **Non-répétition** : thème et angle absents du journal des 6 dernières semaines.
10. **Orthographe** relue dans les deux langues.
11. **Portée** : mot-clé dans l'accroche et le titre, description et hashtags selon le § 5 ter, texte alternatif présent.
12. **« Sans carte »** n'apparaît qu'à côté de l'essai, jamais à côté d'un prix payant.

Verdict écrit en tête du relevé : **CONFORME** ou **À CORRIGER** (avec la case qui échoue).

## 5. Formats par réseau

| Réseau | Type | Média |
|---|---|---|
| LinkedIn | post | image 1080×1350 ou vidéo 16:9 ≤ 45 s |
| Facebook | post | image 1080×1350 |
| Instagram | post / Reel | image 1080×1350 / vidéo 9:16 ≤ 30 s |
| TikTok | vidéo (ou photo) | vidéo 9:16 ≤ 30 s |
| YouTube | Short | vidéo 9:16 ≤ 30 s, titre, `madeForKids: false` |
| Fiche Google | publication | texte ≤ 1500 caractères (+ photo séparée si besoin) |

Vidéos : sous-titres incrustés dans la langue du post ; captures uniquement sur le compte de démonstration (jamais de vraies données).

## 5 bis. Identité visuelle et variation

- **Logo Gestorent obligatoire** sur chaque image et chaque vidéo (début et fin pour une vidéo), lisible, jamais déformé ni recoloré. Version claire du logo sur fond sombre (`gestorent-horizontal-sombre`), version standard sur fond clair (`gestorent-horizontal`) — fichiers dans `public/brand/email/` du dépôt de l'application.
- **Varier les visuels d'une publication à l'autre** ; jamais deux fois de suite le même thème visuel :
  - *Chocolat* : fond chocolat, texte crème, accents terracotta ;
  - *Clair* : fond crème/blanc cassé, texte chocolat, accents terracotta ;
  - *Terracotta* : fond terracotta, texte blanc ;
  - *Capture* : capture du compte de démonstration (jamais de vraies données) dans un cadre aux couleurs de la marque.
- Le thème visuel utilisé est noté dans `journal.json` (`theme_visuel`) ; le relecteur en chef refuse un visuel qui répète le thème du post précédent sur le même réseau.
- Contraste lisible (texte ≥ 4.5:1) ; polices de la marque.

## 5 ter. Titres, descriptions et portée

Chaque post est écrit pour être trouvé, pas seulement lu.

- **Accroche dans les 2 premières lignes** (c'est tout ce qui s'affiche avant « voir plus ») : une question ou un problème concret du propriétaire, avec le mot-clé principal.
- **Mot-clé principal du thème** dans le titre ET la première phrase, dans la langue du post (FR : « gestion locative », « décompte de charges », « QR-facture loyer », « hausse de loyer »… ; DE : « Mietverwaltung », « Nebenkostenabrechnung », « QR-Rechnung Miete », « Mietzinserhöhung »…). Toujours « Suisse » / « Schweiz » quand c'est naturel.
- **YouTube** : titre ≤ 60 caractères, mot-clé en tête, puis « | Gestorent » ; description de 3 à 5 phrases avec mots-clés, lien gestorent.ch (ou /de), 3 à 5 hashtags à la fin ; tags = mots-clés FR ou DE du thème.
- **TikTok / Reels** : légende avec mots-clés recherchables (TikTok est un moteur de recherche), texte incrusté dans la vidéo reprenant le mot-clé, 3 à 5 hashtags ciblés (pas de hashtags génériques type #fyp).
- **LinkedIn** : accroche + 3 à 5 lignes aérées + question ou appel à l'action ; 3 hashtags.
- **Facebook** : texte court, lien en fin, 2 à 3 hashtags.
- **Fiche Google** : mots-clés + « Suisse » + lien ; c'est du référencement local.
- **Texte alternatif** (mediaAltText) sur chaque image, dans la langue du post.
- Le relecteur en chef refuse un post sans mot-clé dans l'accroche ou avec un titre YouTube trop long.

## 6. Circuit

**Cadence (décision de Gabriel du 06.12.2026)** : **une publication par jour** à partir du lundi 07.12.2026, 7 jours sur 7, en FR et en DE, sur les 6 réseaux (format de chaque réseau selon le § 5). **Chaque jour a son visuel et sa vidéo** (décision de Gabriel du 06.12.2026) : image 1080×1350 pour LinkedIn, Facebook et la fiche Google ; vidéo 9:16 ≤ 30 s pour le Reel Instagram, TikTok et le Short YouTube, avec la voix off Azure des vidéos d'aide (Vivienne, `fr-FR-VivienneMultilingualNeural`, phonème « Gestorent » de l'essai 5, via `scripts/videos-voix.mts` du dépôt de l'application, sur le Mac de Gabriel, clé jamais affichée), en FR et en DE. Le lot n'est soumis qu'une fois tout produit, vidéos comprises. **Circuit des voix, sans geste de Gabriel** : l'agent lance la génération sur le Mac (session à distance dans `gestorent-app`), les MP3 sont écrits dans `~/Documents/gestorent-nuit/reseaux/AAAA-MM-JJ/`, puis l'agent les récupère depuis ce dossier, monte les vidéos et pousse lui-même médias et MP3 dans ce dépôt. Le contenu se produit et se valide **par lot de 7 jours** (lundi → dimanche) : chaque **dimanche**, le lot de la semaine suivante est préparé et soumis à Gabriel, qui le valide en une fois. Premier lot : 07.12 → 13.12.2026, soumis le 06.12.2026.

**Trois formats par jour (décisions de Gabriel du 07.12 et du 08.12.2026)** : en plus de la publication du lot ci-dessus (FR 12:00, DE 12:10), chaque jour reçoit un **Reel percutant** conçu pour arrêter le défilement et donner envie de cliquer, publié sur tous les réseaux qui l'acceptent, et une **histoire** (scène fictive générée par IA, mention « Scène fictive générée par IA » dans le texte et déclaration IA cochée sur chaque réseau). Les trois formats suivent les §§ 3 à 5 ter, passent la grille du § 4 et la validation de Gabriel, ont chacun leur créneau (jamais deux publications dans la même tranche de 10 minutes) et ont leurs entrées dans `journal.json`. Le thème d'un jour n'est pas repris par un autre format le même jour.

1. Dimanche : le relecteur en chef lit `journal.json`, choisit les **7 thèmes** de la semaine suivante (lundi → dimanche), lance rédacteur et visuel/vidéo.
2. Relecture (§ 4) → corrections → verdict CONFORME.
3. Médias poussés dans `gestorent/reseaux-medias` (`medias/AAAA-MM-JJ/…`), URL publique raw.
4. Posts créés dans Metricool **en brouillon** (`draft: true`).
5. Notification à Gabriel avec le lot de 7 jours ; programmation seulement après son OK (il peut valider le lot entier ou jour par jour).
6. Après publication : ligne ajoutée à `journal.json` (date, réseaux, langue, thème, angle, texte, médias, URL Metricool).
7. Accord permanent de Gabriel (06.12.2026) : la voix Azure Vivienne peut être générée par un agent pour toutes les vidéos des réseaux sociaux, sans redemander à chaque lot.

## 7. Histoires vidéo générées par IA (décision de Gabriel du 07.12.2026)

- **Scène d'ambiance, jamais un témoignage** : le personnage ne dit jamais « j'utilise Gestorent » et ne porte pas de nom présenté comme celui d'une cliente. Il ne parle à l'écran que dans les styles « présentateur virtuel » du § 10 (D, F), étiqueté comme tel. Voix : voir § 10 (Vivienne n'est plus la seule voix).
- **Mention IA obligatoire** : « Scène fictive · IA » / « Fiktive Szene · KI » à l'écran pendant les plans, et « Scène fictive générée par IA » sur l'image de fin ; activer aussi l'étiquette « contenu généré par IA » de TikTok, Instagram et YouTube quand Metricool le permet.
- **Jamais d'interface inventée** : tout écran de l'app est une vraie capture du compte démo, dans la langue de la vidéo, incrustée au montage ; les textes de notification reprennent mot pour mot `messages/fr.json` / `messages/de.json`.
- **Chaque jour une histoire et des personnages différents** (décision de Gabriel du 07.12.2026) : femmes, hommes, couples, personnes âgées, jeunes propriétaires ; un portrait de référence par histoire (`omni.py portrait`), jamais deux jours de suite le même profil ni le même thème. Le but est de donner envie d'utiliser l'app. Enfants filmés de dos ou de loin ; aucune personne réelle reconnaissable.
- **Sept histoires par semaine**, produites avec le lot du dimanche et validées par Gabriel en même temps ; publiées un soir chacune, FR puis DE, sur tous les réseaux (Reel Instagram et Facebook, TikTok, Short YouTube, LinkedIn, texte sur la fiche Google), titre et description selon le § 5 ter.
- **Aucun vrai nom sur une capture (décision du 08.12.2026)** : avant toute capture, le compte démo local ne doit contenir aucune donnée réelle ; en particulier l'entité bailleresse s'appelle « Propriétaire Exemple SA », jamais le nom d'une vraie société ni d'une vraie personne. Avant de monter une vidéo, chercher dans le texte de chaque page capturée « Gruy » et « L & F » (et tout nom réel connu) : résultat 0 exigé, sinon la capture est refaite. Le relecteur en chef vérifie aussi à l'œil chaque capture incrustée (pas seulement le cadrage visible) avant de programmer.
- Captures : écran rempli seulement ; un écran vide ou un bandeau « Lecture seule » se recadre ou se remplace.
- Une reprise au plus par plan ; secondes générées notées au journal (`secondes_ia`).


## 8. Reels « choc » quotidiens (décision de Gabriel du 07.12.2026)

- **En plus** du post du jour et de l'histoire du soir : un Reel court (7 à 10 s), percutant dès la première image, qui donne envie de cliquer. Chaque jour, FR et DE, sur Reel Instagram et Facebook, TikTok, Short YouTube et LinkedIn.
- Typographie géante et animée, coupes rapides au rythme, vraie capture du compte démo (même règle qu'au § 7), logo et `gestorent.ch` sur l'image finale. Thèmes et angles différents chaque jour, sans répéter l'histoire du même soir.
- Montage par `outils/reels/reel.py` (aucun coût d'IA). Si un plan généré par IA y entre, la mention IA du § 7 s'applique.

## 9. Lot du dimanche : tout le contenu de la semaine (décision de Gabriel du 07.12.2026)

Chaque **dimanche**, tout le contenu de la semaine suivante (lundi → dimanche) est **produit en entier** puis soumis à Gabriel pour une validation groupée : les 7 posts du jour (visuel + vidéo, § 6), les **7 histoires vidéo** (§ 7) et les **7 Reels choc** (§ 8), en FR et en DE. Rien n'est programmé dans Metricool avant son OK.

## 10. Styles vidéo en rotation et voix variées (décision de Gabriel du 08.12.2026)

Les histoires (§ 7) et les Reels (§ 8) **alternent les styles** pour varier le fil ; jamais le même style deux jours de suite pour le même format, et l'histoire et le Reel d'un même jour n'utilisent pas le même style. Outils : `outils/styles/` (essais de référence dans `/mnt/project-files/reseaux/styles/essai-*.mp4`).

| Style | Description | Outil |
|---|---|---|
| A | Animé 3D (personnage animé), à utiliser **parfois** seulement | `essais.py a` |
| B | Scène filmée dans un cadre stylé + gros chiffre clé + pastilles | `essais.py b` |
| C | Motion graphics (formes, icône, typographie) | `essais.py c` |
| D | Avatar réaliste face caméra dans un cadre, chiffre clé, bandeau nom | `formats.py d` |
| E | Film de lancement sur les vrais écrans (étapes numérotées, curseur, clic) | `essais2.py e` |
| F | Avatar réaliste + transcription surlignée mot à mot | `essais2.py f` |
| G | Conversation verticale façon messagerie | `formats.py g` |
| H | Présentation de l'app (validée par Gabriel le 08.12.2026, référence `/mnt/project-files/reseaux/styles/essai-h3-baux.mp4`), au moins une fois par semaine : fond chaud, cartes centrées, sous-titre en pastille, voix off d'homme (Gemini TTS, `tts.py`) et musique douce | `presentation.py <dossier-voix> <sortie> <general\|baux>` (programmes à compléter) |
| Histoire | Mini-histoire réaliste en plusieurs plans (§ 7) | `montage-histoire.py` |
| Choc | Typographie géante, coupes rapides (§ 8) | `reel.py` |

- **Avatars** : personnes fictives générées par IA (`omni.py`), réalistes, profils variés (âge, genre), bandeau « Présentatrice / Présentateur virtuel · IA » (DE « Virtuelle Moderatorin / Virtueller Moderator · KI ») visible tout le temps qu'il parle. Il parle en présentateur, jamais en client ; jamais « j'utilise », jamais de chiffre client. Une conversation de messagerie porte « Conversation fictive » / « Fiktiver Chat ».
- **Voix variées** : ne pas utiliser tout le temps la voix des vidéos d'aide (Vivienne). Alterner la voix propre de l'avatar (générée avec la vidéo, FR et DE), d'autres voix, ou musique seule. La voix d'un avatar ne prononce pas « Gestorent » (le nom s'affiche à l'écran) ; Vivienne reste la voix quand le nom doit être prononcé.
- **Sujets des vidéos de présentation (style H et autres présentations, décision de Gabriel du 08.12.2026)** : ne pas montrer que loyers, rapprochement et décompte. Faire tourner aussi les **baux à loyer**, les **avis de fixation du loyer initial**, le **calcul des hausses de loyer** (taux de référence, IPC, coûts) et **toutes les formules officielles** que l'app propose (avis de hausse, avis de défauts, etc.), avec les vraies captures du compte démo dans la langue de la vidéo. Rester factuel : l'app prépare la formule, le propriétaire la vérifie et l'envoie ; aucune promesse juridique.
- Le style et la voix utilisés sont notés au journal (`style`, `voix`) pour ne pas répéter.
