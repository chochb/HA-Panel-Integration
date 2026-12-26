# Réglages du panneau, zoom et gestes

La plupart des réglages se font dans Home Assistant ; le panneau a sa propre page de réglages pour ce que vous voulez changer directement au mur.

## Mise en place

1. Sur le panneau, balayez vers la droite depuis la première vue, ou touchez l’**onglet engrenage** dans la barre de titre.
2. Choisissez une section : *Écran*, *Apparence*, *Thermostat*, *Notifications*, *Gestes* ou *Système*.
3. Les changements partent tout de suite vers Home Assistant (ou à la prochaine connexion, hors ligne).

> [!TIP]
> La page de réglages fonctionne sans Home Assistant et avant l’installation, p. ex. pour saisir l’adresse de HA.

## Cas typiques

| Si … | alors … |
|---|---|
| le texte est trop petit ou trop grand | **Zoom** par pas de 5 % (barre latérale *Tableau de bord et apparence* › *Affichage*, ou sur le panneau) |
| vous ne voulez pas la barre d’onglets | désactivez la **Barre de titre** ; balayez pour changer de vue |
| le panneau doit revenir à une vue | **Vue d’accueil** : retour après 10 s d’écran éteint |
| un balayage à deux doigts vers le haut doit éteindre la lumière | automatisation sur l’événement *Balayage* `up_2` (exemple ci-dessous) |
| vous voulez un geste secret | page de réglages › *Gestes* › l’enregistrer et l’attribuer |

<!-- help:view -->
<a id="view"></a>

## Affichage et entités

La page HA Panel règle chaque écran séparément : choisissez l’écran en haut, puis la section (Vue d’ensemble, Tableau de bord et apparence, Écran, Écran de veille, Badges en direct, Assistant vocal, Gestes et boutons, Thermostat, Matériel, Présence, Automatisme batterie, Système). Les modifications s’appliquent immédiatement ; seul le thermostat est enregistré en bloc. Les cartes affichées dépendent de l’appareil.

Système › Affichage s’applique à ce navigateur : « Afficher l’aide » affiche ou masque les icônes d’info, les puces d’aide et les indications. « Interrupteurs d’entités » affiche l’icône « aussi sur l’appareil » à côté de chaque réglage.

Aussi sur l’appareil : de nombreux réglages n’existent d’abord que sur cette page, sans entité. Un appui sur l’icône les crée comme entité (catégorie configuration) sur l’appareil, par ex. pour les automatisations et tableaux de bord ; un second appui la supprime. La valeur est toujours la même, où que vous la changiez.

« Tout afficher sur l’appareil » les crée toutes pour cet écran. « Rétablir par défaut » ne garde que Écran et Économiseur d’écran comme entités ; les valeurs des réglages restent inchangées.

<!-- /help:view -->

<!-- help:dashboard -->
<a id="dashboard"></a>

## Tableau de bord

![Tableau de bord](../images/wiki/help/style.fr.svg)

Le tableau de bord et la page d'accueil définissent ce que l'écran affiche. Le thème et le mode fixent les couleurs, comme dans HA.

**Pop-ups** (Dashboard › Pop-ups) : comment HA Panel affiche une carte en pop-up (toucher dans l’écran de veille, carte d’une notification). Position centrée ou feuille depuis le bas, largeur et hauteur en % (0 = automatique), coins, flou d’arrière-plan (Android 12+), assombrissement, opacité, couleur de la carte (couleur de la carte ou de l’entité, lumières dans leur couleur), du thème ou fixe, fermeture au toucher à côté et fermeture automatique après quelques secondes sans toucher (par défaut 60 s, 0 = jamais ; aussi pour Plus d’infos ouvert depuis l’écran de veille). Par carte dans son YAML : `hapanel_popup: {position: sheet, blur: 10, color: theme}`. Plus d’infos montre toujours le contenu de Home Assistant ; les badges suivent le thème.

**Contenu web** (Tableau de bord › Contenu web) : HA Panel dessine tout nativement ; des vues web seulement là où vous les autorisez. *Cartes iframe* : Désactivé, Réseau local (Home Assistant, `/local/…`, adresses du réseau local, par défaut) ou Toutes les adresses. La vue web ne tourne que tant que la carte est visible (environ 60–120 Mo). *Afficher les cartes non prises en charge en web* : les cartes que HA Panel ne dessine pas nativement (`custom:…`) apparaissent dans le vrai frontend Home Assistant au lieu de l’espace réservé « Carte non prise en charge ». Chacune charge tout le frontend HA (environ 150–250 Mo, plusieurs secondes, au plus 3 à la fois), les changements de page sont nettement plus lents. Uniquement sur les écrans puissants (à partir de 1,5 Go de RAM, Android 8, WebView 100) ; sur les écrans plus faibles comme le Shelly Wall Display X2, l’interrupteur est verrouillé. Les cartes web reprennent le thème et le mode clair/sombre de l'app ; si une vue web s'arrête (mémoire faible), seule cette carte affiche un avis – l'app continue (à partir de l'app 3.4.4).

**Zone tactile** (Tableau de bord › Commande › Zone tactile agrandie) : si vous touchez juste à côté d’un petit élément (puce, badge, bouton dans une tuile, barre de navigation), HA Panel le compte quand même comme un appui sur cet élément et non sur la carte derrière. *Normale* (par défaut) : zone tactile d’au moins 48 dp, jusqu’à 12 dp autour de l’élément. *Grande* : au moins 64 dp, jusqu’à 20 dp. *Désactivée* : seule la zone exacte compte. Un bouton voisin garde toujours son propre appui ; glisser et défiler ne changent pas. Par écran, aussi sur la page de réglages de l’écran (à partir de l’app 3.4.6).

<!-- /help:dashboard -->

<!-- help:gestures -->
<a id="gestures"></a>

## Gestes et boutons

Les gestes se font sur l'écran : toucher, appui long, balayage, depuis le bord, avec 1 à 3 doigts. Les touches sont celles du cadre et l'entrée interrupteur (SW). L'entrée ne commute aucun relais toute seule : affectez-la ici, p. ex. *Basculer l’entité* avec le relais 1. Dans HA, elle apparaît aussi comme capteur *Entrée 1* et comme événement *Appui entrée 1*.

Chaque affectation lance une action : fonction de l'app, ouvrir une vue ou un tableau de bord, ouvrir ou basculer une entité, script. « Seulement un événement vers HA » signale le geste à l'entité « Geste », une automatisation décide. Les touches signalent toujours leur événement, même affectées.

Le redémarrage d'urgence (5 touchers puis balayage vers le bas) est préréglé et redémarre l'app si elle se bloque.

<!-- /help:gestures -->

## Accès aux paramètres sur l’écran

*Page HA Panel › Système › Paramètres sur l'écran* décide quand les paramètres peuvent être ouverts sur l’écran lui-même (à partir de l’intégration 3.1.1b5 et de l’app 3.3.2b6) :

| Option | Connecté à HA | Sans connexion |
|---|---|---|
| Toujours (par défaut) | ouverts | ouverts |
| Toujours, avec code PIN | après le code | après le code |
| Seulement sans connexion | verrouillés | ouverts |
| Seulement sans connexion, avec code PIN | verrouillés | après le code |
| Jamais | verrouillés | verrouillés |

Cela vaut pour chaque accès : balayage depuis la première vue, roue dentée de la barre de titre, gestes et boutons avec *Paramètres* et donc aussi les paramètres Android. Le balayage entre les vues reste possible. L’option est stockée sur l’écran et s’applique aussi après un redémarrage ou une coupure de courant sans Home Assistant. Des paramètres ouverts se ferment, et les paramètres Android sont quittés, dès que l’option ne les autorise plus, par exemple au retour de la connexion. La gestion depuis la page HA Panel reste toujours possible. Tant que les paramètres sont verrouillés, les autres applications le sont aussi : si une autre application passe au premier plan (par exemple l’application Sonoff via le bouton flottant caché du NSPanel Pro), HA Panel revient au bout d’environ une seconde ; l’autre application continue en arrière-plan (app 3.3.4).

Le code PIN (4 à 8 chiffres) se définit dans la même carte. L’écran ne stocke qu’un hachage salé. Si vous choisissez une option *avec code PIN* avant qu’un code existe, le champ du code apparaît et l’option s’applique dès que le code est enregistré. Supprimer le code transforme « Toujours, avec code PIN » en « Toujours » et « Seulement sans connexion, avec code PIN » en « Seulement sans connexion ». « Toujours, avec code PIN » nécessite l’intégration 3.1.2 et l’app 3.3.3. Sur l’écran, saisissez le code PIN sur le pavé numérique de la fenêtre PIN ; le clavier Android ne s’ouvre pas (app 3.3.4).

## Redémarrer l’écran

*Réglages › Système › Maintenance et options avancées › Redémarrer l’écran* redémarre tout l’appareil (à partir de l’app 3.2b6). Disponible aussi comme action *Redémarrer l’écran* pour les gestes et les boutons.

Le redémarrage s’exécute sur l’écran lui-même via adb local et fonctionne donc aussi sans connexion à Home Assistant. Si adb est désactivé, l’app l’active brièvement puis le désactive après le redémarrage. Seulement en cas d’échec, elle passe par l’intégration.

> **Première utilisation :** Android demande sur l’écran **« Autoriser le débogage USB ? »**. Cochez une fois **« Toujours autoriser cet ordinateur »** et touchez **Autoriser** – ensuite chaque redémarrage se fait sans question.

*Redémarrer l’app* (même page) ne redémarre que HA Panel, pas l’appareil.

<details>
<summary>Sections de la page de réglages</summary>

| Section | Contenu |
|---|---|
| Écran | luminosité, luminosité automatique, extinction automatique, délai avant extinction, approche, réveil au toucher, son des touches, zone tactile agrandie, animations |
| Apparence | mode clair/sombre, thème, zoom, barre de titre |
| Thermostat | préréglages, programme, capteur, mode autonome sans HA |
| Notifications | notifications ouvertes, muet, son, position, sens de balayage, barre lumineuse, badges en direct |
| Gestes | enregistrer et attribuer des gestes |
| Système | connexion et adresse HA, mise à jour, redémarrer l’app, vider le cache, réinitialiser zoom/thème, adb, journal, langue (anglais, allemand, français, néerlandais, espagnol, italien, polonais, slovaque) |

Les éléments rares sont sur des sous-pages avec une flèche retour.

</details>

<details>
<summary>Animations</summary>

Les cartes peuvent bouger comme dans le navigateur : `@keyframes` card_mod avec `animation` sur `ha-card` (ombre, couleur de bordure, fond, opacité, transform) et sur les icônes (`ha-tile-icon`, `ha-state-icon`, `ha-icon`, `mushroom-shape-icon`), `spin`/`rotate` de button-card et images GIF/WebP animées. Voir [Cartes](Cards.fr.md) › card_mod.

L'interrupteur **Animations** (Tableau de bord et apparence › Affichage, entité `switch.…_animations`, activé par défaut) les désactive par panneau. Elles s'arrêtent aussi pendant l'économiseur d'écran, écran éteint, application en arrière-plan ou échelle d'animation Android à 0. Désactivé, il économise des ressources sur les panneaux peu puissants.

</details>

<details>
<summary>Bouton retour sur les sous-vues</summary>

Sans en-tête, les sous-vues et les tableaux de bord affichés temporairement ont un bouton retour rond en haut à gauche. Si votre tableau de bord a ses propres boutons retour (p. ex. Bubble Card, navigation M3), désactivez **Bouton retour sur les sous-vues** (Tableau de bord et apparence › Affichage, par défaut activé) par écran. Le retour par geste ou touche reste possible. Avec l'en-tête, sa flèche retour reste.

L’interrupteur est la valeur par défaut. **Sous-vues › Choisir …** liste les sous-vues du tableau de bord de l’écran (tableaux de bord automatiques inclus) ; cochez ou décochez chaque page, ou utilisez *Tout activer/désactiver*. Seules les différences sont enregistrées ; les nouvelles sous-vues suivent la valeur par défaut, celles supprimées disparaissent. *Tableaux de bord affichés temporairement* concerne ceux ouverts par un geste ou une touche. Avec la barre de titre, les deux sont grisés.

</details>

<details>
<summary>Zoom</summary>

Le zoom est un facteur de la densité système Android par **pas de 5 %** (100 % = système). Les X2 et X2i vont jusqu’à
170 % (environ une mise en page CSS de 240 px de large). Réglage via l’entité de sélection *Zoom*, la barre latérale
(*Tableau de bord et apparence* › *Affichage*) ou la page de réglages. Le zoom change le nombre de colonnes des vues à sections comme une
fenêtre de navigateur plus étroite.

</details>

<details>
<summary>Balayer entre les vues</summary>

La page suit votre doigt ; les vues voisines sont préparées en arrière-plan. Relâchez après 18 % de la largeur (ou d’un
geste rapide) pour changer de vue. Une encoche en haut montre l’icône et le titre de la vue cible ; l’icône prend la
couleur principale dès que relâcher changera de vue.

</details>

<details>
<summary>Événements de gestes et exemple</summary>

| Entité d’événement | Types d’événement |
|---|---|
| *Balayage* | `from_left`, `from_right`, `from_top`, `from_bottom` (un doigt depuis le bord), `left_2` … `down_3` (2–3 doigts) |
| *Appuyer* | `double_1`, `triple_1`, `long_1`, `tap_2` … `long_3` (2–3 doigts) |
| *Geste* | vos gestes enregistrés, par nom |
| *Bouton n*, *Bouton marche/arrêt*, *Entrée n appui* | `short`, `double`, `triple`, `long` |

> **Quels balayages sont signalés ?** Un balayage à un doigt qui commence au milieu de l'écran n'est *pas* signalé – c'est le défilement normal et le réglage des curseurs. Sont signalés les balayages à un doigt qui **commencent au bord de l'écran** et les balayages à **2 ou 3 doigts** partout, dans toutes les directions. Les panneaux dont l'écran tactile ne détecte qu'un doigt (p. ex. Sonoff NSPanel Pro) n'ont donc que les balayages depuis le bord.

Vos gestes peuvent aussi déclencher des fonctions système : redémarrer l’app, ouvrir les réglages, vue d’accueil,
reconnecter. Par défaut : **toucher 5 × puis balayer vers le bas = redémarrer l’app**.

```yaml
triggers:
  - trigger: state
    entity_id: event.kitchen_shelly_wall_display_x2_swipe
    attribute: event_type
    to: up_2
actions:
  - action: light.turn_off
    target:
      area_id: kitchen
```

</details>
