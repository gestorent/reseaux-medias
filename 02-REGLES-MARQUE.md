# 02 · Règles de marque · réseaux sociaux Gestorent

Version 2 · 13.12.2026. Priorité : `01-VERITE-PRODUIT.yaml` > **ce fichier** > `03-PROMPT-GENERATEUR.md` > `04-PROMPT-RELECTURE.md`.
Les faits (prix, paliers, fonctions, captures, textes d'offre) sont dans `01`. Ici : comment on les écrit et on les montre.
Tout ce qui est marqué **[audit]** est contrôlé par `outils/audit-lot.py`. Un post qui enfreint une seule règle ne part pas.

---

## 1. Appels à l'action (CTA) : jeu fermé de 4 blocs

1. Le CTA d'un post est **imposé par la fonction montrée** : `01 › fonctions[].cta`. Jamais choisi par jour, jamais « au hasard ». **[audit]**
2. Le bloc `texte` de `01 › cta` se **copie caractère pour caractère**, à la fin du texte, sur **2 lignes dans cet ordre**, juste avant le lien. **[audit]**
3. L'écran final des vidéos et le visuel reprennent le bloc `ecran` ; la voix off reprend le bloc `voix` **quand la voix a le droit de le dire** (§ 4).
4. Lignes d'offre complémentaires autorisées, une seule par post, au-dessus du bloc :
   - FR « La rédaction des baux est comprise dans l'offre gratuite » (et tournures « … est comprise dans l'offre gratuite »)
   - FR « Plusieurs sociétés : Business, CHF 59.– / mois » · DE « Mehrere Gesellschaften: Business, CHF 59.– pro Monat »
5. Interdits **[audit]** :
   - « sans carte bancaire » / « ohne Kreditkarte » sur la même ligne que « sans limite de durée » ou qu'un prix « CHF ».
   - « Testez », « Essayez », « testen » sur la même ligne que le gratuit à vie.
   - « Essai Pro », « dès CHF 59.– », « dès CHF 99.– » (le prix est fixe), un prix sans son palier ni sa condition.
   - Deux CTA différents dans le même post.

Les 4 blocs, pour lecture (la source est `01`, l'audit vérifie que les deux sont identiques) :

```text
CTA_GRATUIT · FR
Gratuit pour 1 location, sans limite de durée
Plusieurs locations ? Essai gratuit de 30 jours, sans carte bancaire
CTA_GRATUIT · DE
Gratis für 1 Vermietung, ohne zeitliche Begrenzung
Mehrere Vermietungen? 30 Tage gratis testen, ohne Kreditkarte

CTA_ESSAI_PRO · FR
Essai gratuit de 30 jours, sans carte bancaire
Ensuite Pro : CHF 25.– / mois, jusqu'à 10 locations, sans engagement
CTA_ESSAI_PRO · DE
30 Tage gratis testen, ohne Kreditkarte
Danach Pro: CHF 25.– pro Monat, bis 10 Vermietungen, ohne Mindestlaufzeit

CTA_ESSAI_BUSINESS · FR
Essai gratuit de 30 jours, sans carte bancaire
Ensuite Business : CHF 59.– / mois, 30 locations comprises
CTA_ESSAI_BUSINESS · DE
30 Tage gratis testen, ohne Kreditkarte
Danach Business: CHF 59.– pro Monat, 30 Vermietungen inklusive

CTA_ESSAI_P99 · FR
Essai gratuit de 30 jours, sans carte bancaire
Pour les petits gestionnaires immobiliers : CHF 99.– / mois, 50 locations comprises
CTA_ESSAI_P99 · DE
30 Tage gratis testen, ohne Kreditkarte
Für kleine Immobilienverwalter: CHF 99.– pro Monat, 50 Vermietungen inklusive
```

---

## 2. Lexique

### 2.1 Mentions obligatoires

| Quand | FR | DE |
|---|---|---|
| Formule officielle, avis de fixation, hausse de loyer, congé **[audit]** | « dans les cantons dont la formule est disponible dans Gestorent » | « in den Kantonen, deren Formular in Gestorent verfügbar ist » |
| Idem, + le geste du propriétaire **[audit]** | « vous relisez, signez et envoyez vous-même » (ou « … l'avis vous-même ») | « Sie prüfen, unterschreiben und versenden selbst » |
| Compter les locations **[audit]** | location(s) | Vermietung(en) |
| Loyer en DE | Mietzins | — |
| Taux d'effort en DE | Mietzinsbelastung | — |
| Comptable / fiduciaire en DE | Treuhänder | — |
| Scène ou avatar IA (texte du post) **[audit]** | « Scène fictive générée par IA » | « Fiktive Szene, mit KI erstellt » |
| Voix seule générée par IA | « Voix off générée par IA » | « KI-generierte Stimme » |
| Messagerie style G | « Conversation fictive » (à l'écran) | « Fiktiver Chat » |

### 2.2 Formulations exactes à reprendre

- Dépenses : « Payé / À payer » · DE « Bezahlt / Offen ».
- Export : « prépare un fichier pour Banana et Crésus » · DE « bereitet eine Datei für Banana Buchhaltung und Crésus vor ».
- Candidatures : « le candidat retenu devient locataire, sans ressaisie ».
- IA : « Vous vérifiez, vous validez : rien n'est enregistré sans vous. »
- Drives : OneDrive, Dropbox, Google Drive.
- Public : « propriétaires privés qui gèrent eux-mêmes leurs biens » et « petits gestionnaires immobiliers ».

### 2.3 Interdits (machine)

Le bloc ci-dessous est lu tel quel par `outils/audit-lot.py`. `bloquant` = le post ne part pas ; `alerte` = à justifier par la relectrice.
`fonctions` limite la règle à certaines fonctions de `01`. `sauf` = la règle ne s'applique pas si la phrase contient ce motif.

```yaml
lexique:
  - { motif: '\brégies?\b', niveau: bloquant, raison: "Gestorent est un logiciel, pas une régie" }
  - { motif: '\bgérances?\b', niveau: bloquant, raison: "« gérance » interdit (Gestorent, 4e palier, public)" }
  - { motif: '\bVerwaltungen?\b', casse: true, niveau: bloquant, raison: "4e palier : « für kleine Immobilienverwalter »" }
  - { motif: '®', niveau: bloquant, raison: "marque en cours d'enregistrement" }
  - { motif: 'kDrive', niveau: bloquant, raison: "drives : OneDrive, Dropbox, Google Drive" }
  - { motif: '\b(Bexio|Abacus|AbaNinja)\b', niveau: bloquant, sauf: 'bientôt|demnächst|bald', raison: "pas encore disponible : « bientôt » seulement" }
  - { motif: '\bse connecte|\bconnecté à|\bconnexion directe|verbindet sich|direkt verbunden|Direktanbindung', niveau: bloquant, raison: "Gestorent prépare un fichier" }
  - { motif: "\\b(en|d'un|d’un)( (1|un|seul))? clic\\b|\\b1 clic|per Klick|mit einem Klick|\\bin 1 Klick", niveau: bloquant, raison: "non vérifiable" }
  - { motif: '\b(en|in) \d+ ?(min|minutes|Min\.?|Minuten)\b', niveau: bloquant, raison: "durée non vérifiable" }
  - { motif: 'temps réel|Echtzeit|\bsofort\b|instantan', niveau: bloquant, raison: "non vérifiable" }
  - { motif: 'automatiquement|automatisch', niveau: bloquant, fonctions: [candidatures, contrat_bail_pdf], raison: "le bail ne se crée pas depuis la candidature" }
  - { motif: 'automatiquement|automatisch', niveau: alerte, raison: "vérifier que c'est exact dans l'app" }
  - { motif: 'son bail se crée|bail se crée|Mietvertrag wird (automatisch )?erstellt', niveau: bloquant, fonctions: [candidatures], raison: "fonction inexistante" }
  - { motif: 'dossiers? vérifiés?|geprüfte (Dossiers|Bewerbungen)', niveau: bloquant, raison: "Gestorent ne vérifie pas les dossiers" }
  - { motif: '\b1 (bien|logement|lot|Objekt|Mietobjekt|Liegenschaft)\b|\bune? (seul )?(bien|logement)\b gratuit', niveau: bloquant, raison: "unité : 1 location / 1 Vermietung" }
  - { motif: 'Plusieurs biens|Mehrere (Objekte|Mietobjekte|Liegenschaften)\?|\b\d+ (Objekte|Mietobjekte)\b', niveau: bloquant, raison: "unité : locations / Vermietungen" }
  - { motif: '\bMiete\b', casse: true, niveau: bloquant, langue: de, raison: "Mietzins" }
  - { motif: 'Tragbarkeit', niveau: bloquant, raison: "Mietzinsbelastung" }
  - { motif: 'ß', casse: true, niveau: bloquant, raison: "Schweizer Hochdeutsch : ss" }
  - { motif: '\breçue?s?\b|\berhalten\b', niveau: bloquant, fonctions: [depenses], raison: "l'écran dit Payé / À payer" }
  - { motif: 'conforme (au|à la|à 100)|adaptée?s? au droit|loyer (initial )?nul|ne prenez plus (ce|de) risque|vous protège|nLPD garantie|conforme (à la )?nLPD|DSG-konform|rechtskonform|rechtssicher|gesetzeskonform', niveau: bloquant, raison: "promesse juridique" }
  - { motif: 'selon disponibilité|sofern verfügbar|si disponible', niveau: bloquant, raison: "clause des cantons exacte" }
  - { motif: 'Essai Pro|Pro-Test|\bdès CHF (59|99)|\bab CHF (59|99)', niveau: bloquant, raison: "palier et prix fixes" }
  - { motif: 'petites? gérances?|kleine Verwaltungen', niveau: bloquant, raison: "petits gestionnaires immobiliers" }
  - { motif: 'Gestorentt|Gestoren\b|Gestorrent', niveau: bloquant, raison: "faute de frappe" }
  - { motif: 'gestorent\.ch/(en|fr|it)\b', niveau: bloquant, raison: "liens : gestorent.ch et gestorent.ch/de" }
  - { motif: '\(fictif\)|\(fiktiv\)', niveau: bloquant, raison: "jamais de « (fictif) » visible" }
  - { motif: "j'utilise|je me sers de|ich (benutze|nutze|verwende)", niveau: bloquant, raison: "jamais de faux témoignage" }
  - { motif: '\b(clients?|utilisateurs?|propriétaires) (nous font confiance|satisfaits)|\b\d[\d\x27 ]* (clients|utilisateurs|Kunden|Nutzer)\b', niveau: bloquant, raison: "aucun chiffre client ni avis" }
  - { motif: 'Buchhalter', niveau: alerte, raison: "dire Treuhänder" }
  - { motif: 'Gérance Exemple', niveau: bloquant, raison: "nom de démonstration, jamais dans un texte" }
  - { motif: 'notification push|Push-Nachricht', niveau: bloquant, raison: "pas de push sur téléphone" }
  - { motif: '#fyp|#foryou|#viral', niveau: bloquant, raison: "hashtags génériques" }
```

### 2.4 Ton

Vouvoiement, phrases courtes, chiffres en CHF (`CHF 25.–`), aucun superlatif, aucun point d'exclamation. On attaque Excel et le classeur, jamais la personne. Accroche **concrète** (une situation du propriétaire : « Le locataire du 2e a payé son loyer ? »), jamais générique.

### 2.5 Pas de point final **[audit]**

Décidé par Gabriel le 28.12.2026, FR et DE, textes et écrans.

- **Pas de point au bout d'une ligne ou d'un paragraphe** : textes des posts, légendes TikTok, bloc d'offre, mentions IA, textes alternatifs, titres, cartes, sous-titres, bulles de messagerie, écran final.
- Le point **reste entre deux phrases d'un même paragraphe** : « Vous relisez. Vous signez et envoyez vous-même ».
- « ? » et « ! » restent (le « ! » reste rare, § 3.2).
- La **voix off garde tous ses points** (`voix_off`, `01 › cta › voix`) : ils règlent les pauses. C'est la seule différence avec le sous-titre.
- Fiche Google : un seul paragraphe qui finit par le lien, donc ses phrases gardent leur point.

---

## 3. Contraintes chiffrées

### 3.1 Textes **[audit]**

| Élément | Règle |
|---|---|
| Titre YouTube | ≤ 60 caractères espaces compris, mot-clé en tête, se termine par ` \| Gestorent` |
| Titre TikTok | obligatoire (sinon Metricool refuse) = titre YouTube sans ` \| Gestorent` |
| Émojis | ≤ 2 par post |
| Hashtags | 3 à 5, CamelCase (`#DroitDuBail`), dans la langue du post, dont 1 de mot-clé ; aucun générique |
| Lien | FR `gestorent.ch`, DE `gestorent.ch/de` (fiche Google : `https://…`) |
| Accroche | mot-clé du thème dans les 2 premières lignes |
| Texte alternatif | sur chaque image, langue du post, **rédigé d'après le média final** (-v2) |
| Fiche Google | ≤ 1500 caractères, sans hashtags, lien en `https://` |
| Tags YouTube | alignés sur le texte final (aucune fonction retirée) |

### 3.2 Vidéos (9:16, 1080×1920) **[audit]**

| Format | Durée | Structure |
|---|---|---|
| Publication (diapos) | 14 à 29,5 s | 5 écrans ; voix Vivienne ou autre selon § 4 |
| Reel choc / messagerie | 8 à 11,5 s | accroche lisible dès la 1re seconde |
| Histoire IA / avatar / présentation H | 12 à 29,5 s **strict** | 4 plans de 4 à 5 s + capture 4 s + fin 4 s |

- Jamais accélérer une voix pour tenir la durée : on raccourcit le texte. Vitesse **1.0x**.
- **Ponctuation des titres et cartes** (Reels choc, écrans des diapos) : **jamais de point final** sur un titre, une carte ou un texte court à l'écran (« SON SUIVI », jamais « SON SUIVI. ») ; même règle partout ailleurs, sous-titres compris (§ 2.5) ; le **?** reste permis sur une question d'accroche (« VOUS GÉREZ POUR D'AUTRES ? ») ; le **!** reste rare : seulement s'il est vraiment utile, jamais deux dans un même post, et jamais s'il alourdit. (Gabriel, 15.12.2026 ; étendu le 28.12.2026)
- **Sous-titres** : ≤ 38 caractères par ligne, 2 lignes au plus, phrase complète, **sans point au bout** (§ 2.5) ; zone de sécurité : 100 px sur les côtés, 180 px en haut, 260 px en bas. Aucune lettre au bord de l'image. **[audit]** sur les champs texte.
- **Sur-titre** « Avec Gestorent » / « Mit Gestorent » : **un seul écran** (le 2e). Jamais sur les écrans suivants. « Suisse » / « Schweiz » une fois à l'écran au plus. **[audit]**
- **Synchronisation** : chaque écran apparaît quand la voix en parle ; l'ordre des écrans suit l'ordre de la voix.
- **Fin** : un seul écran final, logo + bloc `ecran` du CTA + **bouton terracotta (#A85E37) « gestorent.ch »** (DE « gestorent.ch/de »), jamais le site en texte simple.
- Pas de flash noir, pas de transition au noir avant la fin : fondu direct.
- Logo net au début et à la fin ; sur une scène IA, poser le logo sur un fond uni (jamais sur un logo généré).

### 3.3 Captures dans les vidéos et les visuels

- Uniquement les fichiers de `01 › captures.valides` (et `recadrage_obligatoire` après recadrage), **dans la langue de la vidéo**. **[audit]** sur les noms de fichier.
- Largeur à l'écran ≥ 85 % (≥ 920 px sur 1080) ; dans une bulle de messagerie : **gros plan** recadré sur la zone utile (ex. les cartes « loyers encaissés »), entière et lisible.
- Fonction sans capture (`capture_dispo: false`) : on suit `alternative_visuelle`. Jamais d'image approchante (ex. un loyer plein sous « au prorata »).
- Jamais d'interface générée par IA, jamais de ligne inventée, de nom d'entreprise réelle, de « (fictif) », de bandeau « Lecture seule ».

### 3.4 Variété (rotation) **[audit]**

- Pour un même format, **thème visuel**, **style vidéo** et **voix** changent d'un jour à l'autre. Le Reel et l'histoire d'un même jour n'ont pas le même style.
- Une même `fonction_id` : une fois par jour au plus (tous formats confondus), jamais deux jours de suite.
- Un même couple `(fonction_id, angle)` ne revient pas avant **42 jours** (6 semaines, tous formats). *Choix modifiable dans `outils/audit-lot.py` (`JOURS_REPOS`).*
- Les 8 angles : `douleur` (le problème du propriétaire) · `methode` (comment l'app le fait) · `saison` (échéance du calendrier) · `controle` (vous gardez la main) · `calcul` (un exemple chiffré fictif) · `erreur` (l'erreur fréquente évitée) · `avant_apres` (classeur → app) · `question` (FAQ d'un propriétaire). 30 fonctions × 8 angles = 240 couples, de quoi tenir 21 posts par semaine.
- Thèmes visuels : `chocolat` · `clair` · `terracotta` · `capture`. Styles : A à H, `choc`, `histoire` (voir `03`).

### 3.6 TikTok **[audit]** sur `texte_tiktok`

Décidé par Gabriel le 19.12.2026 : chaque format a sa légende TikTok, `texte_tiktok` (FR et DE), publiée sur TikTok à la place de `texte`. Les autres réseaux gardent `texte`.

| Élément | Règle |
|---|---|
| 1re ligne | l'accroche seule, ≤ 70 caractères (ce qui se lit avant « plus »), une situation concrète du propriétaire avec le mot-clé |
| Corps | 1 à 2 phrases utiles, avec les formulations de `01 › dire` ; aucune pub creuse |
| Question | une question ouverte qui invite à commenter (« Et vous, vous suivez ça comment aujourd'hui ? »), jamais un faux témoignage |
| Offre | le même bloc `cta` que `texte`, copié caractère pour caractère, puis le lien |
| Mentions | mêmes mentions IA que `texte` (§ 2.1), mention légale comprise |
| Hashtags | 3 à 5, CamelCase, ciblés propriétaires suisses : le mot-clé du thème + `#ProprietaireSuisse #Bailleur #ImmobilierSuisse` (DE : `#VermieterSchweiz #Vermieter #ImmobilienSchweiz`) ; jamais `#fyp`, `#foryou`, `#viral` |
| Longueur | ≤ 600 caractères, ≤ 2 émojis |

- **Les 2 premières secondes** de la vidéo montrent l'accroche (question ou chiffre écrit en grand) : c'est déjà la règle des Reels choc et messagerie (§ 3.2), elle vaut aussi pour la 1re diapo et le 1er plan d'une histoire.
- **Sons** : un compte TikTok d'entreprise ne peut utiliser que la bibliothèque de musique commerciale de TikTok. Nos vidéos gardent leur musique (synthétisée par nos outils, libre de droits) ; un son tendance s'ajoute seulement à la main dans TikTok, depuis cette bibliothèque.
- **Commentaires** : répondre aux questions sous les vidéos, en vidéo quand la réponse est utile à d'autres (geste manuel dans l'app TikTok, pendant la relecture du jour).
- **Publicité payante** : jamais sans l'accord écrit de Gabriel sur le budget.

### 3.5 Rythme et formats par réseau

Décidé par Gabriel le 20.12.2026, dès le lot du 30.12.2026 : **un format par jour, en FR et en DE**. Par semaine : 3 Reels, 3 histoires, 1 publication (lundi, mercredi ou vendredi). Mesure à l'origine : à 6 contenus par jour et par réseau, les vues Instagram sont passées de 1 028 à 367 d'une semaine à l'autre et les réseaux n'ont amené que 3 inscriptions sur 17 en 28 jours.

| Réseau | Jours | Par semaine et par langue |
|---|---|---|
| Instagram, TikTok | tous les jours | 7 |
| LinkedIn, Facebook | lundi, mercredi, vendredi | 3 |
| YouTube (Short) | mardi, jeudi, samedi | 3 |
| Fiche Google | mercredi | 1 |

Chaque jour du lot porte ces réseaux dans `reseaux` (`instagram`, `tiktok`, `linkedin`, `facebook`, `youtube`, `google`). La programmation ne crée de post que sur ces réseaux. **[audit]**

Selon le format :

| Réseau | Publication | Reel / histoire |
|---|---|---|
| LinkedIn, Facebook | image 1080×1350 | vidéo 9:16 |
| Instagram | vidéo 9:16 (Reel) | vidéo 9:16 |
| TikTok | vidéo 9:16, légende `texte_tiktok` (§ 3.6) | idem |
| YouTube | Short 9:16, titre, `madeForKids: false` | idem |
| Fiche Google | texte | Reel FR en « photo » ; histoire en texte |

---

## 4. Voix et prononciation

### 4.1 Qui a le droit de dire quoi

| Voix | Dit « Gestorent » / « gestorent point c h » ? | Dit le CTA (`voix`) ? |
|---|---|---|
| **Vivienne** (Azure `fr-FR-VivienneMultilingualNeural`, phonème « Gestorent » essai 5), FR et DE | **oui, la seule** | oui |
| Voix Gemini TTS (Kore, Charon, Puck, Leda, Aoede…) | **jamais** (nom et site à l'écran seulement) | oui, sans le nom ni le site |
| Voix d'un avatar IA | **jamais** | oui, sans le nom ni le site |

- Un avatar parle en **présentateur**, jamais en client. Bandeau « Présentatrice / Présentateur virtuel · IA » (DE « Virtuelle Moderatorin / Virtueller Moderator · KI ») tout le temps qu'il parle.
- Varier les voix d'un jour à l'autre ; Vivienne pas tous les jours.
- Mettre l'offre (`01 › cta › voix`) dans la voix off quand la voix le permet.

### 4.2 Écriture des scripts de voix (dictionnaire) **[audit]** sur `voix_off`

| Écrit à l'écran | À écrire dans le script TTS |
|---|---|
| PPE | `P.P.E.` (jamais « PPE » collé : la voix dit « peup ») |
| camt.053 | FR `camte` · DE `kamt` |
| IPC | `I.P.C.` |
| QR-facture / QR-Rechnung | FR `Q.R. facture` · DE `Q.R. Rechnung` |
| CHF 25.– | FR `vingt-cinq francs` · DE `fünfundzwanzig Franken` (chiffres en toutes lettres) |
| 30 jours / 30 Tage | `trente jours` / `dreissig Tage` |
| Banana (DE) | `Banana Buchhaltung` |
| gestorent.ch | `gestorent point c h` / `gestorent punkt c h` (Vivienne seulement) |
| LTV | `L.T.V.` |
| Gestorent | rester sur « Gestorent » ; g doux partout (« Jéstorent », comme dans « gestion »). L'outil envoie FR `Jéstorènte` · DE `Schestorent` (« -ent » seul se lit « an ») ; Vivienne garde son phonème, qui dit déjà ce g doux |
| Business | rester sur « Business » ; l'outil envoie FR `Bizness` · DE `Bizzness` |

- Une phrase = une idée. **Micro-pause de 0,3 s** entre les phrases ; articuler (« rattachée », « trente »).
- Phrase finale claire et complète (jamais une fin coupée ou une voix plus courte que la vidéo).

---

## 5. Plans vidéo générés par IA (`omni.py`)

- Toujours dans le prompt : `no text, no words, no letters, no logos, no watermark, no app interface on screen, no selfie`.
- Photographier un document : `holding smartphone with back camera pointing down at a paper invoice on a table` (jamais téléphone tourné vers le visage).
- Éviter : vapeur ou fumée, objets qui flottent (anse de tasse), écrans d'ordinateur lisibles, logos ou marques, mains déformées. Plans de 4 à 5 s, une action par plan.
- Au montage, **couper** tout artefact (logo fantôme ou déformé, vapeur figée, anse flottante, flash noir) quitte à raccourcir le plan.
- Mention à l'écran pendant les plans : « Scène fictive · IA » / « Fiktive Szene · KI ». Dans le texte : § 2.1. Case « contenu généré par IA » cochée (Instagram `isAiGenerated`, TikTok `isAigc`, YouTube `isAiGeneratedContent`) pour scène IA, avatar ou voix IA ; non cochée pour un Reel choc ou une messagerie sans IA.
- Personnages : fictifs, profils variés (âge, genre, couple), jamais deux jours de suite le même profil ; enfants de dos ou de loin ; aucune personne réelle reconnaissable.
- Une reprise au plus par plan ; au-delà, simplifier le plan. Noter `secondes_ia` au journal.

---

## 6. Identité visuelle (résumé ; référence complète : `kit-liliane/charte/brand-playbook.md`, ce fichier prime)

| Nom | Hex | Rôle |
|---|---|---|
| Chocolat | `#3D2410` | encre, fonds sombres |
| Caramel | `#C4754A` | accent (surtitres), jamais en texte courant |
| Terracotta | `#A85E37` | boutons, dont le bouton final « gestorent.ch » ; texte blanc dessus |
| Pêche | `#F5C5A3` | fonds doux (style H) ; texte chocolat |
| Crème | `#FAF8F4` | fond clair |
| Ivoire | `#F1E8DB` | texte sur fond chocolat |

- Thèmes visuels des publications : `chocolat` (fond chocolat, texte ivoire) · `clair` (fond crème, texte chocolat) · `terracotta` (fond terracotta, texte blanc) · `capture` (capture du compte démo dans un cadre de marque).
- Polices : Bricolage Grotesque 400/600 (titres) ; Instrument Sans 400/500/600 (textes) ; JetBrains Mono (montants `CHF 1'850.00`, dates `21.09.2026`). Le logo ne se retape jamais.
- Logos (`kit-liliane/charte/logos/`) : `gestorent-logo-horizontal.svg` sur fond clair, `…-sombre.svg` sur fond sombre ; SVG de préférence ; jamais déformé, recoloré, ombré. Logo sur chaque image, au début et à la fin de chaque vidéo. Contraste du texte ≥ 4.5:1.
