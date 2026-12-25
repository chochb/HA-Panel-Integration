# Notifications, activités en direct et badges en direct

Envoyez des messages, barres de progression, comptes à rebours et cartes à un panneau, comme à l’app Companion de Home Assistant.

![Une activité en direct est balayée et continue comme badge pulsant dans la rangée de badges de la vue](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/live-badges.svg)

## Mise en place

1. Chaque panneau a l’action `notify.hapanel_<display>` (format de l’app Companion). Pour plusieurs panneaux ou pièces, utilisez `hapanel.notify`.
2. Envoyez un premier message :
   ```yaml
   action: notify.hapanel_kitchen
   data:
     title: Porte d’entrée
     message: On a sonné
     data:
       tag: doorbell
       notification_icon: mdi:doorbell
   ```
3. Pour une **activité en direct**, ajoutez `live_update: true` et `progress` (ou un compte à rebours) ; renvoyez avec le même `tag` pour la mettre à jour.
4. Sans YAML : créez un script à partir du blueprint **HA Panel – Mitteilung, Live-Aktivität oder Karte** ([Blueprint](Notifications.md#blueprint)).

> [!TIP]
> Les automatisations écrites pour `notify.mobile_app_*` marchent avec peu ou pas de changements.

<a id="blueprint"></a>
## Blueprint : notifications sans YAML

L’intégration installe elle-même le blueprint de script **HA Panel – Mitteilung, Live-Aktivität oder Karte**. Il se trouve sous *Paramètres › Automatisations et scènes › Blueprints*.

1. Ouvrir les blueprints : [Ouvrir dans Home Assistant](https://my.home-assistant.io/redirect/blueprints/)
2. Choisissez le blueprint puis **Créer un script**.
3. Sélectionnez des écrans ou des pièces, puis titre, texte, icône et couleur. En option : activité en direct (progression d’un capteur en % ou compte à rebours vers un horodatage), une entité ou une carte en pop-up.
4. Enregistrez et lancez le script. Le relancer met à jour la notification ; avec *Beenden* activé, elle disparaît.

Le script s’utilise dans les automatisations comme toute autre action. Les champs de texte acceptent des modèles, p. ex. `{{ states('sensor.lave_linge_reste') }}`.

> [!TIP]
> Blueprint absent (p. ex. supprimé) ? Redémarrez Home Assistant ou [importez-le ici](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fraw.githubusercontent.com%2Fchochb%2FHA-Panel-Integration%2Fmain%2Fcustom_components%2Fhapanel%2Fblueprints%2Fscript%2Fnotify.yaml).

## Blueprints : sonnette et question aux écrans

À partir de l’intégration 3.2.0, deux blueprints d’automatisation sont fournis (même endroit, *Créer une automatisation*) :

- **HA Panel – Türklingel auf den Displays** (sonnette) : quand on sonne, les écrans choisis s’allument, sonnent et affichent la caméra de la porte en pop-up avec **Öffnen** (ouvrir, lance un script) et **Fertig** (terminé). Une réponse sur un écran le ferme partout.
- **HA Panel – Frage an die Displays** (question) : sur n’importe quel déclencheur, une question avec jusqu’à trois réponses ; chaque réponse lance son script. La première réponse la ferme sur tous les écrans.

## Cas typiques

| Si … | alors … |
|---|---|
| le lave-linge tourne | activité en direct avec `progress` depuis son capteur, `entity_id` pour le toucher |
| on sonne | `popup: true` + `card` (caméra) ouvre aussitôt un pop-up |
| l’activité ne doit pas couvrir le tableau de bord | `badge: true` : elle apparaît en badge en direct |
| c’est terminé | `message: clear_notification` avec le même `tag` |
| personne n’est dans la pièce | les activités attendent de manière invisible ([Présence](Presence.md)) |
| vous balayez une activité en direct | elle continue en badge ; touchez le badge pour la revoir |
| vous voulez du calme | maintenez une notification › muet (celle-ci, toutes ou pour un temps) |

<!-- help:live-badges -->
<a id="live-badges"></a>

## Badges en direct

![Badges en direct](../images/wiki/help/badges.fr.svg)

Les activités en direct, comme le lave-linge ou la lecture, apparaissent sous forme de barres lumineuses au bord. Un balayage les réduit en badges dans la barre de la vue.

La position place les badges avant, au milieu ou après les badges existants. Choisir toutes les vues ou certaines vues. Si activée, une barre est créée sur les vues qui n’en ont pas et reste masquée sans activité en direct.

<!-- /help:live-badges -->

<details>
<summary>Tous les champs <code>data</code></summary>

| Champ | Effet |
|---|---|
| `tag` | remplace une notification de même tag ; nécessaire pour `clear_notification` et les mises à jour en direct |
| `notification_icon`, `color` | icône et couleur de la bannière |
| `image` | image dans la bannière (chemin HA ou URL) |
| `actions` | boutons (`action`, `title`, `uri`) ; un appui déclenche `mobile_app_notification_action` comme l’app Companion |
| `sticky`, `timeout` | reste jusqu’au balayage / disparaît après _n_ secondes |
| `importance` / `priority` | les notifications `high` sonnent même quand le son est sur *importantes seulement* |
| `sound` | `true` / `false` par notification |
| `live_update`, `progress`, `progress_max` | activité en direct avec barre de progression |
| `chronometer`, `when`, `when_relative` | activité en direct avec compte à rebours |
| `badge_text` | texte du badge en direct à côté de l’icône : `auto` = seulement la valeur (temps restant du compte à rebours, p. ex. `42 min` / `1:05 h`, sinon progression en %), vide (`""`) = icône seule, tout autre texte tel quel (p. ex. `180 °C`) ; absent = titre et progression (app 3.4.5+) |
| `end_when` | `{entity_id: sensor.lave_linge, state: [off, idle]}` termine l’activité en direct d’elle-même dès que l’entité atteint l’un de ces états ou n’existe plus – aussi après un redémarrage de Home Assistant, si l’automatisation qui devait envoyer `clear_notification` a été interrompue (intégration 3.1.4+). Sans `timeout` ni `end_when`, une activité en direct se termine 8 heures après sa dernière mise à jour |
| `tap_action`, `hold_action` | comme dans le tableau de bord : `navigate`, `more-info`, `toggle`, `perform-action`, `url` ; ou `clickAction` / `longClickAction` en texte (chemin, `entityId:<id>`, `#pop-up`) |
| `entity_id` (ou `clickAction: entityId:<id>`) | le toucher ouvre la vue qui montre l’entité et sa boîte plus d’infos |
| `card` | une configuration de carte comme dans le tableau de bord, ou une liste de cartes : toucher la notification l’affiche en pop-up |
| `card_size` | taille de ce pop-up : `normal` (par défaut), `wide`, `fullscreen` |
| `popup` | `true` ouvre le pop-up de carte dès l’arrivée de la notification – avec `timeout`, il se ferme avec la notification (app 3.3.2b2+) |

Messages spéciaux : `clear_notification` (avec `data.tag`), `command_screen_on`, `command_screen_off`.
Balayer une notification déclenche `mobile_app_notification_cleared`.

Quand un panneau est hors ligne, les notifications restent dans HA et sont livrées à la reconnexion.

</details>

<details>
<summary>Exemples d’activité en direct</summary>

```yaml
action: notify.hapanel_kitchen
data:
  title: Washing machine
  message: 40 min left
  data:
    tag: washer
    live_update: true
    progress: 60
    progress_max: 100
    notification_icon: mdi:washing-machine
```

Renvoyer avec le même `tag` la met à jour ; `message: clear_notification` la termine.

Ajoutez `entity_id` (p. ex. `switch.washing_machine`) pour que toucher le badge en direct ouvre cette entité.

Activité en direct qui apparaît **tout de suite en badge** (sans barre), quel que soit le réglage du panneau :

```yaml
action: notify.hapanel_kitchen
data:
  title: Washing machine
  message: 40 min left
  data:
    tag: washer
    live_update: true
    badge: true          # true = badge right away, false = always as bar; omit = display setting
    progress: 60
    progress_max: 100
    notification_icon: mdi:washing-machine
    entity_id: switch.washing_machine
```

Pour tous les panneaux : `hapanel.notify` avec tous les panneaux ou pièces ; chaque panneau décide lui-même comment
l’afficher (mode badge, écran de veille, [présence](Presence.md)).

</details>

<details>
<summary>Exemple de pop-up de carte</summary>

```yaml
action: notify.hapanel_living_room_wall_display_xl
data:
  title: Front door
  message: Someone is at the door
  data:
    tag: door
    importance: high
    popup: true
    card:
      type: picture-entity
      entity: camera.front_door
```

</details>

<details>
<summary>Action <code>hapanel.notify</code> et blueprint</summary>

`hapanel.notify` prend des panneaux (`device_id`) ou des pièces (`area_id`) comme cible et les mêmes `message`, `title`
et `data` que `notify.hapanel_*` : pratique pour plusieurs panneaux à la fois.

L’intégration place aussi le blueprint de script **HA Panel – Mitteilung, Live-Aktivität oder Karte** sous
*Paramètres › Automatisations et scènes › Blueprints*. Créez un script à partir de celui-ci, choisissez les panneaux et
remplissez titre, texte, icône, couleur, activité en direct (progression depuis un capteur en %, compte à rebours vers un
capteur d’horodatage), entité et carte. Relancer le script met la notification à jour ; avec le champ *Beenden* elle est
supprimée. Les champs texte acceptent les modèles.

</details>

<details>
<summary>Badges en direct</summary>

Une activité en direct balayée ne disparaît pas : elle continue comme **badge en direct** dans la rangée de badges en
haut de la vue, à côté de vos badges normaux :

- **Balayez vers le haut, la droite ou complètement à gauche** pour en faire un badge. (Un demi-balayage à gauche montre
  toujours *muet* et *supprimer*.)
- Le badge montre icône, titre et progression en % ; sa bordure pulse doucement dans la `color` de la notification. Avec `data.badge_text`, il ne montre que la valeur (`auto`), que l’icône (`""`) ou votre propre texte. Si la notification contient `data.card`, un appui long sur le badge (ou un toucher avec *toucher = entité*) ouvre cette carte au lieu de Plus d’infos.
- Si la vue n’a pas de badges, la rangée n’est affichée que pour les badges en direct et masquée à la fin.
- **Toucher :** réaffiche l’activité. **Maintenir**, ou toucher l’activité elle-même, ouvre la boîte plus d’infos de
  `data.entity_id` en pop-up. Dans HA (*Badges en direct* › *Toucher un badge*), vous pouvez inverser : toucher = entité,
  maintenir = activité.
- **Lecture et météo** (app 3.3.6 / intégration 3.1.5) : si `data.entity_id` est un lecteur ou une entité météo, `data.card` (avec `popup`) ou `clickAction` dans la notification décident de ce qu’ouvre un appui ; sans eux, Plus d’infos s’ouvre. *Toucher la lecture* et *Appui sur la météo* (*Écran de veille* › *Lecture* / *Météo* : carte en pop-up, page ou Plus d’infos) ne valent que dans l’écran de veille.
- Les mises à jour avec le même `tag` actualisent le badge ; `clear_notification` le retire.

Sur le panneau (page de réglages › *Notifications*) :

| Réglage | Options |
|---|---|
| Badges en direct | activé (par défaut) / désactivé – désactivé : la barre lumineuse montre les activités masquées comme avant |
| Afficher sur | toutes les vues (par défaut) / vue d’accueil seulement |
| Position | centre (par défaut) / à gauche du premier badge / à droite du dernier |

Par panneau dans Home Assistant (barre latérale *HA Panel* › panneau › **Badges en direct**) :

| Réglage | Options |
|---|---|
| Afficher l'activité en direct | **En barre** (par défaut : grande en haut, un balayage en fait un badge) / **En badge** (tout de suite en badge, disparaît à la fin ; toucher l’ouvre en grand) |
| Sur l’écran de veille | désactivé (par défaut) / activé – les activités en cours apparaissent en badges en haut de la veille |
| Toucher dans l'économiseur | **Économiseur reste** (détails par-dessus la veille) / **Le quitter** (comme tout toucher, puis détails sur le tableau de bord) |

`data.badge` dans une notification remplace *Afficher l'activité en direct* pour cette activité. Avec la
[présence](Presence.md), un panneau peut aussi masquer activités et badges tant que personne n’est là.

</details>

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

<details>
<summary>Réglages</summary>

Sur le panneau : page de réglages › **Notifications** (position haut/milieu/bas, distance au bord, sens de balayage,
son désactivé/importantes/toujours, à la notification (rien/veille/tableau de bord, les importantes réveillent
toujours), durée d’affichage, style de barre lumineuse, son de test, badges en direct oui/non, toutes les vues ou vue
d’accueil, position).
Dans HA : interrupteur *Notifications muettes*, capteur *Notifications* (nombre de notifications ouvertes).

</details>
