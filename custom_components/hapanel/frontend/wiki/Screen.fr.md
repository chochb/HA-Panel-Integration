# Pilotage de l’écran

L’écran passe seul de **Tableau de bord** à **Écran de veille** puis à **Éteint** et se réveille au toucher, à l’approche ou avec les notifications.

![États de l’écran](../images/wiki/screen-states.fr.svg)

## Mise en place

![Zone Écran dans HA Panel](../images/wiki/screen-setup.fr.jpg)

1. **HA Panel** dans la barre latérale de HA › choisir l’écran › zone **Écran**.
2. **Délais** : éteindre l’écran **automatiquement** après un moment (optionnel).
3. **Réveil** : choisir ce que font le toucher, l’approche et les notifications.
4. **Présence** (optionnel) : réagir aux personnes dans la pièce, voir [Présence](Presence.md).
5. **Luminosité** : fixe ou selon le capteur de lumière.

L’écran de veille a sa propre zone, voir [Écran de veille](Screensaver.md). **Système › Historique** montre ce qui a allumé ou éteint l’écran et pourquoi.

## Cas typiques

| Je veux … | Réglage |
|---|---|
| que l’écran s’assombrisse quand personne ne l’utilise | *Délais* › **Extinction automatique** |
| l’écran de veille quand quelqu’un passe | *Réveil* › **Approche** = Écran de veille |
| le tableau de bord quand on sonne | automatisation : `light.turn_on` sur `light.<écran>_screen` |
| l’écran éteint quand la pièce est vide | *Présence* ou automatisation `light.turn_off` |
| pas d’écran noir la nuit, seulement l’écran de veille | *Extinction automatique* désactivée, écran de veille activé |

<!-- help:timing -->
<a id="timing"></a>

## Délais

![Délais](../images/wiki/help/timeline.fr.svg)

Au repos, l’écran passe par ces étapes. Le toucher, l’approche ou les notifications relancent le compte selon *Réveil*.

*Extinction automatique* éteint l’écran après le *Délai avant extinction* ; avec un écran de veille, le temps compte à partir de son début. Les automatisations peuvent intervenir à tout moment : lumière *Écran* éteinte = écran éteint, allumée = tableau de bord ; interrupteur *Écran de veille* activé = lancer et maintenir l’écran de veille.

<!-- /help:timing -->

<!-- help:wake -->
<a id="wake"></a>

## Réveil

![Réveil](../images/wiki/help/wake.fr.svg)

Ce qui réveille un écran éteint ou termine l’écran de veille. L’appui de réveil ne déclenche rien ; les balayages agissent tout de suite.

*Approche* et *Notification* : **Écran de veille** réveille un écran éteint vers l’écran de veille et laisse un écran de veille en cours, **Tableau de bord** termine aussi l’écran de veille. Les notifications importantes affichent toujours le tableau de bord, celles de faible priorité ne réveillent jamais l’écran.

<!-- /help:wake -->

<!-- help:brightness -->
<a id="brightness"></a>

## Luminosité

![Luminosité](../images/wiki/help/lux.fr.svg)

La luminosité automatique suit le capteur de lumière : minimum sous le seuil sombre, maximum au-dessus du seuil clair, progressive entre les deux. Sans elle, la luminosité reste fixe ; on la change avec la lumière *Écran* dans Home Assistant ou sur l’écran.

<!-- /help:brightness -->

<!-- help:presence -->
<a id="presence"></a>

## Présence

![Présence](../images/wiki/help/presencescreen.fr.svg)

Quand personne n’est là : rien, écran de veille ou écran éteint. Tant que quelqu’un est là : *Écran de veille* = l’écran ne s’éteint pas, *Tableau de bord* = ni écran de veille ni extinction. Le toucher et les automatisations continuent de fonctionner.

<!-- /help:presence -->

## En détail

<details>
<summary>Entités pour les automatisations</summary>

| Entité | État | Activer | Désactiver |
|---|---|---|---|
| Lumière *Écran* (`light.<écran>_screen`) | allumée = tableau de bord ou écran de veille visible ; luminosité = celle du tableau de bord | depuis éteint : tableau de bord ; un écran de veille en cours reste | écran éteint |
| Interrupteur *Écran de veille* (`switch.<écran>_screensaver`) | activé = écran de veille visible | affiche l’écran de veille tout de suite et le **maintient** | tableau de bord |

**Maintien** : tant que HA a activé l’écran de veille, l’écran ne s’éteint pas de lui-même. Un toucher affiche le tableau de bord, après le *Délai avant veille* l’écran de veille revient. Le maintien prend fin quand HA désactive l’interrupteur ou la lumière.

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
| pas de toucher pendant le *Délai avant veille* | tableau de bord → écran de veille (s’il est activé) |
| pas de toucher pendant le *Délai avant extinction* | → éteint (seulement avec *Extinction automatique*) |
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
