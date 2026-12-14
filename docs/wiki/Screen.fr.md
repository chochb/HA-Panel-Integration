# Contrôle de l’écran

Le panneau passe tout seul de **Tableau de bord** à **Écran de veille** à **Éteint**, et se réveille au toucher.

![États de l’écran](../images/wiki/screen-states.svg)

## Mise en place

![Page HA Panel, section Écran](../images/wiki/screen-setup.jpg)

1. Ouvrez **HA Panel** dans la barre latérale, choisissez le panneau et la section **Écran**.
2. Sous **Délais**, éteignez l’écran **automatiquement** au bout d’un moment (facultatif).
3. Sous **Réveil**, choisissez ce que font le toucher, l’approche et les notifications.
4. Ouvrez la section **Écran de veille** et activez-la avec l’interrupteur à côté du titre de la page.
5. Réglez **Délai avant veille**, p. ex. 60 s.

> [!TIP]
> Sous **Système › Historique** vous voyez ce qui a allumé ou éteint l’écran, et pourquoi.


## Tablettes Android : éteindre vraiment l’écran

Depuis l’app 3.2.1b4. Les écrans Shelly et le NSPanel Pro éteignent l’écran eux-mêmes. Sur les autres tablettes Android, HA Panel ne fait qu’assombrir, jusqu’à ce que vous l’autorisiez une fois sur la tablette :

1. Sur la tablette : **Réglages HA Panel › Avancé › Éteindre vraiment l’écran** → confirmer la boîte de dialogue Android (autorisation *Verrouiller l’écran*, sans adb ni root).
2. **Optimisation de la batterie** au même endroit → *Sans restriction*, pour garder la connexion à Home Assistant écran éteint.

Réveil : bouton marche/arrêt, Home Assistant (lumière *Écran*, notifications, automatisations) et le capteur de proximité s’il existe. Sans code/schéma, l’écran de verrouillage est sauté. La détection de mouvement par caméra est en pause écran éteint (Android n’autorise pas la caméra).

## Cas typiques

| Si … | alors … |
|---|---|
| personne ne touche le panneau | écran de veille après le délai réglé |
| l’écran de veille tourne assez longtemps | l’écran s’éteint (*Extinction automatique*) |
| quelqu’un passe | écran de veille ou tableau de bord (*Réveil › Approche*) |
| on sonne | tableau de bord : automatisation avec `light.turn_on` |
| la pièce est vide | écran éteint : automatisation avec `light.turn_off` |

<!-- help:timing -->
<a id="timing"></a>

## Délais

![Délais](../images/wiki/help/timeline.fr.svg)

Lorsqu’il est inactif, le panneau passe par ces étapes. Le toucher, l’approche ou les notifications réinitialisent le délai selon les paramètres de réveil.

Écran de veille : affiche une horloge, des photos ou une page du tableau de bord. Extinction automatique : éteint ensuite l’écran ; avec la veille, le délai commence à son activation.

Les automatisations peuvent intervenir à tout moment : éteindre la lumière « Écran » éteint l’écran, l’allumer affiche le tableau de bord ; activer l’interrupteur « Écran de veille » démarre et maintient la veille.

<!-- /help:timing -->

<!-- help:wake -->
<a id="wake"></a>

## Réveil

![Réveil](../images/wiki/help/wake.fr.svg)

Ce qui réveille un écran éteint ou en veille. Un appui pour réveiller l’écran ne déclenche aucune action ; le balayage agit immédiatement.

Approche et notifications : Écran de veille réveille un écran éteint en veille et conserve une veille active. Tableau de bord quitte aussi la veille. Les notifications importantes affichent toujours le tableau de bord ; celles de faible priorité ne réveillent jamais l’écran.

<!-- /help:wake -->

<!-- help:brightness -->
<a id="brightness"></a>

## Luminosité

![Luminosité](../images/wiki/help/lux.fr.svg)

La luminosité automatique suit le capteur : minimale sous le seuil sombre, maximale au-dessus du seuil lumineux et progressive entre les deux.

Sans réglage automatique, la luminosité reste fixe. Réglez-la avec la lumière « Écran » dans Home Assistant ou sur l’écran.

<!-- /help:brightness -->

<!-- help:presence -->
<a id="presence"></a>

## Présence

![Présence](../images/wiki/help/presencescreen.fr.svg)

Ajoute la présence au déroulement (Présence).

En absence : rien, économiseur ou écran éteint. Tant que quelqu'un est là : « Économiseur » = l'écran ne s'éteint pas, « Tableau de bord » = ni économiseur ni extinction. Le toucher et les automatisations restent actifs.

<!-- /help:presence -->

<details>
<summary>Automatisations : entités et exemple</summary>

Chaque panneau a deux commandes. Dans la barre latérale (**HA Panel** › panneau), vous choisissez pour chacune si elle
est aussi une **entité** (icône d’appareil à droite de la ligne). Les deux sont des entités par défaut.

| Entité | État | Allumer | Éteindre |
|---|---|---|---|
| Lumière *Écran* (`light.<display>_screen`) | allumé = quelque chose est visible (tableau de bord **ou** veille) ; luminosité = luminosité du tableau de bord | depuis éteint : tableau de bord ; une veille en cours reste | écran éteint |
| Interrupteur *Écran de veille* (`switch.<display>_screensaver`), seulement si l’écran de veille est activé | allumé = veille visible | affiche la veille maintenant et la **maintient** | tableau de bord |

**Maintien :** tant que HA a activé l’écran de veille, l’écran ne s’éteint pas automatiquement. Un toucher affiche le
tableau de bord, et après *Délai avant veille* la veille revient. Le maintien prend fin quand HA éteint l’interrupteur ou
la lumière. Une veille lancée par la minuterie locale n’est pas maintenue.

Attributs : `bildschirmschoner` (lumière : veille visible), `gehalten` (interrupteur : maintenue), `ausloeser` (les deux :
cause du dernier changement : `touch`, `proximity`, `notification`, `ha`, `timer`, `app`).

```yaml
# Bathroom: screensaver while someone is there, off when the room is empty
triggers:
  - trigger: state
    entity_id: binary_sensor.bathroom_occupancy
actions:
  - if: "{{ trigger.to_state.state == 'on' }}"
    then:
      - action: switch.turn_on
        target: { entity_id: switch.bathroom_shelly_wall_display_x2i_screensaver }
    else:
      - action: light.turn_off
        target: { entity_id: light.bathroom_shelly_wall_display_x2i_screen }
```

Sonnette → `light.turn_on` (tableau de bord). Absent → `light.turn_off`.

</details>

<details>
<summary>Tous les réglages</summary>

*Panneau* et *Veille immédiate* (les commandes ci-dessus) sont sous *Vue d’ensemble* › *Actuelle*.

| Réglage | Signification |
|---|---|
| Délai avant veille | carte *Écran de veille* (colonne de droite), avec son interrupteur dans l’en-tête |
| Extinction automatique | éteint l’écran après *Délai avant extinction* sans toucher |
| Délai avant extinction | durée d’attente ; avec écran de veille, comptée depuis son début |
| Réveil au toucher | un toucher allume l’écran sombre |
| Approche | rien / écran de veille / tableau de bord |
| Notification | rien / écran de veille / tableau de bord ; les importantes toujours tableau de bord |
| Luminosité automatique, Sombre jusqu’à, Clair dès | luminosité selon le capteur de lumière (indépendant de *Extinction automatique*) |

Carte *Écran de veille* dans la section *Écran* (interrupteur dans l’en-tête ; réglages seulement si activée) : contenu,
horloge, météo, sources de photos, entités d’info et lecteurs média ; sous-pages *Horloge*, *Météo*, *Entités d’information* et *Lecture* ; cartes *Gestes dans l'économiseur*, *Luminosité en veille* (0 = comme le tableau de bord) et *Disposition*. Avec des photos comme contenu : cartes *Changement d’image*, *Lisibilité*, *Affichage météo* et *Essayer*.

</details>

<details>
<summary>Règles en détail</summary>

| Événement | Effet |
|---|---|
| Pas de toucher pendant *Délai avant veille* | tableau de bord → écran de veille (si activé) |
| Pas de toucher pendant *Délai avant extinction* | veille (ou tableau de bord sans veille) → éteint, seulement avec *Extinction automatique*. Avec veille, le temps compte depuis son début |
| Toucher | tableau de bord (depuis éteint seulement avec *Réveil au toucher*). Le toucher de réveil ne déclenche pas d’appui ; un balayage agit tout de suite |
| Approche / notification | réveille vers la cible choisie : rien, veille ou tableau de bord. Le réveil ne fait que monter l’état, jamais le baisser, et relance les minuteries |
| Notification importante (`importance`/`priority` high ou max) | toujours vers le tableau de bord ; low/min ne réveillent jamais |

</details>

<details>
<summary>Changé en 0.59.0</summary>

| Avant | Maintenant |
|---|---|
| Sélection *État de l’écran* (éteint/veille/allumé) | lumière *Écran* + interrupteur *Écran de veille* |
| Boutons *Réveiller l’écran* / *Mettre l’écran en veille* | `light.turn_on` / `light.turn_off` |
| Interrupteur *Écran de veille activé* (en fait l’extinction auto) | réglage *Extinction automatique* dans la barre latérale |
| Interrupteur *Réveil à l’approche* | sélection *Approche* |
| Approche *Réveiller* / *Réveiller et quitter la veille* | *Écran de veille* / *Tableau de bord* |
| Réveil par notification *toujours/important/jamais* (app seulement) | *Notification* rien/veille/tableau de bord (barre latérale et app) |

Les automatisations qui utilisaient les entités supprimées doivent être adaptées.

</details>
