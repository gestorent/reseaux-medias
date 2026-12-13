# Ce que Gestorent fait vraiment

Relevé du 08.12.2026 dans le code de l'application (vitrine gestorent.ch en production). On ne publie que ce qui est dans cette liste et visible sur gestorent.ch. En cas de doute, la vitrine fait foi : https://gestorent.ch (FR) et https://gestorent.ch/de (DE).

## 1. Prix et offre

| Palier (FR / DE) | Prix TTC par mois | Locations | Ce qu'il ajoute |
|---|---|---|---|
| Découverte / Entdecken | **gratuit, sans limite de durée** | 1 | Le produit entier sur un bien : loyers et QR-factures, rapprochement bancaire, rappels, dépenses, hypothèques, documents, baux, IA, état des lieux de base |
| Pro | CHF 25.– | jusqu'à 10 | Décomptes de charges, dossiers de location (candidatures), état des lieux complet (photos, signatures, comparaison entrée/sortie) |
| Business | CHF 59.– | 30 incluses, puis CHF 0.50 par location | Plusieurs sociétés propriétaires, écritures comptables |
| 4e palier (en public : « pour les petits gestionnaires immobiliers ») | CHF 99.– | 50 incluses, puis CHF 0.50 par location | Mandats pour le compte de propriétaires, connecteurs comptables (Banana, Bexio, Abacus/AbaNinja, Crésus) |

- **Essai gratuit de 30 jours, sans carte bancaire.** Ensuite, une location reste gratuite sans limite de durée ; au-delà, dès CHF 25.– par mois, sans engagement.
- Phrase validée de la vitrine (FR) : « Une seule location ? Gestorent est gratuit, sans limite de durée. »
- Phrase validée (DE) : « Danach bleibt eine Vermietung gratis, ohne zeitliche Begrenzung; darüber ab CHF 25.– pro Monat, ohne Mindestlaufzeit. »
- L'unité qu'on compte est la **location en cours** (un bail en vigueur), jamais « bail » ni « logement ».
- ⚠ Le 4e palier s'appelle « Gérance » dans l'app, mais **jamais « Gérance » ni « Verwaltung » dans un post** (décision de Gabriel du 07.12.2026).

Pour revérifier avant un lot : dans le dépôt `gestorent/gestorent-app`, `src/lib/plans.ts` (prix), `src/lib/billing/trial.ts` (durée d'essai), `messages/fr.json` et `messages/de.json`, section `marketing` (formulations). Si tu n'as pas accès à ce dépôt, lis la page Tarifs de gestorent.ch.

## 2. Les fonctions (formulations de la vitrine)

- **Biens et propriétaires** : appartements, immeubles, PPE, parkings. En nom propre ou par une société ; plusieurs propriétaires dès Business.
- **Baux et locataires** : un bail par bien, cotitulaires et garants. Le délai de congé est surveillé.
- **Contrat de bail à loyer** : habitation ou locaux commerciaux, généré en PDF avec ses conditions générales. Vous le relisez, le signez et l'envoyez vous-même.
- **Candidatures** : lien public, formulaire guidé, pièces cochées, taux d'effort affiché. Le candidat retenu devient locataire sans ressaisie.
- **États des lieux** : pièce par pièce, avec photos et signatures (Pro et plus). L'état des lieux de sortie reprend celui d'entrée.
- **Loyers et QR-factures** : les échéances se créent seules. Une facture par locataire, prorata au jour.
- **Hausse de loyer** : sur la fiche d'un bail, « Avis de hausse » calcule la part due au taux de référence et à l'IPC, puis prépare l'avis de majoration sur la formule officielle, dans les cantons dont la formule est disponible dans Gestorent. Vous relisez, signez et envoyez l'avis vous-même.
- **Avis de fixation du loyer initial** : sur la formule officielle, dans les cantons dont la formule est disponible, prêt à signer.
- **Congé sur formule officielle** : Gestorent remplit la formule du canton quand elle est disponible. L'envoi reste votre geste.
- **Relevés bancaires** : déposez le relevé de votre e-banking (fichier camt.053/054) : chaque versement est rattaché à son bail.
- **Relances et mise en demeure** : trois niveaux réglables, délais de l'art. 257d CO suivis jusqu'au bout. Chaque envoi est validé par le propriétaire.
- **Décomptes de charges** (Pro et plus) : la répartition s'affiche avant l'enregistrement, aux millièmes ou au compteur.
- **Dépenses** : par bien ou par société, ponctuelles ou récurrentes.
- **Hypothèques** : tranche par tranche, avec le taux moyen. Une alerte 12, 6 et 3 mois avant chaque échéance.
- **Accueil** : valeur, dette, taux d'endettement (LTV), rendement et trésorerie, pour l'ensemble des biens ou société par société.
- **Documents et archives** : les factures, quittances et décomptes sont rangés dans **votre propre drive** (OneDrive, Dropbox ou Google Drive), un dossier par bien. Jamais kDrive.
- **Plusieurs utilisateurs** : conjoint, comptable ou gérant, quatre rôles.
- **Exports comptables** : CSV ou classeur, par société et par période, pour la fiduciaire.
- **Sécurité** : double authentification obligatoire pour tous les comptes.
- **Notifications** : un paiement en retard s'annonce par e-mail et dans le centre de notifications de l'app (pas de notification push sur téléphone).

## 3. La Suisse, l'IA et les données

- L'application, la base de données et les documents produits sont **hébergés en Suisse**. Les e-mails partent d'un serveur suisse.
- **IA suisse** : elle tourne chez Infomaniak, à Genève. Elle lit les documents déposés (factures, pièces, décomptes PPE) et propose montant, catégorie et nom de fichier. **Rien n'est enregistré sans votre validation.** Elle est désactivée par défaut et s'active avec l'accord du titulaire du compte.
- QR-facture (QRR ou SCOR choisi d'après le compte bancaire), camt.053/054, art. 257a-d CO, hypothèques par tranches, CHF et EUR.
- Écrans en français, allemand, anglais et italien. Les courriers aux locataires sont en français pour l'instant.
- Notre équipe ne voit ni les locataires ni les loyers des clients : chaque compte est cloisonné.

## 4. Ce qu'on ne dit pas

- « régie », « gérance » pour décrire Gestorent (c'est un logiciel) ; le symbole ® ; « conforme à 100 % », « vous protège de… ».
- Un nombre d'utilisateurs, un avis, un témoignage, un chiffre client, une comparaison nommée avec un concurrent.
- Une fonction absente de cette liste ou de la vitrine (par exemple une connexion bancaire directe : elle n'est pas en service).
- Pour les formules officielles : toujours « dans les cantons dont la formule est disponible dans Gestorent », et le propriétaire relit, signe et envoie lui-même.
