# Marche à suivre — les accès de Liliane

À faire par Gabriel, une fois. Durée : environ 10 minutes. Liliane doit avoir un compte GitHub (gratuit) et donner son nom d'utilisateur.

## 1. GitHub : écriture sur `reseaux-medias`

1. Ouvrir https://github.com/gestorent/reseaux-medias/settings/access
2. **Add people** → saisir le nom d'utilisateur GitHub de Liliane → **Add to repository**.
3. Liliane reçoit un e-mail d'invitation et l'accepte (valable 7 jours).

Sur un dépôt de compte personnel, un collaborateur a toujours le droit d'écriture : c'est ce qu'il faut ici.

## 2. GitHub : `gestorent-app` — lecture seule impossible

GitHub ne permet pas de donner un accès en **lecture seule** à un dépôt privé d'un compte personnel : un collaborateur y a toujours le droit d'écriture (documentation GitHub, « Permission levels for a personal account repository »). Deux choix :

- **Recommandé : ne pas l'ajouter.** Tout ce dont elle a besoin (fonctions, prix, offre, captures) est dans `kit-liliane/`, et la vitrine gestorent.ch fait foi. Le kit se met à jour quand l'offre change.
- Sinon : passer les dépôts dans une organisation GitHub, qui offre le rôle « Read ». C'est un changement plus lourd (CI, accès, intégrations) à faire dans un chantier dédié.

## 3. Metricool : membre de l'équipe

Il faut un forfait Metricool **Advanced** (ou supérieur) : les forfaits Free et Starter n'ont qu'un seul accès.

Option la plus simple, un collaborateur limité à la marque Gestorent :
1. Dans Metricool, menu ☰ en haut à droite → **User management**.
2. **Add collaborator** → e-mail de Liliane → **Continue**.
3. Cocher la marque **Gestorent** et choisir un rôle qui permet de créer, modifier et programmer les publications (rôle **Editor**, ou un rôle personnalisé avec « Planner: Editing » et « Schedule and publish posts » ; vérifier avec **View permissions**).
4. **Add collaborator**. L'invitation expire au bout de 24 h (se renvoie depuis les « … » de sa ligne).

Liliane connecte ensuite le connecteur Metricool dans son propre Claude, avec son propre compte Metricool.

## 4. Le circuit (décidé le 08.12.2026)

La production automatique du dimanche reste dans le projet « SaaS Gestorent ». Liliane peut tout refaire elle-même depuis le projet « Réseaux Gestorent » : les outils et leurs clés vivent dans `~/Documents/gestorent-nuit/reseaux` sur le Mac (voir `outils/LISEZMOI.md`), sans le dépôt de l'app. Le Mac doit être allumé quand elle refait une vidéo.
