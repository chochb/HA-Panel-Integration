# Écran de veille

Quand personne ne touche le panneau, il affiche à la place une horloge, des photos, une météo animée ou une vue du tableau de bord.

![États de l’écran](../images/wiki/screen-states.svg)

## Mise en place

1. Ouvrez **HA Panel** dans la barre latérale, choisissez le panneau, section **Écran**, et activez l’**Écran de veille**.
2. Réglez **Délai avant veille** (secondes sans toucher).
3. Choisissez le contenu : **Horloge**, **Photos** ou **Vue du tableau de bord**.
4. Avec *Photos* : choisissez la source (*Météo*, *Thème*, *Personnelles*, *Entités image*) et la fréquence de changement.

> [!TIP]
> Sur l’écran de veille : balayez à gauche/droite pour la photo suivante/précédente, vers le haut pour fermer, vers le bas pour éteindre, double-touchez pour mettre en pause.

## Cas typiques

| Si … | alors … |
|---|---|
| vous voulez voir la météo du dehors en image | *Photos* › source **Météo**, **Météo animée** activée |
| vous voulez les prochains rendez-vous et tâches sur l'économiseur | carte *Économiseur d'écran* › **Rendez-vous et tâches** : calendriers, listes de tâches, durée d'affichage |
| vous avez votre propre station météo | carte *Écran de veille* › Météo › **Station météo** : température, humidité, capteur de pluie |
| vous aimez les photos de nature ou de ville | source **Thème** (clé Pixabay gratuite) |
| vous avez vos photos dans HA, Immich ou Google Photos | source **Personnelles** › dossiers multimédias |
| vous voulez voir des caméras au repos | source **Entités image** (jusqu’à 8, en rotation ou en grille) |
| les photos doivent suivre le moment de la journée | changement **Au changement de moment de la journée** (photos perso : dossiers comme `Sunset`, `Night`) |
| une automatisation doit afficher la veille | `switch.<display>_screensaver` activé (maintenu, pas d’extinction auto ; voir [Contrôle de l’écran](Screen.md)) |
| le texte se lit mal sur une photo claire | l’arrière-plan derrière l’horloge et les infos s’adapte tout seul (*Photos › Lisibilité*) |

<!-- help:screensaver -->
<a id="screensaver"></a>

## Écran de veille

![Écran de veille](../images/wiki/help/timeline.fr.svg)

Après le délai d’inactivité, la veille remplace le tableau de bord par une horloge, des photos ou une vue du tableau de bord. Le toucher ramène au tableau de bord.

Écran › Délais définit le début de la veille et l’extinction de l’écran. Les entités d’information affichent par exemple le prochain rendez-vous, les tâches ou les mesures ; les lecteurs multimédias apparaissent uniquement pendant la lecture. Les flèches ↑/↓ à côté d’une entité changent l’ordre d’affichage.

**Animations d'occasion** (app 3.4.7+, intégration 3.2.8+) : de temps en temps, une courte animation amusante sur l'horloge ou les photos – un bonhomme de neige en hiver, un feu d'artifice à la Saint-Sylvestre, le lapin de Pâques, des citrouilles et des chauves-souris pour Halloween, le Père Noël pendant l'Avent et à Noël, des confettis au carnaval, un gâteau et des confettis aux anniversaires avec « Joyeux anniversaire, Léa ! ». Les anniversaires viennent des calendriers choisis : événements avec « Anniversaire » ou « Birthday » dans le titre. Priorité : anniversaire, puis jour férié, puis saison. *Intervalle* fixe les minutes entre deux animations ; elles se reposent la nuit (sauf le feu d'artifice de la Saint-Sylvestre) et dans les modes *Ne pas déranger* et *Sommeil*. *Tester l'animation* en joue une tout de suite pendant l'économiseur d'écran. Les animations viennent de LottieFiles (Lottie Simple License) et sont livrées par l'intégration, pas par l'app. *Aussi sur le tableau de bord* les joue de temps en temps aussi sur la page du tableau de bord quand l'économiseur est éteint (intervalle propre, 60 minutes par défaut) : seulement des personnages dans un coin ou traversant l'écran, pas d'effets plein écran, et les touchers passent au tableau de bord. Pendant une animation météo dans l'économiseur, les effets plein écran sont aussi omis.

<!-- /help:screensaver -->

<!-- help:photos -->
<a id="photos"></a>

## Photos

![Photos](../images/wiki/help/phases.fr.svg)

![Photos](../images/wiki/help/glass.fr.svg)

Les photos viennent d'une source : photos météo libres (HA Panel ou Pixabay), vos dossiers des médias HA ou des entités image et caméra.

La météo animée (source Météo) compose l'image en quatre couches : la photo à l'arrière, la météo en profondeur devant, puis une vitre claire avec gouttes, traînées ou poussière, et l'horloge et les infos au premier plan. La photo est teintée selon la météo. Aperçu : Photos › Aperçu › Voir les photos ; *Voir sur l’écran* y fait dessiner le résultat par l’écran avec la météo choisie.

Changement de photo selon le temps, au changement de moment de la journée et de météo, combinables. Le moment suit le soleil en 6 étapes. Classez vos photos par sous-dossier ou nom de fichier : morgendaemmerung, sonnenaufgang (ou morgen), tag, sonnenuntergang (ou abend), abenddaemmerung, nacht. Si une étape manque, la plus proche plus large est utilisée, puis les photos sans ce mot.

**Ambiance** (app 3.4.6+, intégration 3.2.6+) : vidéos calmes en boucle façon économiseur d’écran TV – nuages, mer, forêt, montagnes, vues aériennes, cascades, ciel étoilé, espace – et/ou images fixes sur les mêmes thèmes (*Contenu* : mixte, vidéos, images fixes). Avec *Suivre la météo*, il choisit d’abord des scènes adaptées à la météo et au moment de la journée. Nécessite une clé API Pixabay gratuite ; HA télécharge les fichiers une fois, stocke jusqu’à 1,5 Go et les sert lui-même, l’écran les met aussi en cache. *Qualité vidéo* Automatique = 720p sur les écrans faibles (Shelly X2, NSPanel, Android 8), sinon 1080p ; *Images fixes uniquement* ne lit aucune vidéo. La météo animée fonctionne aussi par-dessus les vidéos, sans réfraction.

<!-- /help:photos -->

<details>
<summary>Contenus</summary>

| Mode | Affiche |
|---|---|
| Horloge | horloge numérique ou analogique avec date, météo et entités d’info (agenda, tâches, valeurs de capteurs, en lecture) ; comme la carte horloge : date dans l’horloge, tous les styles de cadran, *Arrière-plan* = disque derrière le cadran |
| Photos | photos avec horloge d’**une source** |
| Vue du tableau de bord | une vue du tableau de bord attribué |

**Le premier appui agit** (vue du tableau de bord uniquement, désactivé par défaut) : la vue reste visible, seulement assombrie ; un appui sur une carte agit donc immédiatement et termine en même temps l’écran de veille. Désactivé : le premier appui termine seulement l’écran de veille. Un écran éteint est toujours seulement réveillé. Nécessite l’app 3.4.6 ou plus récente.

**Météo sur la vitre** (vue du tableau de bord uniquement, désactivé par défaut) : la météo animée sur vitre de l’économiseur photo (gouttes, neige, brouillard, grêle, éclairs, soleil, étoiles) se superpose à la vue assombrie et suit l’entité météo de l’écran de veille et le moment de la journée. Les appuis atteignent toujours la vue. Demande un peu de puissance sur les écrans peu performants. Nécessite l’app 3.4.6 ou plus récente.

Toucher la météo ou le bloc média ouvre la boîte de dialogue plus d’infos correspondante. Les activités en direct et
badges peuvent s’afficher sur l’écran de veille ([Notifications](Notifications.md)).

**Lecture en cours** (Média › Apparence) : tant qu’un lecteur choisi joue, l’écran de veille affiche une grande

*Position des badges en direct* : bord supérieur (défaut), bord inférieur ou sous l’horloge et la météo ; horloge, météo et pochette s’écartent. *Radio, playlist, album* (sous *Contenu*, seulement avec « Lecture en cours ») affiche la station, la playlist ou l’album sur la pochette – en badge (icône + nom) ou mini-pochette (image de la station ou de la playlist, seulement si elle diffère de la pochette du titre ; albums toujours en badge, app 3.4.5+), à l’une des six positions, à l’intérieur ou centré sur le bord. Un toucher ouvre « Parcourir les médias » à cet endroit : stations, la playlist en cours avec ses titres ou l’album. Music Assistant ne transmet pas l’origine d’un titre à HA ; avec le HOMEii Flow Engine, HA Panel la lit dans la file d’attente, sans lui, un toucher ouvre la liste de toutes les playlists (app 3.4.5+).

**Protection contre le marquage** (*Disposition*) : décale le contenu de quelques pixels chaque minute contre le marquage OLED. Désactivée par défaut, car sur LCD l’horloge et la météo ne font que sauter (app 3.4.5+).
pochette, titre, artiste, progression et boutons précédent/lecture/suivant ; horloge et météo
en haut. *Arrière-plan* : *Couleur de la pochette* (dégradé doux) ou *Photo de l'écran de veille* (photo et animation météo derrière une vitre, *Assombrir le verre* 0–90 %). *Dégradé de la pochette* (avec *Photo de l'écran de veille*) pose en plus le dégradé de la pochette sur la photo, 0–100 % (0 = désactivé). Toucher la pochette ou le titre/l'artiste/l'album ouvre le lecteur comme *Toucher la lecture* ; ailleurs, l'écran de veille se ferme ; une nouvelle pochette et le dégradé passent en fondu. *Seulement pour des applis* : « Lecture en cours » seulement si l'une des applis choisies tourne sur le lecteur (p. ex. Apple TV : Musique, Spotify). Avec *Couleur de la pochette*, *Sans pochette : photo de l'écran de veille* affiche la photo et la météo derrière la vitre si la lecture n'a pas de pochette. *Position de l'horloge* et *Position de la météo* : en haut ou en bas, à gauche, au centre ou à droite (même position = l'une sous l'autre). En option, il s’active seul au début de la lecture (écran allumé et non touché depuis 10 s) ;
désactivé par défaut. Avec plusieurs lecteurs, *Déclenché par* choisit lesquels l’affichent (les autres restent en petit). Le contenu (titre, artiste, album, app) et *Afficher la pochette* s’appliquent aussi ici. *Date* désactivée masque toute date, y compris dans l’horloge.

**Styles d’horloge** (Horloge › Contenu › Type) : numérique, analogique, horloge à volets, horloge murale, horloge à mots (grille allemande ou anglaise, minutes en points dans les coins), horloge M3, Clock-Weather (symbole et état météo à côté de l’heure, nécessite une entité météo), grande en gras avec dégradé tiré de la photo, minimal empilé. Sous Apparence : police et couleur (automatique ou fixe).

</details>

<details>
<summary>Station météo locale</summary>

En plus de l'entité météo, vous pouvez choisir par écran des capteurs de votre propre station météo : carte *Écran de veille* › Météo › **Station météo**.

| Capteur | Effet |
|---|---|
| Température | affichée à la place de la température du service météo |
| Humidité | affichée à côté de la température (seulement avec un capteur) |
| Pluie | corrige l'état : indique sec alors que le service annonce de la pluie → nuages au lieu de pluie (l'orage reste un orage, la neige fondue devient neige) ; indique de la pluie alors que le service annonce sec → pluie. Vaut pour la photo, la météo animée et l'icône |

L'état, les prévisions et les photos météo viennent toujours de l'entité météo. Un capteur de pluie peut être un capteur binaire (activé = pluie) ou un capteur d'intensité de pluie, p. ex. mm/h (au-dessus de 0 = pluie) ; un cumul journalier ne convient pas. Tant qu'un capteur est indisponible, la valeur de l'entité météo s'applique. Nécessite l'app 3.3.5 ou plus récente.

</details>

<details>
<summary>Rendez-vous et tâches</summary>

La carte *Économiseur d'écran* › **Rendez-vous et tâches** affiche les rendez-vous des calendriers et les tâches ouvertes des listes directement sur l'économiseur, chacun avec symbole, titre et heure. Jusqu'à 8 calendriers et 8 listes de tâches par écran. Position et taille comme pour les autres contenus (*Disposition*).

**Quand une entrée apparaît** (*Durée d'affichage*) :

| Réglage | Effet |
|---|---|
| Afficher avant | l'entrée apparaît ce temps avant le début (rendez-vous) ou l'échéance (tâche), p. ex. 1 jour ; par défaut 1 h |
| Afficher après | elle reste ce temps après la fin ; désactivé par défaut |
| Afficher jusqu'à | *Fin* : jusqu'à la fin du rendez-vous plus *Afficher après* ; *Début* : à partir du début, seulement *Afficher après* |
| Garder les tâches en retard | les tâches en retard restent visibles (marquées) jusqu'à ce qu'elles soient faites ; activé par défaut |
| Tâches sans date | désactivé par défaut ; alors seulement avec `[show always]` |

**Par entrée**, une ligne dans la description remplace les durées : `[show -1d +2h]` (1 jour avant, 2 heures après), `[show always]`. Unités : `d`, `h`, `m` (aussi `HH:MM`). Une tâche avec seulement une date vaut pour toute la journée.

**Par calendrier / liste** (à partir de 3.2.4, app à partir de 3.4.4) : chaque calendrier et liste de tâches reprend les valeurs de *Durée d'affichage* mais peut définir les siennes : *Afficher avant* (aussi **Tous à venir**), *Afficher après*, pour les calendriers *Afficher jusqu'à* et *Jours à l'avance*, pour les listes *Garder les tâches en retard* et *Tâches sans date*. Exemple : liste « Routines » avec *Tous à venir*, les autres sources 1 h avant. *Tous à venir* existe aussi comme valeur générale ; les événements vont alors jusqu'à *Jours à l'avance*. La ligne `[show …]` d'une entrée reste prioritaire.

*Apparence* : *Au maximum* 1–10 entrées (en retard d'abord, puis par heure), *Jours à l'avance* = jusqu'où les rendez-vous sont chargés. Sans entrée visible, le bloc disparaît. L'économiseur ne redessine que lorsqu'une entrée apparaît ou disparaît (et à minuit), pas chaque minute. Nécessite l'app 3.4.3 ou plus récente.

*Aspect* (app 3.4.4 ou plus récente) : **Liste par jour** (par défaut ; titre du jour, heure à gauche, couleur du calendrier en barre), **Tuiles** (une tuile en verre par entrée avec bord coloré, heure en grand, lieu dessous) ou **Chronologie** (ligne avec points à la couleur du calendrier et repère *maintenant*).

*Au toucher* : **Détails** (par défaut) ouvre une fenêtre avec heure, calendrier, lieu et description ; les tâches ont **Terminé** pour les cocher. **Carte** ouvre la carte calendrier ou liste de tâches en fenêtre. **Rien** ferme seulement l'économiseur. Comme toutes les fenêtres sur l'économiseur, elles se ferment après le délai réglé (60 s par défaut).

</details>

<details>
<summary>Sources de photos et moment de la journée</summary>

La carte **Photos** commence par la source ; seules ses options sont affichées.

| Source | Affiche | Options |
|---|---|---|
| Météo | photos selon la météo actuelle (entité météo nécessaire, carte *Écran de veille* › Météo) | source HA-Panel ou Pixabay (+ motif), **Météo animée** (voir plus bas) |
| Thème | photos Pixabay sur un ou plusieurs thèmes, indépendamment de la météo : nature, paysage, montagnes, mer, forêt, fleurs, ville, ciel | thèmes (choix multiple) ; clé API Pixabay gratuite nécessaire |
| Personnelles | dossiers multimédias HA (aussi Immich ou Google Photos via HA) ; URL d’image sous *Autres sources* | dossiers |
| Entités image | jusqu’à 8 entités `image.` / `camera.` | rotation ou grille, intervalle d’actualisation (nouvelle image caméra), remplir ou afficher en entier |

Les images météo suivent le **moment de la journée** selon la hauteur du soleil (aube, jour, crépuscule, nuit) : photos
pour l’aube, le crépuscule et la nuit, photos de jour teintées au crépuscule. Les photos HA-Panel sont CC0 / domaine
public et viennent du [dépôt de l’app](https://github.com/chochb/HA-Panel/tree/main/weather)
([crédits](https://github.com/chochb/HA-Panel/blob/main/weather/CREDITS.md)). Les photos Pixabay sont cherchées et servies
par Home Assistant (la clé ne quitte jamais HA) ; **Ne convient pas** masque définitivement la photo Pixabay actuelle. **Saison et région** (activé par défaut) adapte les photos Pixabay à la saison actuelle et à la zone climatique de l’emplacement HA : pas de neige en été, pas de palmiers en Europe centrale ; dans l’hémisphère sud, les saisons sont inversées.

**Moment de la journée en 6 étapes** selon la hauteur du soleil : nuit (sous −6°), aube (−6…0°, montant), lever (0…8°),
jour, coucher (8…0°, descendant), crépuscule (0…−6°).

**Photos personnelles selon le moment :** avec le déclencheur *Au changement de moment de la journée*, la veille n’affiche
que les photos dont le sous-dossier ou le nom contient un mot de moment de la journée, p. ex. un dossier `Screensaver`
avec les sous-dossiers `Dawn`, `Sunrise`, `Day`, `Sunset`, `Dusk`, `Night` (les mots dans les autres langues du panneau
marchent aussi ; *Morning* compte comme lever, *Evening* comme coucher), ou des noms comme `lac_sunset.jpg`. Sans photo
pour une étape, l’étape plus large (matin/soir) est utilisée, puis les photos sans mot, puis celles de jour. Un seul
niveau de sous-dossier est lu. **Tester le moment de la journée** (Météo, Thème, Personnelles) affiche pendant 2 minutes
les images d’un moment choisi pendant la veille.

</details>

<details>
<summary>Météo derrière la vitre (animations)</summary>

Avec la source *Météo* et **Météo animée** activée, la veille construit l’image en quatre couches, inspirées d’Apple Météo :

1. **Photo** – teintée selon la météo (pluie plus sombre et désaturée, nuit plus bleue).
2. **Météo en profondeur** – pluie, neige, grêle, éclairs, brouillard, vent, soleil et étoiles entre photo et vitre.
3. **Vitre transparente** – gouttes, cristaux, buée ou poussière posées *sur* la vitre, qui réfractent la photo.
4. **Horloge et infos** devant.

| Météo | Ce qui bouge | |
|---|---|---|
| **Ensoleillé** | rayons, reflet d’objectif, poussière dans la lumière | ![Ensoleillé : animation](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/sunny.webp) |
| **Partiellement nuageux** | rayons plus doux, ombres de nuages, poussière | ![Partiellement nuageux : animation](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/partlycloudy.webp) |
| **Nuageux** | ombres de nuages, photo atténuée | ![Nuageux : animation](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/cloudy.webp) |
| **Pluvieux** | fines traînées sur trois profondeurs ; les gouttes sur la vitre glissent, fusionnent et réfractent la photo | ![Pluvieux : animation](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/rainy.webp) |
| **Averse** | pluie plus dense avec rideaux, gouttes plus nombreuses et plus grosses | ![Averse : animation](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/pouring.webp) |
| **Orage** | éclair ramifié qui illumine la scène, pluie | ![Orage : animation](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/lightning-rainy.webp) |
| **Neige** | flocons sur trois profondeurs, cristaux qui fondent sur la vitre, givre dans les coins | ![Neige : animation](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/snowy.webp) |
| **Grêle** | grêlons qui rebondissent sur la vitre | ![Grêle : animation](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/hail.webp) |
| **Brouillard** | vitre embuée, des rigoles tracent des chemins clairs | ![Brouillard : animation](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/fog.webp) |
| **Venteux** | rafales qui montent et retombent, lambeaux de nuages, poussière sur trois profondeurs | ![Venteux : animation](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/windy.webp) |
| **Nuit claire** | étoiles scintillantes seulement dans les zones sombres, étoiles filantes | ![Nuit claire : animation](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/clear-night.webp) |

Enregistré dans l’émulateur (profil Shelly Wall Display XL) avec les photos HA-Panel. Les appareils Android 8 (X2) dessinent moitié moins de particules à 20 i/s. **Économiseur › Aperçu › Voir l’économiseur** (dès l’app 3.3.8) fait construire l’économiseur de façon invisible par l’écran avec ses propres réglages et envoyer une image ; contenu, source des photos, météo et moment peuvent être changés pour l’aperçu seulement, rien n’est enregistré. Si l’économiseur est en cours, il reste inchangé ; l’aperçu est construit à côté, de façon invisible, les choix s’appliquent donc aussi (à partir de l’app 3.3.8). **Photos › Aperçu** montre, par écran et avec ses réglages, les photos parmi lesquelles l’économiseur choisit, chacune avec ses mots-clés colorés selon la raison (météo, moment, saison, région, sujet), ainsi que l’animation de la météo choisie ; les photos Pixabay inadaptées peuvent être écartées directement. L’écran n’a pas besoin d’être actif. **Essayer › Tester le moment de la journée** affiche n’importe quel moment pendant 2 minutes pendant la veille. Les photos du dépôt qui montrent déjà des gouttes sur une vitre sont ignorées pendant l’animation.

</details>

<details>
<summary>Changement de photo et transition</summary>

| Réglage | Options |
|---|---|
| Changement de photo | déclencheurs, combinables : après un délai, au changement de moment de la journée (Météo, Thème, Personnelles : les photos correspondent alors au matin, jour, soir ou nuit), au changement de météo (Météo) ; aucun = la première image reste. Entités image : *Changer après* plus intervalle d’actualisation |
| Transition | fondu, fondu avec zoom lent (Ken Burns), coupe directe |
| Durée de transition | 200–5000 ms (pas pour *coupe directe*) |

</details>
