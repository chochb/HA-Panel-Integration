# Écran de veille

Quand personne ne touche l’écran, il affiche une horloge, des photos ou une page du tableau de bord. Un toucher ramène le tableau de bord.

![Écran de veille : horloge, photos, météo derrière la vitre](../images/screens/screensaver.jpg)

## Mise en place

![Zone Écran de veille dans HA Panel](../images/wiki/saver-setup.fr.jpg)

1. **HA Panel** dans la barre latérale de HA › choisir l’écran › zone **Écran de veille**.
2. Activer l’**Écran de veille**.
3. Régler **Délai avant veille** et choisir le contenu : **Horloge et infos**, **Photos avec horloge** ou **Vue du tableau de bord**.
4. Toucher une tuile pour choisir ce qui s’affiche : **Horloge**, **Météo**, **Entités d’information**, **Lecture**, **Rendez-vous et tâches**.

**Aperçu › Voir l’économiseur** fait construire l’écran de veille en arrière-plan et renvoie une image. Rien n’est enregistré.

## Cas typiques

| Je veux … | Réglage |
|---|---|
| la météo extérieure en image | *Photos avec horloge* › Photos › **Météo**, *Météo animée* activée |
| des boucles vidéo calmes comme un économiseur de TV | Photos › **Ambiance** (clé Pixabay gratuite) |
| des photos de nature ou de ville | Photos › **Sujet** (clé Pixabay gratuite) |
| mes propres photos (médias HA, Immich, Google Photos) | Photos › **Personnelles** › dossiers médias |
| des caméras au repos | Photos › **Entités image** (jusqu’à 8, en alternance ou en grille) |
| rendez-vous et tâches | tuile **Rendez-vous et tâches** |
| grande pochette et commandes pendant la musique | tuile **Lecture** › *Vue « Lecture en cours »* |
| l’écran de veille depuis une automatisation | `switch.<écran>_screensaver` activé (maintenu, voir [Pilotage de l’écran](Screen.md)) |

Sur l’écran de veille : glisser à gauche/droite = photo suivante/précédente, vers le haut = tableau de bord, vers le bas = écran éteint, double appui = pause. À modifier sous **Gestes dans l'économiseur**.

<!-- help:screensaver -->
<a id="screensaver"></a>

## Écran de veille

![Écran de veille](../images/wiki/help/timeline.fr.svg)

Après le *Délai avant veille* sans toucher, l’écran de veille remplace le tableau de bord. Le moment où l’écran s’éteint se règle sous **Écran › Délais**. Les entités d’information montrent par exemple le prochain rendez-vous ou des valeurs de capteurs ; les lecteurs média n’apparaissent que pendant la lecture. ↑/↓ à côté d’une entité change l’ordre.

<!-- /help:screensaver -->

<!-- help:photos -->
<a id="photos"></a>

## Photos

![Carte Photos](../images/wiki/saver-photos.fr.jpg)

Les photos viennent d’**une** source :

| Source | Affiche |
|---|---|
| Météo | des photos adaptées au temps actuel (photos HA Panel ou Pixabay), au choix avec météo animée |
| Sujet | des photos Pixabay sur les thèmes choisis : nature, paysage, montagnes, mer, forêt, fleurs, ville, ciel |
| Personnelles | dossiers médias de HA (aussi Immich ou Google Photos via HA) ; URL d’image sous *Autres sources* |
| Entités image | jusqu’à 8 entités `image.` / `camera.`, en alternance ou en grille |
| Ambiance | boucles vidéo et/ou images fixes (nuages, mer, forêt, montagnes, vues aériennes, ciel étoilé, espace, cascade) |

**Changement d’image** : après un délai, au changement de moment de la journée, au changement de météo, combinables librement. Sans déclencheur, la première photo reste. **Aperçu › Voir les photos** montre les photos parmi lesquelles l’écran choisit, avec la raison (météo, moment, saison, sujet).

<!-- /help:photos -->

## En détail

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

Tuile **Météo** : l’entité météo pour la photo, l’animation et les prévisions. En option, les capteurs de votre **station météo** :

| Capteur | Effet |
|---|---|
| Température | remplace la température du service |
| Humidité | affichée à côté |
| Pluie | corrige la condition : sec → nuages au lieu de pluie ; pluie → pluie (capteur binaire ou intensité en mm/h, pas un cumul journalier) |

Tant qu’un capteur est indisponible, l’entité météo s’applique.

</details>

<details>
<summary>Rendez-vous et tâches</summary>

Jusqu’à 8 calendriers et 8 listes de tâches par écran, chaque entrée avec symbole, titre et heure.

| Réglage | Effet |
|---|---|
| Afficher avant / après | combien de temps avant le début et après la fin une entrée s’affiche (par défaut 1 h avant) |
| Afficher jusqu'à | *Fin* ou *Début* de l’événement |
| Garder les tâches en retard | les tâches en retard restent jusqu’à ce qu’elles soient faites (activé par défaut) |
| Tâches sans date | désactivé par défaut |
| Par calendrier / liste | valeurs propres, aussi **Tous à venir** |
| Présentation | liste par jour, tuiles ou frise |
| Au toucher | fenêtre de détails (tâches avec **Terminé**), carte ou rien |

Une ligne dans la description change les durées pour une entrée : `[show -1d +2h]`, `[show always]` (allemand : `[anzeige -2t]`, `[anzeige immer]`).

</details>

<details>
<summary>Vue « Lecture en cours »</summary>

Pendant qu’un lecteur choisi joue, l’écran de veille montre une grande pochette, titre, artiste, progression et boutons.

| Réglage | Effet |
|---|---|
| Arrière-plan | *Couleur de la pochette* (dégradé) ou *Photo de l'écran de veille* (photo et météo derrière la vitre, *Assombrir le verre*, *Dégradé de la pochette*) |
| Position horloge / météo | en haut ou en bas, à gauche, au centre ou à droite |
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
- **Disposition** : la position et la taille de chaque contenu se règlent dans sa tuile (*Disposition*) ; la carte **Disposition › Réinitialiser** rétablit l’état d’origine. **Protection anti-marquage** décale le contenu chaque minute (seulement pour OLED).
- **Lisibilité** : le fond derrière l’horloge et les infos s’adapte aux photos claires.
- **Changement d’image › Transition** : fondu, fondu avec zoom lent, coupe ; 200–5000 ms.

</details>
