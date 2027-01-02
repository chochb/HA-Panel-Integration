# Notifications, minuteurs et activités en direct

Envoyer des messages, des barres de progression, des comptes à rebours et des cartes à un écran, comme à l’app Companion de Home Assistant. Les minuteurs lancés par la voix, un geste ou une automatisation apparaissent de la même façon.

![Activités en direct sur l’écran](../images/wiki/a/a-live.webp)

1. **Activité en direct** avec progression, p. ex. le lave-linge ; le même `tag` la met à jour.
2. **Notification** avec l’heure ; un glissement l’écarte.
3. **Bord lumineux** en haut, p. ex. quand un minuteur se termine.

![Une activité en direct est balayée et continue comme badge pulsant](../images/wiki/live-badges.fr.svg)

<a id="quick-start"></a>

## Mise en place

![Zone Activités en direct et badges dans HA Panel](../images/wiki/badges-setup.fr.jpg)

1. **HA Panel** › écran › zone **Activités en direct et badges**.
2. **Activités en direct** : barre ou badge, toucher, seulement en cas de présence.
3. **Badges dans le tableau de bord** : sur quelles vues et où dans la barre.
4. **Notifications depuis Home Assistant** : modèles prêts pour notification, sonnette et question, sans YAML ([blueprints](#blueprint)).

Le premier message en YAML utilise l’action `notify.hapanel_<écran>` (plusieurs écrans ou pièces : `hapanel.notify`) :

```yaml
action: notify.hapanel_cuisine
data:
  title: Porte d’entrée
  message: On a sonné
  data:
    tag: sonnette
    notification_icon: mdi:doorbell
```

Renvoyer avec le même `tag` = mettre à jour ; `message: clear_notification` (avec le `tag`) la supprime. Les minuteurs ont leur propre zone, voir [Minuteurs](#timers).

Les automatisations écrites pour `notify.mobile_app_*` fonctionnent avec peu ou pas de changements.

## Cas typiques

| Je veux … | Comment |
|---|---|
| le temps restant du lave-linge | activité en direct avec `progress`, `badge_text: auto` |
| la caméra de la porte tout de suite quand on sonne | `popup: true` + `card` (caméra), ou blueprint *Türklingel* |
| une carte thermostat au toucher au lieu de Plus d'infos | `entity_id: climate.salon` + `card: thermostat` |
| que l’activité ne cache pas le tableau de bord | `badge: true` (badge en direct) |
| qu’elle se termine seule | `end_when` avec les états de fin |
| un minuteur de cuisine sans la voix | geste/bouton *Démarrer un minuteur*, ou `hapanel.start_timer` |
| une vue ou la caméra de la porte quand on sonne | `hapanel.navigate` ou `hapanel.show_camera`, voir [plus bas](#navigate-camera) |
| du calme un moment | maintenir une notification › sourdine, ou un [mode](Modes.md) |

## En détail

<details><summary>Afficher une vue ou une caméra depuis une automatisation</summary>
<a id="navigate-camera"></a>

Deux actions (intégration 3.2.9, app 3.4.8) pour des écrans ou des pièces. Les deux allument l’écran.

```yaml
# ouvrir une vue, retour après 2 minutes là où était l’écran
action: hapanel.navigate
data:
  device_id: <écran>
  path: /dashboard-home/securite   # ou seulement "securite" pour une vue du tableau de bord de l’écran
  return_after: "00:02:00"

# caméra en direct en plein écran au-dessus de la vue actuelle
action: hapanel.show_camera
data:
  area_id: entree
  entity_id: camera.sonnette
  duration: "00:02:00"   # facultatif, sans lui l’image reste jusqu’au toucher
  tag: porte              # facultatif
```

`show_camera` laisse le tableau de bord tel quel en dessous. Toucher l’image la ferme. Un nouvel appel remplace l’image ; `notify` avec le message `clear_notification` et le même `tag` la ferme, par ex. quand la porte a été ouverte. L’image arrive en HLS comme dans les cartes caméra, donc avec quelques secondes de retard sur le direct.

</details>

<details><summary>Blueprints : sans YAML</summary>
<a id="blueprint"></a>

L’intégration installe elle-même ces blueprints (*Paramètres › Automatisations et scènes › Blueprints*, [ouvrir](https://my.home-assistant.io/redirect/blueprints/)) :

| Blueprint | Crée | Fait |
|---|---|---|
| **HA Panel – Mitteilung, Live-Aktivität oder Karte** | script | message, activité en direct ou carte ; relancer = mettre à jour, avec *Beenden* = supprimer |
| **HA Panel – Türklingel auf den Displays** | automatisation | réveille les écrans, affiche la caméra de la porte avec *Öffnen* et *Fertig* |
| **HA Panel – Frage an die Displays** | automatisation | question avec jusqu’à trois réponses, chacune lance un script |
| **HA Panel – Timer** | automatisation | lance des minuteurs (bouton, télécommande, heure) et/ou réagit aux minuteurs terminés |

Dans **HA Panel**, chaque modèle apparaît aussi là où on en a besoin : zone **Activités en direct et badges**, carte **Notifications depuis Home Assistant** (notification, sonnette, question), et zone **Minuteur**, carte *Lancer des minuteurs* (ligne *Depuis des automatisations*). La ligne indique s’il est utilisé ; *Ouvrir* mène aux blueprints dans Home Assistant, *Afficher* liste les automatisations ou scripts qui l’utilisent déjà.

Les champs texte acceptent des templates, p. ex. `{{ states('sensor.lave_linge_restant') }}`. Blueprint absent ? Redémarrer Home Assistant ou l’[importer](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fraw.githubusercontent.com%2Fchochb%2FHA-Panel-Integration%2Fmain%2Fcustom_components%2Fhapanel%2Fblueprints%2Fscript%2Fnotify.yaml).

</details>

<details><summary>Activités en direct</summary>
<a id="live-activities"></a>

```yaml
action: notify.hapanel_cuisine
data:
  title: Lave-linge
  message: encore 40 min
  data:
    tag: lave_linge
    live_update: true
    progress: 60
    progress_max: 100
    notification_icon: mdi:washing-machine
    entity_id: switch.lave_linge
    end_when: {entity_id: sensor.lave_linge_etat, state: [off, idle]}
```

| Champ | Effet |
|---|---|
| `progress` / `progress_max` | barre de progression |
| `chronometer: true` + `when` | compte à rebours (horodatage, ou secondes avec `when_relative: true`) |
| `end_when` | se termine seule à l’un des états ou quand l’entité disparaît, aussi après un redémarrage |
| `badge` | `true` = badge en direct tout de suite, `false` = toujours une barre, absent = réglage de l’écran |
| `badge_text` | `auto` = seulement la valeur (temps restant, sinon %), `""` = seulement l’icône, sinon le texte |

Sans `timeout` ni `end_when`, une activité en direct se termine 8 heures après sa dernière mise à jour. Envoyée à plusieurs écrans, chacun décide de l’affichage (badge, écran de veille, [présence](Presence.md)).

</details>

<details><summary>Minuteurs</summary>
<a id="voice-timers"></a>
<a id="timers"></a>

Chaque écran a une liste de minuteurs (`timer_list.<écran>_timers`, Home Assistant 2026.12+). Tous les minuteurs y arrivent : voix (*« Mets un minuteur pizza de 5 minutes »*), geste ou bouton *Démarrer un minuteur*, page de réglages de l’écran, `timer_list.create_timer` et `hapanel.start_timer`. Ils apparaissent aussi dans les cartes minuteur et sur les téléphones. Sans liste de minuteurs ni connexion, l’app fait tourner un minuteur local.

![Zone Minuteur dans HA Panel](../images/wiki/timer-setup.fr.jpg)

1. **HA Panel** › écran › zone **Minuteur**.
2. **Lancer des minuteurs** : par la voix, un geste, un bouton ou des automatisations.
3. **Quels minuteurs** : minuteurs d’autres écrans et services, leur apparence, toucher le minuteur.
4. **À la fin** : message et bord lumineux, sonnerie, durée et volume, sonner seulement en cas de présence.

Les réglages en détail :

| Réglage | Effet |
|---|---|
| Appui sur le minuteur | *Afficher les boutons* (+5 min, temps restant, pause/reprendre, arrêt), *Carte en pop-up*, *Ouvrir une page* ou *Plus d'infos* |
| Minuteurs d’autres écrans | même activité en direct avec le nom de l’écran ; les boutons agissent là où tourne le minuteur |
| Minuteurs d’autres services | minuteurs qui ne viennent pas de HA Panel, p. ex. entrées minuteur, minuteurs Google Home ou Alexa, fin de programme d’appareils ; voir [plus bas](#timers-of-other-services) |
| Message sur l’écran | message de fin sur l’écran ; le confirmer l’efface partout; Bord lumineux: le bord de l’écran pulse |
| Sonne sur | *Nulle part* (seulement le message, p. ex. quand une automatisation gère le son), *Écran*, *Haut-parleur* (l'écran reste silencieux ; si le haut-parleur est injoignable, l'écran sonne) ou *Les deux*. Avec *Haut-parleur* et *Les deux*, le **haut-parleur** suit en dessous (proposé depuis l'économiseur musique). Réglable par [mode](Modes.md) (p. ex. *Sommeil* : *Nulle part*) ; par défaut, les minuteurs sonnent dans tous les modes |
| Sonnerie | un seul son pour l'écran et le haut-parleur : son système, alarme, les sons de l'assistant vocal, les sonneries **Oxygen … Argon** (Android) et **Voice PE** ou un **fichier son personnel** (`/local/…`, `/media/…`). Les sonneries sonnent pareil partout ; pour les autres, le haut-parleur joue un carillon. *Écouter* le joue |
| Durée de la sonnerie | court (3×), 30 s, 1, 2 ou 5 min, ou jusqu'à confirmation (10 min max.) ; écran et haut-parleur |
| Annoncer | *Nom*: le haut-parleur sonne et dit en plus « Le minuteur … est terminé » ; la sonnerie baisse pendant l'annonce. Pas de carillon Music Assistant avant la sonnerie · *Nom + pièce*: pour les minuteurs des autres écrans : le haut-parleur de cet écran dit aussi où le minuteur tournait (« Le minuteur Pizza de la pièce Cuisine est terminé ») ; pièce = zone de l'écran, sinon son nom |
| Sonner seulement si quelqu’un est là | *Autres*: pour les minuteurs des autres écrans : sonne ici (et sur le haut-parleur de cet écran) seulement si la présence de l’écran voit quelqu’un ; sinon le message arrive sans son et se met à sonner si quelqu’un entre pendant que ça sonne encore. Sans présence : comme réglé. L’écran où tournait le minuteur sonne toujours · *Tous*: pour les minuteurs lancés sur cet écran : si la présence ne détecte personne ici, l’écran et son haut-parleur restent silencieux – mais seulement si au moins un autre écran sonne parce que quelqu’un y est ; sinon il sonne ici comme d’habitude (repli). Si quelqu’un arrive pendant que ça sonne encore, ça sonne ici aussi. Les minuteurs lancés par l’app sans Home Assistant sonnent toujours ici. Désactivé par défaut |
| Volume de la sonnerie | volume du haut-parleur pendant la sonnerie (20–100 %). Ensuite, HA Panel rétablit le volume précédent, même après un arrêt sur l'écran, à la voix ou avec Siri ; la musique reprend à l'ancien volume. Par défaut : comme le lecteur |

**Arrêter la sonnerie :** toucher ou balayer la notification de fin sur un écran, dire le mot d’activation ou **« Stop »** pendant la sonnerie (sans mot d’activation, comme le Voice PE), ou arrêter le haut-parleur – p. ex. *« Dis Siri, stop »* sur un HomePod. Tout redevient silencieux sur chaque écran et haut-parleur.

Pour les automatisations : événements `hapanel_timer_finished` (`device_id`, `display`, `timer_name`, `duration`, `source`, `timer_id`, `tag`), `hapanel_timer_acknowledged` (`tag`, `device_id`, `display`, `source` : `display`, `voice` ou `speaker`), action `hapanel.start_timer` (écrans ou pièces, `duration`, `name`). N’envoyez pas d’activité en direct en plus pour un minuteur vocal, il apparaîtrait deux fois. Entrées minuteur (`timer.*`) et minuteurs d’autres services : voir plus bas.

<a id="timers-of-other-services"></a>

### Minuteurs d’autres services

Sous **Minuteurs d’autres services**, vous choisissez des entités minuteur par écran (minuteurs d’entraide, listes de minuteurs, capteurs avec liste de minuteurs). Leurs minuteurs s’affichent et se comportent alors comme ceux de HA Panel (activité en direct, badge, message de fin, sonnerie selon les réglages de cet écran, *Sonner seulement en cas de présence*, *Annoncer la pièce*). HA Panel reconnaît seul le type d’entité :

| Entité | Exemples | Boutons |
|---|---|---|
| Entrée minuteur `timer.*` | entrées, automatisations | pause/reprise, +5 min, temps restant, arrêt |
| Liste de minuteurs `timer_list.*` | Voice PE, satellites ESPHome, autres intégrations (HA 2026.12+) | ce que la liste permet |
| Liste de minuteurs dans un attribut | Google Home `sensor.<piece>_timers` (`timers`), Alexa Media `sensor.<echo>_next_timer` (`sorted_active`), HOMEii (`timers`) | aucun ; Google : arrêt |
| Heure de fin ou temps restant | capteurs d’horodatage (fin de programme lave-vaisselle, four), capteurs de durée, entités avec `end_time`, `finishes_at`, `start_time` + `duration`, `remaining` | aucun ; action d’arrêt propre en option. Uniquement via *Chercher les minuteurs d'appareils* |

**Chercher les minuteurs d'appareils** récupère ces entités dans vos tableaux de bord, avec les réglages de la [timer-bar-card](https://github.com/rianadon/timer-bar-card) (`active_state`, `pause_state`, `start_time`, `end_time`, `duration`, `remain_time`). Un minuteur est terminé quand il disparaît à son heure de fin ou que le service signale qu’il sonne ; s’il disparaît avant, il a été annulé. Les listes de minuteurs des écrans HA Panel ne sont pas proposées ici, elles passent par *Afficher les minuteurs des autres écrans*.

</details>

<!-- help:live-badges -->
<details><summary>Badges en direct</summary>
<a id="live-badges"></a>

![Badges en direct](../images/wiki/help/badges.fr.svg)

![Activité en direct en badge](../images/wiki/a/a-live-badges.webp)

1. **En badge** : la même activité se place dans la barre de badges (pourcentage ou temps restant).
2. Les **badges du tableau de bord** restent à côté ; *Badges dans le tableau de bord* règle où les badges en direct s’insèrent.

Les activités en direct, comme le lave-linge ou la lecture, apparaissent sous forme de barres lumineuses au bord. Un balayage les réduit en badges dans la barre de badges de la vue.

*Position* règle où les badges en direct se placent parmi les badges existants : avant, au centre ou après. Toutes les vues ou certaines. Sur les vues sans badges, une barre est créée et disparaît sans activité en direct.

| Réglage | Possibilités |
|---|---|
| Afficher en | **En barre** (grande en haut, un balayage en fait un badge) ou **En badge** |
| Afficher seulement si quelqu’un est là | masquer tant que personne n’est dans la pièce ([Présence](Presence.md)) |
| Dans l'économiseur | activités en direct en badges sur l’écran de veille ; *Icône du mode* montre le mode actif |
| Badges dans le tableau de bord | vues, afficher la barre, position |
| Toucher un badge | **Ouvrir l'activité** (maintenir ouvre carte/entité) ou **Ouvrir l'entité** (inversé) |

</details>
<!-- /help:live-badges -->

<details><summary>Toucher, maintenir et cartes</summary>
<a id="tap-and-hold"></a>
<a id="cards"></a>

Une seule règle pour les bannières, les activités et les badges en direct : **d’abord `tap_action` / `hold_action`, puis `card`, puis `entity_id`** (Plus d'infos). Maintenir une bannière sans `hold_action` ouvre le menu sourdine.

`card` prend une configuration de carte, une liste de cartes (en pile) ou seulement le type de carte ; une carte sans `entity` reçoit l’`entity_id` de la notification :

```yaml
data:
  tag: porte
  importance: high
  popup: true          # s’ouvre à l’arrivée ; avec timeout, se ferme avec la notification
  card_size: wide      # normal, wide, fullscreen
  card:
    type: picture-entity
    entity: camera.porte_entree
```

</details>

<a id="all-fields"></a>
<details>
<summary>Tous les champs <code>data</code></summary>

| Champ | Effet |
|---|---|
| `tag` | remplace une notification de même tag ; nécessaire pour `clear_notification` et les mises à jour en direct |
| `notification_icon`, `color`, `image` | icône, couleur, image (chemin HA ou URL) |
| `actions` | boutons (`action`, `title`, `uri`) ; déclenchent `mobile_app_notification_action` comme l’app Companion |
| `actions` → `behavior: duration` | le bouton ouvre d’abord un curseur de durée ; l’événement porte aussi `duration` (s) |
| `actions` → `HAPANEL_TIMER_ADD` / `HAPANEL_TIMER_DONE` | lancer un minuteur `timer_name` (durée du bouton ou du curseur ; `timer_entity` choisit la liste) / seulement confirmer |
| `actions_visible` | `true` montre les boutons tout de suite au lieu de sur maintien |
| `edge_glow` | `true` ou une couleur : le bord de l’écran pulse tant que la notification est ouverte |
| `sound` | `true` / `false` ou un nom : `alarm`, `blip`, `chime`, `computer`, `robot`, `click` |
| `sound_repeat` | jouer le son _n_ fois (toutes les 3 s) tant qu’elle est ouverte |
| `sticky`, `timeout` | reste jusqu’au balayage / disparaît après _n_ secondes |
| `importance` / `priority` | `high` sonne même avec le son réglé sur *importantes seulement*, réveille toujours vers le tableau de bord |
| `live_update`, `progress`, `progress_max`, `chronometer`, `when`, `when_relative`, `badge`, `badge_text`, `end_when` | voir [Activités en direct](#live-activities) |
| `tap_action`, `hold_action` | comme dans le tableau de bord ; ou `clickAction` / `longClickAction` en texte (chemin, `entityId:<id>`, `#pop-up`) |
| `entity_id` | entité pour toucher/maintenir : Plus d'infos, ou insérée dans `card` |
| `card`, `card_size`, `popup` | voir [Cartes](#cards) |

Messages spéciaux : `clear_notification` (avec `data.tag`), `command_screen_on`, `command_screen_off`. Un balayage déclenche `mobile_app_notification_cleared`. Si un écran est hors ligne, les notifications attendent dans HA. `hapanel.notify` prend des écrans (`device_id`) ou des pièces (`area_id`) et les mêmes champs.

</details>

<a id="on-the-display"></a>
<details>
<summary>Sur l’écran : pile, balayage, sourdine</summary>

- Plusieurs bannières ouvertes **s’empilent comme sur iOS** ; toucher la pile la déplie.
- **Balayer à moitié vers la gauche** montre *sourdine* et *supprimer*. Activités en direct : vers le haut, la droite ou complètement à gauche en fait un badge.
- **Maintenir** met en sourdine : celle-ci, toutes celles en cours, ou toutes pendant 15 min, 1 h, 4 h ou jusqu’à 7 h. Sourdine = pas de bannière, pas de son, pas de réveil.
- Avec les badges en direct désactivés, une barre lumineuse en haut ramène les activités masquées.

</details>

<a id="settings"></a>
<details>
<summary>Réglages sur l’écran et entités</summary>

Sur l’écran : page de réglages › **Notifications** (position, distance au bord, directions de balayage, son, durée d’affichage, style de la barre lumineuse). Dans HA : interrupteur *Notifications en sourdine*, capteur *Notifications* (nombre de notifications ouvertes).

</details>
