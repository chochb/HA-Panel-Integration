# Thermostat

L'écran régule le chauffage lui-même : il mesure avec un capteur et commute son relais, même sans Home Assistant.

## Mise en place

![Zone Thermostat dans HA Panel](../images/wiki/thermostat-setup.fr.jpg)

1. **HA Panel** › écran › zone **Thermostat** : l’activer.
2. Choisir le **capteur** (capteur Bluetooth ou celui de l’écran) et le **Relais de chauffage**.
3. Régler les **Températures** (Confort, Éco, Nuit, Absent).
4. Régler le **Programme**, puis enregistrer.

## Cas typiques

| Je veux … | Réglage |
|---|---|
| moins de clics du relais | **Seuil de commutation** plus grand |
| le capteur intégré indique trop chaud | **Correction de température** sous *Matériel › Capteurs* |
| chauffer moins pendant les vacances | **Absent** jusqu’à annulation |
| que le chauffage continue quand HA est arrêté | **Autonome sans HA** |
| le même programme sur plusieurs écrans | icône copier de la carte |

<!-- help:thermostat -->
<a id="thermostat"></a>

## Thermostat

![Thermostat](../images/wiki/help/thermo.fr.svg)

Le panneau régule le chauffage localement, même sans HA, avec le capteur et le relais choisis.

Le seuil de commutation évite les changements fréquents : une valeur plus élevée réduit leur fréquence mais augmente les variations. Le chauffage s’active au plus une fois par minute et se coupe immédiatement.

Le mode Absent maintient la température d’absence jusqu’à son annulation. Le mode autonome affiche uniquement le thermostat après une minute sans HA.

La **correction de température** (−10 à +10 °C) s'applique au capteur choisi et seulement dans le thermostat. Pour le capteur intégré, préférez la [correction de température sous Matériel › Capteurs](Features.md#hardware) : elle s'applique aussi au capteur dans HA. Les deux s'additionnent.

<!-- /help:thermostat -->

<!-- help:schedule -->
<a id="schedule"></a>

## Programme

![Programme](../images/wiki/help/day.fr.svg)

Le programme contient des plages pour chaque jour (Confort, Éco, Nuit). En dehors des plages, le préréglage par défaut s’applique. Régler les températures dans Températures.

Toucher un jour ou une barre pour modifier. Il est aussi possible d’utiliser une entrée Programme HA avec les données supplémentaires « preset: comfort, eco ou sleep ».

<!-- /help:schedule -->

L’icône de copie de chaque carte copie le programme, les températures et la régulation vers d’autres écrans (état enregistré) ; relais, capteur et correction de température restent propres à l’appareil.
