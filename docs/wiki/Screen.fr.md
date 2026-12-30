# Pilotage de l’écran

L’écran passe seul de **Tableau de bord** à **Écran de veille** puis à **Éteint** et se réveille au toucher, à l’approche ou avec les notifications.

![États de l’écran](../images/wiki/screen-states.fr.svg)

## Mise en place

![Zone Écran dans HA Panel](../images/wiki/screen-setup.fr.jpg)

1. **HA Panel** dans la barre latérale de HA › choisir l’écran › zone **Écran**.
2. **Sans contact** : *Écran de veille après* et, en option, *Écran éteint automatiquement*.
3. **Réveiller et garder allumé** : effet du toucher, de l'approche, des notifications et de la présence, voir [Présence](Presence.md).
4. **Luminosité** : automatique selon le capteur de lumière ou fixe.

L’écran de veille a sa propre zone, voir [Écran de veille](Screensaver.md). **Système › Historique** montre ce qui a allumé ou éteint l’écran et pourquoi.

## Cas typiques

| Je veux … | Réglage |
|---|---|
| que l’écran s’assombrisse quand personne ne l’utilise | *Sans contact* › **Écran éteint automatiquement** |
| l’écran de veille quand quelqu’un passe | *Réveiller et garder allumé* › **Approche** = Écran de veille |
| le tableau de bord quand on sonne | automatisation : `light.turn_on` sur `light.<écran>_screen` |
| l’écran éteint quand la pièce est vide | *Réveiller et garder allumé* ou automatisation `light.turn_off` |
| pas d’écran noir la nuit, seulement l’écran de veille | *Écran éteint automatiquement* désactivée, écran de veille activé |

## En détail

<!-- help:timing -->
<details><summary>Sans contact</summary>
<a id="timing"></a>

![Sans contact](../images/wiki/help/timeline.fr.svg)

Sans utilisation, l'écran passe du tableau de bord à l'écran de veille, puis s'éteint. La frise en haut de la carte montre les durées réglées.

*Écran de veille après* : délai avant l'écran de veille (seulement s'il est activé). *Écran éteint automatiquement* éteint ensuite l'écran ; *Éteint après* compte depuis le début de l'écran de veille, sans écran de veille depuis le dernier contact.

Les automatisations peuvent intervenir à tout moment : lumière *Écran* éteinte = écran éteint, allumée = tableau de bord ; interrupteur *Écran de veille* activé = démarrer et maintenir l'écran de veille.

</details>
<!-- /help:timing -->

<!-- help:wake -->
<details><summary>Réveiller et garder allumé</summary>
<a id="wake"></a>
<a id="presence"></a>

![Réveiller et garder allumé](../images/wiki/help/wake.fr.svg)

![Réveiller et garder allumé](../images/wiki/help/presencescreen.fr.svg)

Ce qui réveille un écran éteint ou termine l'écran de veille. Le toucher de réveil ne déclenche rien ; les balayages agissent tout de suite.

*Approche* et *Notification* : **Veille** réveille un écran éteint vers l'écran de veille et laisse un écran de veille actif, **Tableau de bord** termine aussi l'écran de veille. Les notifications importantes affichent toujours le tableau de bord, les secondaires ne réveillent jamais.

Avec la présence (zone **Matériel et présence**) : *Tant que quelqu'un est là* = rien, écran de veille (l'écran ne s'éteint pas) ou tableau de bord (ni veille ni extinction). *Quand personne n'est là* = rien, écran de veille ou écran éteint.

*Après le réveil* : si l'écran était éteint plus de 10 s, le tableau de bord affiche cette vue.

</details>
<!-- /help:wake -->

<!-- help:brightness -->
<details><summary>Luminosité</summary>
<a id="brightness"></a>

![Luminosité](../images/wiki/help/lux.fr.svg)

*Luminosité automatique* suit le capteur de lumière : minimum jusqu'à *Minimum en dessous de*, pleine à partir de *Maximum au-dessus de*, progressive entre les deux.

Sans automatique, le curseur *Luminosité* (1–100 %) s'applique ; il règle directement la lumière *Écran*.

*Dans l'économiseur* : luminosité propre tant que l'écran de veille tourne ; 0 = comme le tableau de bord.

</details>
<!-- /help:brightness -->

<details>
<summary>Entités pour les automatisations</summary>

| Entité | État | Activer | Désactiver |
|---|---|---|---|
| Lumière *Écran* (`light.<écran>_screen`) | allumée = tableau de bord ou écran de veille visible ; luminosité = celle du tableau de bord | depuis éteint : tableau de bord ; un écran de veille en cours reste | écran éteint |
| Interrupteur *Écran de veille* (`switch.<écran>_screensaver`) | activé = écran de veille visible | affiche l’écran de veille tout de suite et le **maintient** | tableau de bord |

**Maintien** : tant que HA a activé l’écran de veille, l’écran ne s’éteint pas de lui-même. Un toucher affiche le tableau de bord, après le *Écran de veille après* l’écran de veille revient. Le maintien prend fin quand HA désactive l’interrupteur ou la lumière.

Attributs : `bildschirmschoner` (lumière : écran de veille visible), `gehalten` (interrupteur : maintenu), `ausloeser` (cause du dernier changement : `touch`, `proximity`, `notification`, `ha`, `timer`, `app`).

```yaml
# Salle de bain : écran de veille tant que quelqu’un est là, éteint quand la pièce est vide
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

</details>

<details>
<summary>Règles</summary>

| Événement | Effet |
|---|---|
| pas de toucher pendant le *Écran de veille après* | tableau de bord → écran de veille (s’il est activé) |
| pas de toucher pendant le *Éteint après* | → éteint (seulement avec *Écran éteint automatiquement*) |
| toucher | tableau de bord (depuis éteint seulement avec *Toucher* activé) |
| approche / notification | réveille vers la cible choisie ; fait seulement monter l’état, jamais descendre |
| notification importante (`importance`/`priority` high ou max) | toujours le tableau de bord ; low/min ne réveillent jamais |

</details>

<details>
<summary>Tablettes Android : éteindre vraiment l’écran</summary>

Les écrans Shelly et le NSPanel Pro éteignent l’écran eux-mêmes. Les autres tablettes ne font qu’assombrir l’écran tant qu’on ne l’autorise pas une fois sur la tablette :

1. **Réglages HA Panel › Système › Maintenance et options avancées › Éteindre vraiment l’écran** → confirmer la boîte de dialogue Android (*Verrouiller l’écran*, sans adb ni root).
2. **Optimisation de la batterie** au même endroit → *Sans restriction*, pour garder la connexion écran éteint.

Le réveil fonctionne ensuite avec le bouton marche, Home Assistant et le capteur de proximité s’il y en a un. La détection de mouvement par caméra est en pause tant que l’écran est éteint.

</details>
