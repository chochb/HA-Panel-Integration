# Écran de veille

Quand personne ne touche l’écran, il affiche une horloge, des photos ou une page du tableau de bord. Un toucher ramène le tableau de bord.

![Écran de veille avec horloge, rendez-vous, météo et lecture](../images/wiki/a/a-saver.webp)

1. **Horloge**, ici analogique ; à régler sous *Contenus › Horloge*.
2. **Rendez-vous et tâches** : rendez-vous et tâches ouvertes des calendriers et listes choisis.
3. **Météo** avec la date ; la même météo choisit la photo assortie.
4. **Lecture** : ce qui est en cours, avec la pochette.
5. **Photos** en arrière-plan, ici une photo météo. Sinon : noir ou une vue du tableau de bord.

## Mise en place

![Zone Écran de veille dans HA Panel](../images/wiki/saver-setup.fr.jpg)

1. **HA Panel** dans la barre latérale de HA › choisir l’écran › zone **Écran de veille**.
2. Activer l’**Écran de veille**.
3. Choisir l’**Arrière-plan** : **Noir**, **Photos** ou **Vue du tableau de bord**. Quand il démarre et sa luminosité : **Écran**.
4. **Aperçu › Voir** fait construire l’écran de veille en arrière-plan et renvoie une image. Rien n’est enregistré.

![Carte Contenus de la zone Écran de veille](../images/wiki/saver-content.fr.jpg)

Ce qu’il affiche se règle dans la carte **Contenus** : toucher **Modifier** sur une ligne pour **Horloge**, **Météo**, **Infos**, **Lecture**, **Rendez-vous et tâches**.

## Cas typiques

| Je veux … | Réglage |
|---|---|
| la météo extérieure en image | *Photos* › Photos › **Météo**, *Météo animée* activée |
| des boucles vidéo calmes comme un économiseur de TV | Photos › **Ambiance** (clé Pixabay gratuite) |
| des photos de nature ou de ville | Photos › **Sujet** (clé Pixabay gratuite) |
| mes propres photos (médias HA, Immich, Google Photos) | Photos › **Personnelles** › dossiers médias |
| des caméras au repos | Photos › **Entités image** (jusqu’à 8, en alternance ou en grille) |
| rendez-vous et tâches | Contenus › **Rendez-vous et tâches** |
| grande pochette et commandes pendant la musique | Contenus › **Lecture** › *Grande vue* › *Vue « Lecture en cours »* |
| l’écran de veille depuis une automatisation | `switch.<écran>_screensaver` activé (maintenu, voir [Pilotage de l’écran](Screen.md)) |

Sur l’écran de veille : glisser à gauche/droite = photo suivante/précédente, vers le haut = tableau de bord, vers le bas = écran éteint, double appui = pause. À modifier sous **Appuyer et balayer dans l'économiseur**.

## En détail

<!-- help:screensaver -->
<details><summary>Écran de veille</summary>
<a id="screensaver"></a>

Après le délai, l'écran de veille remplace le tableau de bord. *Arrière-plan* : **Noir** (horloge et infos sur noir), **Photos** (horloge et infos sur photos) ou une **Vue du tableau de bord** atténuée. Un contact ramène au tableau de bord.

*Météo* vaut pour tout l'écran de veille : infos météo, photos météo et météo animée. *Météo animée* fait jouer la météo derrière une vitre. *Aperçu › Voir* fait construire l'écran de veille de façon invisible et envoie une image ; *Toutes les photos* montre les photos parmi lesquelles il choisit.

Quand l'écran de veille démarre, sa luminosité et quand l'écran s'éteint ensuite : zone **Écran**.

</details>
<!-- /help:screensaver -->

<!-- help:photos -->
<details><summary>Photos</summary>
<a id="photos"></a>

![Carte Photos](../images/wiki/saver-photos.fr.jpg)

Les photos viennent d’**une** source :

| Source | Affiche |
|---|---|
| Météo | des photos adaptées au temps actuel (photos HA Panel ou Pixabay), au choix avec météo animée |
| Sujet | des photos Pixabay sur les thèmes choisis : nature, paysage, montagnes, mer, forêt, fleurs, ville, ciel |
| Personnelles | dossiers médias de HA (aussi Immich ou Google Photos via HA) ; URL d’image sous *Photos* |
| Entités image | jusqu’à 8 entités `image.` / `camera.`, en alternance ou en grille |
| Ambiance | boucles vidéo et/ou images fixes (nuages, mer, forêt, montagnes, vues aériennes, ciel étoilé, espace, cascade) |

**Changement d’image** : après un délai, au changement de moment de la journée, au changement de météo, combinables librement. Sans déclencheur, la première photo reste. **Aperçu › Toutes les photos** montre les photos parmi lesquelles l’écran choisit, avec la raison (météo, moment, saison, sujet).

</details>
<!-- /help:photos -->

<!-- help:contents -->
<details><summary>Contenus</summary>
<a id="contents"></a>

Une ligne par contenu avec un résumé ; **Modifier** ouvre ses réglages : *Horloge*, *Météo*, *Infos* (entités d'information), *Lecture*, *Rendez-vous et tâches*. Les lecteurs multimédias n'apparaissent que pendant la lecture.

*Activités en direct* affiche aussi minuteurs et processus en cours dans l'écran de veille (*Une seule ligne*, *Icône du mode*). *Mode et utilisateur* indique si le symbole de *Utilisateurs et modes › Sur l'écran* apparaît dans l’écran de veille ; il se règle là-bas (*Modifier* ouvre l’onglet *Écran de veille* : afficher, position, placement, taille, toucher). *Position et taille › Réinitialiser* rétablit la valeur par défaut. *Protection anti-marquage* déplace le contenu chaque minute (OLED uniquement).

</details>
<!-- /help:contents -->

<!-- help:touch -->
<details><summary>Appuyer et balayer dans l'économiseur</summary>
<a id="touch"></a>

*Gestes* (par défaut) : balayer à gauche/droite = photo suivante/précédente, haut = tableau de bord, bas = écran éteint, double toucher = pause. Ils sont maintenant dans la liste commune des gestes : **Balayer et double toucher › Gestes et touches**. L’économiseur y a toutes les actions (aussi vue, entité, script) et les glissements à 2 ou 3 doigts ; « Événement seul » signale le geste par son nom à l’entité *Geste*.

*Appui sur la météo*, *Toucher la lecture* et *Appui sur une activité en direct* définissent l'effet d'un appui sur ce contenu. Un appui ailleurs termine l'écran de veille.

</details>
<!-- /help:touch -->

<details>
<summary>Météo animée derrière la vitre</summary>

![Couches de l’arrière vers l’avant](../images/wiki/help/glass.fr.svg)

Avec la source *Météo* (aussi *Ambiance*, sans réfraction), l’image est faite de quatre couches : **photo** (teintée selon la météo) › **météo en profondeur** (pluie, neige, éclairs, brouillard, soleil, étoiles) › **vitre** avec gouttes, cristaux ou poussière › **horloge et infos**.

| | | |
|---|---|---|
| ![Ensoleillé](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/sunny.webp) Ensoleillé | ![Partiellement nuageux](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/partlycloudy.webp) Partiellement nuageux | ![Nuageux](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/cloudy.webp) Nuageux |
| ![Pluie](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/rainy.webp) Pluie | ![Averse](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/pouring.webp) Averse | ![Orage](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/lightning-rainy.webp) Orage |
| ![Neige](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/snowy.webp) Neige | ![Grêle](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/hail.webp) Grêle | ![Brouillard](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/fog.webp) Brouillard |
| ![Venteux](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/windy.webp) Venteux | ![Nuit claire](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/clear-night.webp) Nuit claire |  |

Les écrans faibles (Android 8, p. ex. Shelly X2) dessinent moitié moins de particules. Les photos du dépôt qui montrent déjà des gouttes sur une vitre sont sautées pendant l’animation.

</details>

<details>
<summary>Moment de la journée et photos personnelles</summary>

![Étapes de la journée](../images/wiki/help/phases.fr.svg)

La journée suit le soleil en 6 étapes : nuit, aube, lever du soleil, jour, coucher du soleil, crépuscule. Avec *Au changement de moment de la journée*, les photos changent avec l’étape.

**Photos personnelles selon le moment** : les placer dans des sous-dossiers (un niveau) ou nommer les fichiers avec un mot d’étape, p. ex. `Sunrise`, `Day`, `Sunset`, `Night` (les mots dans les autres langues du panneau marchent aussi ; *Morning* = lever, *Evening* = coucher). Les étapes manquantes se rabattent sur la plus grossière, puis sur les photos sans mot d’étape.

**Saison et région** (Pixabay, activé par défaut) : pas de neige en été, pas de palmiers en Europe centrale ; inversé dans l’hémisphère sud. **L’image actuelle ne convient pas** masque définitivement une photo Pixabay. Les photos HA Panel sont CC0 ([crédits](https://github.com/chochb/HA-Panel/blob/main/weather/CREDITS.md)).

**Ambiance** : *Contenu* mélangé, vidéos ou images fixes ; *Suivre la météo* choisit des scènes selon le temps et le moment ; *Qualité vidéo* Automatique = 720p sur les écrans faibles, sinon 1080p. HA télécharge les fichiers une fois (jusqu’à 1,5 Go) et les sert lui-même.

</details>

<details>
<summary>Horloge</summary>

| Réglage | Options |
|---|---|
| Style | numérique, analogique, à volets, murale, horloge en mots (allemand/anglais), horloge M3, clock-weather, grande et grasse avec la couleur de la photo, minimale empilée |
| Apparence | police (système, fine, serif, monospace, condensée, arrondie), couleur (automatique ou fixe), secondes, date |

</details>

<details>
<summary>Météo et station météo</summary>

Contenus › **Météo** : l’entité météo pour la photo, l’animation et les prévisions. En option, les capteurs de votre **station météo** :

| Capteur | Effet |
|---|---|
| Température | remplace la température du service |
| Humidité | affichée à côté |
| Pluie | corrige la condition : sec → nuages au lieu de pluie ; pluie → pluie (capteur binaire ou intensité en mm/h, pas un cumul journalier) |

Tant qu’un capteur est indisponible, l’entité météo s’applique.

</details>

<details>
<summary>Rendez-vous et tâches</summary>

Autant de calendriers et de listes de tâches que souhaité par écran, chaque entrée avec symbole, titre et heure.

La fenêtre a cinq parties : *Calendriers et listes* (replié, **Modifier** affiche la sélection), *Durée d’affichage* (seulement les lignes qui correspondent aux sources choisies), *Par calendrier / liste* (une ligne par source, **Modifier** ouvre ses propres valeurs), *Apparence* et *Disposition*.

| Réglage | Effet |
|---|---|
| Afficher avant / après | combien de temps avant le début et après la fin une entrée s’affiche (par défaut 1 h avant) |
| Afficher jusqu'à | *Fin* ou *Début* de l’événement |
| Jours à l’avance | jusqu’où les rendez-vous sont chargés (par défaut 7) |
| Garder les tâches en retard | les tâches en retard restent jusqu’à ce qu’elles soient faites (activé par défaut) |
| Tâches sans date | désactivé par défaut |
| Par calendrier / liste | valeurs propres, aussi **Tous à venir** |
| Présentation | liste par jour, tuiles ou frise |
| Au toucher | fenêtre de détails (tâches avec **Terminé**), carte ou rien |

Une ligne dans la description change les durées pour une entrée : `[show -1d +2h]`, `[show always]` (allemand : `[anzeige -2t]`, `[anzeige immer]`).

</details>

<details>
<summary>Vue « Lecture en cours »</summary>

La fenêtre **Lecture** a trois onglets : *Les deux* (lecteurs, contenu et pochette – valables pour le widget et la grande vue), *Widget* (disposition de la petite ligne de l'écran de veille) et *Grande vue* (tout ce qui suit).

Pendant qu’un lecteur choisi joue, l’écran de veille montre une grande pochette, titre, artiste, progression et boutons.

| Réglage | Effet |
|---|---|
| Arrière-plan | *Couleur de la pochette* (dégradé) ou *Photo de l'écran de veille* (photo et météo derrière la vitre, *Assombrir le verre*, *Dégradé de la pochette*) |
| Position horloge / météo | en haut ou en bas, à gauche, au centre ou à droite |
| Mode et utilisateur | état seulement ; se règle dans *Utilisateurs et modes › Sur l'écran*, onglet *Économiseur musical* (*Modifier* l’ouvre) : cercle à huit positions (pas au centre, réservé à la pochette), horloge, météo, pochette et badges en direct laissent la place ; badge dans la barre de badges ; désactivé par défaut |
| Activer automatiquement à la lecture | au début d’une lecture (écran allumé et non touché depuis 10 s), désactivé par défaut |
| Déclenché par / Seulement pour des applis | quels lecteurs ou applis (p. ex. Spotify sur Apple TV) l’affichent |
| Radio, playlist, album | station, playlist ou album sur la pochette en badge ou mini-pochette ; un toucher ouvre « Parcourir les médias » |

Toucher la pochette ouvre le lecteur ; toucher ailleurs termine l’écran de veille.

</details>

<details>
<summary>Vue du tableau de bord comme écran de veille</summary>

La page choisie reste visible, assombrie.

- **Le premier appui agit** (désactivé par défaut) : un appui sur une carte agit tout de suite et termine l’écran de veille. Désactivé : le premier appui ne fait que le terminer.
- **Météo sur la vitre** (désactivé par défaut) : la météo animée derrière la vitre par-dessus la page assombrie. Coûte un peu de performance sur les écrans faibles.

</details>

<details>
<summary>Luminosité, disposition, lisibilité</summary>

- **Luminosité en veille** : 0 = comme le tableau de bord.
- **Disposition** : la position et la taille de chaque contenu se règlent dans sa tuile (*Disposition*) ; *Contenus* › **Position et taille › Réinitialiser** rétablit l’état d’origine. **Protection anti-marquage** décale le contenu chaque minute (seulement pour OLED).
- **Lisibilité** : le fond derrière l’horloge et les infos s’adapte aux photos claires.
- **Changement d’image › Transition** : fondu, fondu avec zoom lent, coupe ; 200–5000 ms.

</details>
