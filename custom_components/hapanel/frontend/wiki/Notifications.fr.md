# Notifications, activités en direct et badges en direct

Envoyez des messages, barres de progression, comptes à rebours et cartes à un panneau, comme à l’app Companion de Home Assistant.

![Une activité en direct est balayée et continue comme badge pulsant dans la rangée de badges de la vue](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/live-badges.svg)

**Sur cette page :** [Démarrage rapide](#quick-start) · [Blueprint](#blueprint) · [Toucher et maintenir](#tap-and-hold) ·
[Activités en direct](#live-activities) · [Badges en direct](#live-badges) · [Cartes](#cards) · [Tous les champs](#all-fields) ·
[Sur le panneau](#on-the-display) · [Réglages](#settings)

<a id="quick-start"></a>
## Démarrage rapide

1. Chaque écran a l’action `notify.hapanel_<display>` (format Companion App). Pour plusieurs écrans ou pièces, utilisez `hapanel.notify`.
2. Envoyer un premier message :
   ```yaml
   action: notify.hapanel_kitchen
   data:
     title: Porte d’entrée
     message: On a sonné
     data:
       tag: doorbell
       notification_icon: mdi:doorbell
   ```
3. Renvoyer avec le même `tag` la met à jour ; `message: clear_notification` (avec le `tag`) la supprime.
4. Sans YAML : créez un script depuis le [blueprint](#blueprint).

> [!TIP]
> Les automatisations écrites pour `notify.mobile_app_*` fonctionnent avec peu ou pas de changements.

### Cas typiques

| Si … | alors … |
|---|---|
| le lave-linge tourne | activité en direct avec `progress` de son capteur, `badge_text: auto` affiche le temps restant dans le badge |
| on sonne | `popup: true` + `card` (caméra) ouvre tout de suite un pop-up |
| un toucher doit montrer un thermostat au lieu de Plus d’infos | `entity_id: climate.salon` + `card: thermostat` |
| l’activité ne doit pas couvrir le tableau de bord | `badge: true` : elle apparaît en badge en direct |
| c’est terminé | `end_when` la termine seule, ou `message: clear_notification` avec le même `tag` |
| personne n’est dans la pièce | les activités en direct attendent, invisibles ([Présence](Presence.md)) |
| vous voulez du calme | maintenir une notification › muet (celle-ci, toutes ou pour un moment) |

<a id="blueprint"></a>
## Blueprint : notifications sans YAML

L’intégration installe elle-même le blueprint de script **HA Panel – Mitteilung, Live-Aktivität oder Karte**
(*Paramètres › Automatisations et scènes › Blueprints*). Créez un script : l’exécuter envoie, le relancer met à jour,
avec *Beenden* activé la notification disparaît. Les champs texte acceptent des modèles, p. ex. `{{ states('sensor.lave_linge_reste') }}`.

1. Ouvrir les blueprints : [Ouvrir dans Home Assistant](https://my.home-assistant.io/redirect/blueprints/)
2. Choisissez le blueprint puis **Créer un script**.

| Section | Champs | Devient |
|---|---|---|
| Ziel (cible) | écrans ou pièces, *Kennung* | cible, `tag` |
| Inhalt (contenu) | titre, texte, icône, couleur, importance, reste affichée, disparaît après, image, son | `title`, `message`, `notification_icon`, `color`, `importance`, `sticky`, `timeout`, `image`, `sound` |
| Live-Aktivität | activité en direct, progression depuis une entité, compte à rebours, affichage (barre/badge), fin automatique à un état, texte du badge | `live_update`, `progress`, `chronometer`/`when`, `badge`, `end_when`, `badge_text` |
| Tippen und Halten (toucher et maintenir) | entité, type de carte, carte, taille, carte tout de suite, action au toucher, action au maintien | `entity_id`, `card`, `card_size`, `popup`, `tap_action`, `hold_action` |

La section *Tasten und Hervorhebung* (boutons et mise en évidence) ajoute des boutons de minuteur pour un nom de minuteur, vos propres `actions`, le bord lumineux et un son répété.

> [!TIP]
> Blueprint absent (p. ex. supprimé) ? Redémarrez Home Assistant ou [importez-le ici](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fraw.githubusercontent.com%2Fchochb%2FHA-Panel-Integration%2Fmain%2Fcustom_components%2Fhapanel%2Fblueprints%2Fscript%2Fnotify.yaml).

**Sonnette et question :** deux blueprints d’automatisation sont fournis (même endroit, *Créer une automatisation*) :
**HA Panel – Türklingel auf den Displays** réveille les écrans et montre la caméra de la porte avec *Öffnen* (lance
votre script) et *Fertig* ; **HA Panel – Frage an die Displays** pose une question avec jusqu’à trois réponses, chacune
lance son propre script. La première réponse sur un écran la ferme partout.

<a id="tap-and-hold"></a>
## Ce qu’ouvrent toucher et maintenir

Une règle pour bannières, activités et badges en direct : **d’abord `tap_action` / `hold_action`, puis la `card`, puis
l’`entity_id`** (Plus d’infos).

| Où | Toucher | Maintenir |
|---|---|---|
| Bannière | `tap_action`, sinon `card`, sinon la vue avec `entity_id` | `hold_action`, sinon le menu muet |
| Activité en direct (grande) | `tap_action`, sinon `card`, sinon Plus d’infos de `entity_id` | `hold_action`, sinon le menu muet |
| Badge en direct (*Toucher un badge : activité*, par défaut) | déplie l’activité | `card`, sinon Plus d’infos de `entity_id` |
| Badge en direct (*Toucher un badge : entité*) | `card`, sinon Plus d’infos de `entity_id` | déplie l’activité |
| Badge dans l’économiseur | comme le badge ; *Toucher dans l’économiseur* décide s’il reste | – |

Une carte sans `entity_id` fonctionne aussi (app 3.4.5+) ; avant, maintenir un badge n’ouvrait que Plus d’infos.
Lecteurs et entités météo : voir *Toucher la lecture/la météo* sous [Badges en direct](#live-badges).

<a id="live-activities"></a>
## Activités en direct

```yaml
action: notify.hapanel_kitchen
data:
  title: Lave-linge
  message: encore 40 min
  data:
    tag: washer
    live_update: true
    progress: 60
    progress_max: 100
    notification_icon: mdi:washing-machine
    entity_id: switch.washing_machine
    end_when: {entity_id: sensor.washer_state, state: [off, idle]}
```

- **Progression :** `progress` / `progress_max`. **Compte à rebours :** `chronometer: true` + `when` (horodatage, ou secondes avec `when_relative: true`).
- **Mettre à jour :** renvoyer avec le même `tag`. **Terminer :** `end_when` la termine seule dès que l’entité atteint un des
  états ou n’existe plus – aussi après un redémarrage de Home Assistant (intégration 3.1.4+) ; sinon
  `message: clear_notification`. Sans `timeout` ni `end_when`, une activité se termine 8 heures après la dernière mise à jour.
- **Barre ou badge :** `badge: true` l’affiche tout de suite en badge (sans barre), `badge: false` toujours en barre ;
  absent = réglage de l’écran *Afficher l’activité en direct*.
- Vers tous les écrans : `hapanel.notify` avec tous les écrans ou pièces ; chaque écran décide comment l’afficher
  (mode badge, économiseur, [présence](Presence.md)).

<a id="voice-timers"></a>

### Minuteurs vocaux et minuteurs d’automatisations

- Les **minuteurs vocaux** (*« Mets un minuteur pizza de 5 minutes »*, app 3.4.6+) apparaissent d’eux-mêmes comme activité en direct sur l’écran auquel vous avez parlé – sans automatisation. Pause, ajout de temps et annulation arrivent directement. Ils suivent les mêmes réglages (barre ou badge, économiseur, présence).
- **À la fin d’un minuteur vocal**, l’intégration envoie une notification en direct à l’écran où il a été réglé – simple information, sans boutons : un minuteur terminé est terminé (on le prolonge tant qu’il tourne). La toucher ou la balayer la confirme ; elle disparaît alors sur tous les écrans et `mobile_app_notification_cleared` est déclenché une fois avec `tag: timer_<8 derniers caractères de l’ID>` – p. ex. pour arrêter un script de sonnerie sur HomePods ou la TV. Réglages : *Minuteurs et activités en direct › Minuteur › Notification en fin de minuteur* (activé), *Son en fin de minuteur*, *Sonnerie* et *Bord lumineux en fin de minuteur* (désactivé). Si votre propre automatisation signale aussi les minuteurs terminés, excluez-y l’écran du minuteur, sinon il s’affiche deux fois.
- **Modifier un minuteur vocal en cours** (app 3.4.6+, intégration 3.2.7+) : touchez son activité en direct (barre, badge déplié ou économiseur) pour *+5 min*, *Temps restant …* (curseur, fixe le temps restant), *Pause*/*Reprendre* et *Arrêter*. Ces boutons modifient le minuteur lui-même ; l’événement `mobile_app_notification_action` est déclenché comme d’habitude avec `tag: voice_timer:<id>`. *Pause*/*Reprendre* à partir de l’app 3.4.7, intégration 3.2.8 (aussi pour les minuteurs reflétés d’autres écrans).
- **Son en fin de minuteur :** *Minuteurs et activités en direct › Minuteur › Son en fin de minuteur* – *Désactivé*, *Son système*, *Alarme* ou un des sons du mot d’activation – trois fois ou jusqu’à confirmation. Via l’icône œil aussi comme entité de sélection de l’appareil, p. ex. pour le couper par automatisation en l’absence de tous. Les minuteurs sonnent aussi quand les notifications sont muettes (*Do not disturb*, *Sleep*) ; pour les faire taire dans un mode, réglez le son sur *Désactivé* dans ce mode (intégration 3.2.8, app 3.4.7, voir [Modes](Modes.fr.md)).
- Les **minuteurs** (`timer.*`) lancés par des automatisations ou scripts ne s’affichent pas d’eux-mêmes. Envoyez pour eux une activité en direct avec votre propre `tag` (compte à rebours avec `chronometer: true` + `when`), vers un ou plusieurs écrans.
- N’envoyez pas en plus une activité en direct pour un minuteur vocal – il apparaîtrait deux fois.
- Un minuteur vocal réglé sur un autre satellite (p. ex. une enceinte dans une autre pièce) n’apparaît pas sur le panneau.

<a id="timers"></a>

### Minuteurs sans la voix, sur d'autres écrans et depuis des automatisations

Intégration 3.2.7+, app 3.4.6+. Tous les réglages de minuteur se trouvent dans la zone *Minuteurs et activités en direct*, carte *Minuteur* (avant : *Voix › Affichage*).

- **Une liste de minuteurs par écran (intégration 3.2.8b3+, app 3.4.7b5+, Home Assistant 2026.12+) :** chaque écran a une liste de minuteurs (`timer_list.<écran>_minuteurs` ; en mode ESPHome celle de l'appareil ESPHome). C'est l'endroit central pour tous les minuteurs : voix, automatisations et scripts (`timer_list.create_timer` avec la liste de l'écran, ou `hapanel.start_timer`), geste, bouton et page de réglages y créent leurs minuteurs, et HA Panel les affiche selon les réglages de cette carte. Les minuteurs lancés sur l'écran apparaissent ainsi aussi dans les cartes minuteur et sur le téléphone. Comme les minuteurs ESPHome, ils sont en mémoire dans Home Assistant (perdus au redémarrage). Seulement sans liste ou sans connexion, l'app lance un minuteur local.
- **Appui sur le minuteur** (par écran) : *Afficher les boutons* (par défaut : *+5 min*, *Temps restant …*, *Pause*/*Reprendre*, *Arrêt*), *Carte en pop-up* (`timer-list`, `custom:m3-timer-card` ou une autre carte du tableau de bord avec une liste de minuteurs – réglages de la première carte de ce type), *Ouvrir une page* ou *Plus d'infos* (la liste de minuteurs).
- **Démarrer sans la voix :** fonction de geste ou de touche *Démarrer un minuteur* (*Gestes et touches*), ou *Démarrer un minuteur* sur la page des réglages de l'écran. Un curseur choisit la durée.
- **Les minuteurs locaux tournent dans l'app :** même sans connexion à Home Assistant, ils survivent à un redémarrage de l'app et ressemblent exactement aux minuteurs vocaux – activité en direct avec *+5 min*, *Temps restant …*, *Pause*/*Reprendre* et *Arrêt*. La notification de fin suit les réglages de minuteur de l'écran (notification, son, sonnerie, bord lumineux).
- **Afficher les minuteurs des autres écrans :** avec cette option, un écran affiche aussi les minuteurs des autres écrans – même activité en direct, mêmes boutons, avec le nom de l'écran dessous. Les boutons modifient le minuteur là où il tourne. À la fin, chaque écran affiche la notification selon ses propres réglages ; la confirmer sur un écran la supprime partout.
- **Depuis des automatisations et scripts :** l'action `hapanel.start_timer` (*Démarrer un minuteur*) avec écrans ou zones, `duration` et `name` facultatif démarre le même minuteur local. Depuis l'intégration 3.2.8b3, il va dans la liste de minuteurs de l'écran (voir ci-dessus).
- **Événement `hapanel_timer_finished` :** déclenché à la fin d'un minuteur d'écran (local ou vocal) avec `device_id`, `display`, `timer_name`, `duration` (s), `source` (`local` ou `voice`), `timer_id` et `tag` (tag de la notification de fin, pour `clear_notification`).
- **Blueprint *HA Panel – Timer* :** les deux parties sont facultatives. *Démarrer un minuteur* : un déclencheur au choix (bouton, télécommande Zigbee, heure) démarre un minuteur sur les écrans choisis. *Minuteur terminé* : vos propres actions (p. ex. son sur des enceintes), éventuellement seulement pour certains écrans ou types de minuteur, puis suppression de la notification de fin après quelques secondes.

<!-- help:live-badges -->
<a id="live-badges"></a>

## Badges en direct

![Badges en direct](../images/wiki/help/badges.fr.svg)

Les activités en direct, comme le lave-linge ou la lecture, apparaissent sous forme de barres lumineuses au bord. Un balayage les réduit en badges dans la barre de la vue.

La position place les badges avant, au milieu ou après les badges existants. Choisir toutes les vues ou certaines vues. Si activée, une barre est créée sur les vues qui n’en ont pas et reste masquée sans activité en direct.

<!-- /help:live-badges -->

- **Balayer vers le haut, la droite ou tout à gauche** transforme une activité en badge (un demi-balayage à gauche montre
  toujours *muet* et *supprimer*). Sans badges dans la vue, une rangée apparaît rien que pour les badges en direct.
- La bordure pulse doucement dans la `color` de la notification. Les mises à jour avec le même `tag` changent le badge ;
  `clear_notification` le retire.
- **Texte du badge** (`badge_text`, app 3.4.5+) :

  | `badge_text` | Le badge montre | Exemple |
  |---|---|---|
  | absent | icône, titre et progression | icône, « Lave-linge · 60 % » |
  | `auto` | seulement la valeur : temps restant, sinon progression, sinon icône seule | icône, « 42 min » / « 1:05 h » / « 60 % » |
  | `""` (vide) | icône seule | icône |
  | tout texte | ce texte | icône, « 180 °C » |

- **Lecture et météo :** si `entity_id` est un lecteur ou une entité météo, `card` (avec `popup`) ou `clickAction`
  décident de ce qu’ouvre un toucher ; sinon Plus d’infos. *Toucher la lecture* et *Toucher la météo*
  (*Économiseur* › *Lecture* / *Météo* : carte en pop-up, page ou Plus d’infos) ne valent que dans l’économiseur.

Par écran dans Home Assistant (barre latérale *HA Panel* › écran › **Badges en direct**) :

| Réglage | Options |
|---|---|
| Afficher l’activité en direct | **en barre** (défaut : grande en haut, un balayage en fait un badge) / **en badge** (tout de suite en badge, disparaît à la fin) |
| Dans l’économiseur | activé (défaut) / désactivé – les activités en cours apparaissent en badges en haut de l’économiseur |
| Toucher dans l’économiseur | **l’économiseur reste** (détails par-dessus) / **fermer l’économiseur** (puis détails sur le tableau de bord) |
| Une seule ligne (économiseur) | désactivé (défaut) / activé – tous les badges sur une ligne ; s’ils ne tiennent pas avec le texte, icônes seules (app 3.4.5+) |
| Icône du mode | icône du mode actif (p. ex. Ne pas déranger) à gauche dans la rangée de badges de l’économiseur |
| Rangée de badges | vues, rangée sur les vues sans badges, position (gauche / centre / droite) |
| Toucher un badge | **activité** (défaut : toucher déplie, maintenir ouvre carte/entité) / **entité** (inversé) |

Dans *Économiseur › Lecture › Vue « Lecture en cours »*, choisissez où se placent les badges pendant la musique :
**bord supérieur** (défaut), **bord inférieur** ou **sous l’horloge et la météo** ; horloge, météo et pochette s’écartent (app 3.4.5+).
Avec la [présence](Presence.md), un écran peut masquer activités et badges tant que personne n’est là.

<a id="cards"></a>
## Cartes dans les notifications

`card` accepte une carte comme dans le tableau de bord, une liste de cartes (en pile) ou – app 3.4.5+ – **seulement le
type de carte**. Une carte sans `entity` reçoit l’`entity_id` de la notification ; l’entité s’ouvre ainsi en carte
thermostat au lieu de Plus d’infos :

```yaml
data:
  tag: heating
  entity_id: climate.living_room
  card: thermostat          # ou custom:mushroom-climate-card, tile, …
```

Carte complète avec caméra qui s’ouvre tout de suite :

```yaml
action: notify.hapanel_living_room_wall_display_xl
data:
  title: Porte d’entrée
  message: Quelqu’un est à la porte
  data:
    tag: door
    importance: high
    popup: true             # s’ouvre à l’arrivée ; avec timeout il se ferme avec la notification
    card_size: wide         # normal (défaut), wide, fullscreen
    card:
      type: picture-entity
      entity: camera.front_door
```

<a id="all-fields"></a>
<details>
<summary>Tous les champs <code>data</code></summary>

| Champ | Effet |
|---|---|
| `tag` | remplace une notification de même tag ; nécessaire pour `clear_notification` et les mises à jour |
| `notification_icon`, `color` | icône et couleur de la bannière |
| `image` | image dans la bannière (chemin HA ou URL) |
| `actions` | boutons (`action`, `title`, `uri`) ; appuyer déclenche `mobile_app_notification_action` comme la Companion App |
| `actions` → `behavior: duration` | le bouton ouvre d’abord une petite carte avec un curseur de durée ; l’événement contient alors aussi `duration` (secondes) (app 3.4.6+) |
| `actions` → `HAPANEL_TIMER_ADD` / `HAPANEL_TIMER_DONE` | boutons de minuteur : nouveau minuteur nommé `timer_name` sur le `timer_list` de l’écran (durée du `duration` du bouton ou du curseur) / simple acquittement ; la notification disparaît sur tous les écrans ayant le même `tag`, l’événement est envoyé comme d’habitude. `timer_entity` optionnel choisit le `timer_list` (intégration 3.2.7+) |
| `actions_visible` | `true` affiche les boutons tout de suite au lieu d’un appui long |
| `edge_glow` | `true` ou une couleur : le bord de l’écran pulse tant que la notification est ouverte (pas repliée) |
| `sound_repeat` | joue le son _n_ fois (toutes les 3 s) tant que la notification est ouverte |
| `sticky`, `timeout` | reste jusqu’au balayage / disparaît après _n_ secondes |
| `importance` / `priority` | `high` sonne aussi quand le son est réglé sur *importantes seulement* |
| `sound` | `true` / `false` par notification |
| `sound` | aussi un nom : `alarm` (son d’alarme, env. 3 s) ou `blip` / `chime` / `computer` / `robot` / `click` (sons du mot d’activation ; app 3.4.6+) |
| `live_update`, `progress`, `progress_max` | activité en direct avec barre de progression |
| `chronometer`, `when`, `when_relative` | activité en direct avec compte à rebours |
| `badge` | `true` = tout de suite en badge, `false` = toujours en barre ; absent = réglage de l’écran |
| `badge_text` | texte du badge : `auto` = valeur seule (temps restant, sinon %), `""` = icône seule, sinon ce texte ; absent = titre et progression (app 3.4.5+) |
| `end_when` | `{entity_id: sensor.lave_linge, state: [off, idle]}` termine l’activité à l’un de ces états ou si l’entité disparaît, aussi après un redémarrage (intégration 3.1.4+) |
| `tap_action`, `hold_action` | comme dans le tableau de bord : `navigate`, `more-info`, `toggle`, `perform-action`, `url` ; ou `clickAction` / `longClickAction` en texte (chemin, `entityId:<id>`, `#pop-up`) |
| `entity_id` (ou `clickAction: entityId:<id>`) | entité pour toucher/maintenir : Plus d’infos, ou insérée dans la `card` |
| `card` | carte, liste de cartes ou seulement le type de carte (app 3.4.5+) ; voir [Cartes](#cards) |
| `card_size` | taille du pop-up : `normal` (défaut), `wide`, `fullscreen` |
| `popup` | `true` ouvre le pop-up de carte dès l’arrivée – avec `timeout` il se ferme avec la notification (app 3.3.2b2+) |

Messages spéciaux : `clear_notification` (avec `data.tag`), `command_screen_on`, `command_screen_off`.
Balayer une notification déclenche `mobile_app_notification_cleared`.
Tant qu’un écran est hors ligne, HA garde les notifications et les livre à la reconnexion.

`hapanel.notify` accepte des écrans (`device_id`) ou des pièces (`area_id`) et les mêmes `message`, `title` et `data`
que `notify.hapanel_*`.

</details>

<a id="on-the-display"></a>
<details>
<summary>Sur le panneau : pile, balayage, muet</summary>

- Les bannières apparaissent en haut dans votre thème. Plusieurs ouvertes **s’empilent comme sur iOS** ; touchez la pile
  pour la déplier (nombre, *moins*, *tout effacer*).
- Les activités masquées deviennent des badges en direct. Badges désactivés : une **barre lumineuse** s’allume en haut
  (pulsation, lueur, ligne ou rien) ; touchez-la ou balayez vers le bas pour les revoir.
- **Demi-balayage à gauche** pour *muet* et *supprimer*. Notifications normales : complètement à gauche supprime,
  haut/bas/droite masque seulement. Activités en direct : haut, droite ou complètement à gauche les réduit en badge.
- **Maintenez** une notification (sans `hold_action`) pour couper le son : celle-ci, toutes celles en cours, ou toutes
  pendant 15 min, 1 h, 4 h ou jusqu’à 7 h. Muet = pas de bannière, pas de son, pas de réveil.

</details>

<a id="settings"></a>
<details>
<summary>Réglages</summary>

Sur le panneau : page de réglages › **Notifications** (position haut/milieu/bas, distance au bord, sens de balayage,
son désactivé/importantes/toujours, à la notification (rien/veille/tableau de bord, les importantes réveillent
toujours), durée d’affichage, style de barre lumineuse, son de test, badges en direct oui/non, toutes les vues ou vue
d’accueil, position).
Dans HA : interrupteur *Notifications muettes*, capteur *Notifications* (nombre de notifications ouvertes).

</details>
