# Réglages de l’écran, zoom et gestes

Ce que l’écran affiche et comment il réagit au toucher : tableau de bord, thème, zoom, pop-ups, gestes et boutons. Tout se règle dans Home Assistant ; l’écran a en plus sa propre page de réglages pour les changements directement au mur.

![Tableau de bord sur l’écran](../images/wiki/a/a-dash.webp)

1. **Badges** en haut, comme dans HA ; les activités en direct s’y insèrent.
2. Les **cartes** sont dessinées par HA Panel lui-même : toucher bascule, un appui long ouvre les détails.
3. Les **grandes cartes** de HACS (ici médias) tournent aussi en natif.
4. **Glisser** à gauche ou à droite change de vue.

## Mise en place

![Zone Tableau de bord et apparence dans HA Panel](../images/wiki/dash-setup.fr.jpg)

1. **HA Panel** › écran › zone **Tableau de bord et apparence**.
2. **Tableau de bord** : tableau de bord, barre de titre, bouton retour (par sous-vue si besoin), zoom et pages préchargées.
3. **Apparence** : thème, clair/sombre (en *Automatique* selon le soleil ou l’heure) et animations.

Suivent les cartes **Pop-ups**, **Utilisation** et **Contenu web** : aspect et fermeture des pop-ups, son des touches et zone tactile, cartes iframe et web. La vue d’accueil au réveil se trouve sous **Écran** › *Réveiller et garder allumé*, les gestes et boutons du cadre dans la zone **Gestes et boutons**.

Sur l’écran : depuis la première vue, glisser vers la droite ou toucher l’**engrenage** dans la barre de titre. Cette page fonctionne aussi sans Home Assistant, p. ex. pour saisir l’adresse de HA.

## Cas typiques

| Je veux … | Réglage |
|---|---|
| un texte plus grand ou plus petit | **Zoom** par pas de 5 % |
| pas de barre d’onglets | **Barre de titre** désactivée ; changer de vue en glissant |
| revenir à une vue après l’extinction | **Après le réveil** (Écran › *Réveiller et garder allumé*) |
| éteindre la lumière en glissant vers le haut à deux doigts | automatisation sur l’événement *Balayage* `up_2` (exemple plus bas) |
| un geste secret | page de réglages de l’écran › *Gestes* › enregistrer et attribuer |
| toucher plus facilement les petits boutons | **Zone tactile agrandie** *Normale* ou *Grand* |
| que personne ne change les réglages au mur | *Système* › *Accès et entités* › **Paramètres sur l'écran** (voir plus bas) |

## En détail

<!-- help:view -->
<details><summary>Vue et entités</summary>
<a id="view"></a>

Chaque écran se règle séparément : choisir l’écran en haut, puis la zone. Les changements s’appliquent tout de suite ; seul le thermostat s’enregistre d’un bloc. Les zones affichées dépendent de l’appareil.

**Système › Page HA Panel** s’applique à ce navigateur : *Afficher l’aide* montre ou masque les icônes d’info et les puces d’aide. *Contrôles des entités* montre une icône à côté de chaque réglage : la toucher en fait une entité de l’appareil (pour automatisations et tableaux de bord), la toucher à nouveau la retire. La valeur est la même où qu’on la change. *Proposer d’appliquer ailleurs* demande après une modification si elle doit aussi aller aux écrans qui avaient la même valeur. *Langue* règle la langue de cette page (par défaut : comme Home Assistant). La *Clé API Pixabay* vaut pour tous les écrans et fournit les photos d’écran de veille de Pixabay. *Soutenir HA Panel* renvoie vers GitHub Sponsors et Buy Me a Coffee (facultatif).

</details>
<!-- /help:view -->

<!-- help:dashboard -->
<details><summary>Tableau de bord</summary>
<a id="dashboard"></a>

![Tableau de bord](../images/wiki/help/style.fr.svg)

Le tableau de bord et la vue d’accueil définissent ce que l’écran affiche ; thème et clair/sombre définissent les couleurs, comme dans HA.

| Réglage | Effet |
|---|---|
| **Pop-ups** | comment les cartes s’ouvrent en pop-up : centrée ou feuille depuis le bas, taille, coins, flou, assombrissement, couleur (carte, thème ou fixe), *Derrière* assombri et flou, *Fermer* au toucher à côté et après un délai (60 s par défaut). Par carte en YAML : `hapanel_popup: {position: sheet, blur: 10, color: theme}` |
| **Pages préchargées** | combien de vues sont préparées en arrière-plan (*Automatique* s’adapte à la mémoire de l’appareil) |
| **Son des touches** | clic à chaque toucher |
| **Zone tactile agrandie** | un toucher juste à côté d’un petit élément (puce, badge, bouton) l’atteint quand même : *Normale* 48 dp, *Grand* 64 dp, *Désactivé* |
| **Cartes iframe** | *Désactivé*, *Réseau local* (par défaut) ou *Toutes les adresses* ; une vue web ne tourne que tant que la carte est visible |
| **Afficher les cartes non prises en charge en web** | les cartes `custom:` que HA Panel ne sait pas dessiner apparaissent dans le vrai frontend HA ; coûte mémoire et temps, seulement sur les écrans puissants |

</details>
<!-- /help:dashboard -->

<!-- help:gestures -->
<details><summary>Gestes et boutons</summary>
<a id="gestures"></a>

![Zone Gestes et boutons](../images/wiki/gestures-setup.fr.jpg)

Les gestes se font sur l’écran : toucher, appui long, balayage, depuis le bord, avec 1 à 3 doigts. Les boutons sont ceux du cadre et l’entrée de commutation (SW). L’entrée ne commute pas de relais d’elle-même : l’attribuer ici, p. ex. *Basculer l’entité* avec le relais 1.

**Une liste pour le tableau de bord et l’économiseur :** chaque geste a *S’applique dans* Tableau de bord, Économiseur ou Les deux et peut déclencher partout les mêmes actions. Dans le tableau de bord, un doigt sert à l’utilisation normale ; les gestes y demandent 2 ou 3 doigts, le bord ou une suite. Dans l’économiseur, un simple toucher l’arrête ; les gestes y sont un glissement unique (1 à 3 doigts) et le double toucher, avec en plus les actions *Photo suivante/précédente*, *Mettre en pause/reprendre le diaporama* et *Vers le tableau de bord*. L’interrupteur *Gestes dans l’économiseur* les désactive tous. Touches : une ligne par touche, **Modifier** attribue appui court, double, triple et long. Les gestes de l’économiseur demandent l’app 3.4.8 ou plus.

Chaque attribution lance une action : fonction de l’app (écran de veille, écran éteint, mode, utilisateur, démarrer un minuteur, réglages …), ouvrir une vue ou un tableau de bord, ouvrir ou basculer une entité, script. *Événement seul vers HA (automatisation)* se contente de signaler, une automatisation décide. Les boutons signalent toujours leur événement, même attribués.

Le redémarrage d’urgence (toucher 5×, puis glisser vers le bas) est préréglé et redémarre l’app quand elle bloque.

</details>
<!-- /help:gestures -->

<a id="local-settings-access"></a>
<details>
<summary>Paramètres sur l’écran (verrou, PIN)</summary>

*Système › Accès et entités › Paramètres sur l'écran* décide quand les réglages peuvent s’ouvrir au mur :

| Option | Connecté à HA | Sans connexion |
|---|---|---|
| Toujours (par défaut) | ouvert | ouvert |
| Toujours, avec code PIN | après le PIN | après le PIN |
| Seulement sans connexion | verrouillé | ouvert |
| Seulement sans connexion, avec code PIN | verrouillé | après le PIN |
| Jamais | verrouillé | verrouillé |

Cela vaut pour tous les accès (glissement, engrenage, gestes, boutons) et pour les réglages Android. L’option est stockée sur l’écran et vaut aussi sans Home Assistant. Tant que c’est verrouillé, les autres applis qui passent au premier plan sont refermées. Le PIN (4 à 8 chiffres) se règle dans la même carte ; l’écran ne stocke qu’un hachage salé.

</details>

<details>
<summary>Redémarrer l’écran</summary>

Page de réglages de l’écran › *Système › Maintenance et avancé › Redémarrer le panneau*, ou l’action de geste/bouton *Redémarrer le panneau*. Cela passe par adb local sur l’écran, donc aussi sans connexion à Home Assistant. **La première fois :** Android demande *« Autoriser le débogage USB ? »* : cocher *Toujours autoriser depuis cet ordinateur* et toucher une fois *Autoriser*. *Redémarrer l’application* ne redémarre que HA Panel.

</details>

<details>
<summary>Zoom, balayage, bouton retour, animations</summary>

- **Zoom** est un facteur sur la densité système d’Android (100 % = système). Il change le nombre de colonnes des vues à sections comme une fenêtre de navigateur plus étroite. X2 et X2i vont jusqu’à 170 %.
- **Balayer entre les vues** : la page suit le doigt ; relâcher après 18 % de la largeur ou d’un geste rapide. Une encoche en haut montre la vue cible.
- **Bouton retour sur les sous-vues** : sans barre de titre, les sous-vues ont un bouton retour rond. Le désactiver si le tableau de bord a les siens (Bubble Card, navigation M3) ; **Par sous-vue › Modifier** le règle par page.
- **Animations** : `@keyframes` de card_mod, `spin` de button-card, GIF/WebP animés. Désactivées, elles économisent de l’énergie sur les écrans faibles ; elles sont de toute façon en pause pendant l’écran de veille et écran éteint.

</details>

<details>
<summary>Sections de la page de réglages de l’écran</summary>

| Section | Contenu |
|---|---|
| Commandes locales (en haut) | vue dédiée : thermostat, commuter les relais, minuteurs locaux – fonctionne sans HA |
| Tableau de bord et apparence | *Apparence* : clair/sombre, thème, mode nuit, zoom, barre de titre · *Utilisation* : son tactile, volume, zone tactile, animations, bouton retour |
| Écran | *Sans contact* : extinction automatique, éteint après · *Réveiller et garder éveillé* : toucher, proximité · *Luminosité* |
| Économiseur d’écran | afficher l’économiseur maintenant |
| Utilisateurs et modes | choisir le mode et l’utilisateur (si configuré) |
| Activités en direct et badges | notifications ouvertes, sourdine, son, position, directions de balayage, barre lumineuse, badges en direct |
| Gestes et boutons | enregistrer et attribuer des gestes, affectation des boutons |
| Système | connexion et infos, mise à jour, langue, maintenance (reconnecter, redémarrages, cache), avancé (Android, adb, journal) |

Mêmes sections et noms que HA Panel dans Home Assistant. Les écrans larges affichent la liste à gauche et la section à droite, les petits d’abord la liste.

</details>

<a id="local-controls"></a>
<details>
<summary>Commandes locales (thermostat, relais, minuteurs)</summary>

Vue dédiée à tout ce qui fonctionne sur l’écran sans Home Assistant : **thermostat** (s’il est activé dans HA), **relais** libres à commuter (nom et icône de l’interrupteur dans HA ; masquer sous *Matériel et présence › Relais et entrées › Dans les commandes locales* ; le relais du thermostat apparaît comme *Chauffage*) et **minuteurs** locaux (+1 min, Arrêter, démarrage rapide 1–30 min). S’ouvre depuis la première ligne des réglages, l’action de geste/bouton *Ouvrir les commandes locales*, le chemin `/<dashboard>/__local`, ou seule après environ 2 minutes sans HA si *Matériel et présence › Commandes locales › Si HA est indisponible* est sur *Afficher les commandes locales* (avec ou sans thermostat ; *Allumer l’écran pour cela*, désactivé par défaut, l’allume aussitôt). C’est aussi une étape de l’assistant *Réglages de base de l’écran*. La roue dentée et *Programme* suivent le verrouillage de *Réglages sur l’écran*.

</details>

<a id="camera-live-view-webrtc"></a>
<details>
<summary>Image en direct de la caméra (WebRTC)</summary>

Par défaut, les caméras passent par HLS : fonctionne sur tout écran et tout réseau, mais l'image a 2 à 3 secondes de retard. Avec **WebRTC**, elle est pratiquement en direct (app 3.4.12b3 et plus).

- À activer par écran sous *Matériel et présence › Image en direct de la caméra (WebRTC)*, dans l'app sous *Réglages › Matériel*, avec l'entité interrupteur *Image en direct de la caméra (WebRTC)* ou dans l'assistant *Réglages de base de l’écran* (étape *Caméras*). Désactivé par défaut.
- À l'activation, l'écran télécharge une fois un module vérifié depuis la version GitHub (7–12 Mo, contrôlé avec la somme de contrôle intégrée à l'app). *Télécharger maintenant* le récupère tout de suite, sinon il arrive à la première utilisation.
- Ouvrez ensuite une caméra en plein écran, touchez la pastille de connexion en haut à gauche et choisissez *WebRTC* (ou *mode de compatibilité WebRTC* si l'image est déformée). Le choix est enregistré par caméra et par écran. HLS reste le défaut et, si WebRTC échoue, l'écran repasse en HLS.
- Désactiver supprime le module ; *Supprimer* libère l'espace sans désactiver WebRTC (il se télécharge à nouveau au besoin). Les deux sont pleinement effectifs après le prochain redémarrage de l'app.
- Les caméras qui ne proposent que WebRTC (p. ex. certaines sonnettes) en ont besoin. Utilise environ 50–100 Mo de mémoire en plus pendant une image WebRTC ; pas d'interphone.

</details>

<details>
<summary>Événements de geste et un exemple</summary>

| Entité d’événement | Types d’événement |
|---|---|
| *Balayage* | `from_left`, `from_right`, `from_top`, `from_bottom` (un doigt depuis le bord), `left_2` … `down_3` (2–3 doigts) |
| *Toucher* | `double_1`, `triple_1`, `long_1`, `tap_2` … `long_3` (2–3 doigts) |
| *Geste* | vos propres gestes enregistrés, par nom |
| *Bouton n*, *Bouton marche/arrêt*, *Entrée n appui* | `short`, `double`, `triple`, `long` |

Un balayage à un doigt qui part du milieu de l’écran est un défilement normal et n’est pas signalé. Les panneaux dont l’écran tactile ne détecte qu’un doigt (p. ex. NSPanel Pro) n’ont que les balayages depuis le bord.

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
