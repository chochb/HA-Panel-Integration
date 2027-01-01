# Thermostat

L'écran régule le chauffage lui-même : il mesure avec un capteur et commute son relais, même sans Home Assistant.

## Mise en place

![Zone Thermostat dans HA Panel](../images/wiki/thermostat-setup.fr.jpg)

1. **HA Panel** › écran › zone **Thermostat** : l’activer.
2. **Chauffage et capteur** : choisir le **relais** du chauffage et le **capteur** (capteur Bluetooth ou celui de l’écran).
3. **Programme et températures** : régler Confort, Éco, Nuit et Absent, puis le programme hebdomadaire. Les modifications s’appliquent aussitôt ; seule la première activation est enregistrée.

## Capteurs Bluetooth
<a id="sensors"></a>

L’écran lit lui-même un capteur de température Bluetooth, sans appairage et sans proxy. Le capteur doit être ajouté à Home Assistant et émettre l’un de ces formats :

- **BTHome v2, non chiffré** (intégration HA *BTHome*)
- **Thermomètres SwitchBot** (intégration HA *SwitchBot*)

Testé avec **Shelly BLU H&T** et **SwitchBot Meter**. Les autres capteurs Bluetooth utilisant ces formats sont également compatibles, par exemple les thermomètres avec un firmware BTHome. Les capteurs BTHome chiffrés (avec clé) et les autres formats ne sont pas lisibles par l’écran ; la liste ne les affiche donc pas. Jusqu’à la première mesure radio, l’écran utilise la valeur de HA.

## Cas typiques

| Je veux … | Réglage |
|---|---|
| moins de clics du relais | **Seuil de commutation** plus grand |
| le capteur intégré indique trop chaud | **Correction de température** sous *Matériel et présence › Capteurs et caméra* |
| chauffer moins pendant les vacances | **Absent** jusqu’à annulation |
| que le chauffage continue quand HA est arrêté | *Matériel et présence › Commandes locales › Si HA est indisponible* (le chauffage continue de toute façon) |
| le même programme sur plusieurs écrans | icône copier de la carte |

## En détail

<!-- help:thermostat -->
<details><summary>Thermostat</summary>
<a id="thermostat"></a>

![Thermostat](../images/wiki/help/thermo.fr.svg)

Le panneau régule le chauffage localement, même sans HA, avec le capteur et le relais choisis.

Le seuil de commutation évite les changements fréquents : une valeur plus élevée réduit leur fréquence mais augmente les variations. Le chauffage s’active au plus une fois par minute et se coupe immédiatement.

**Fonctionnement** (carte *Maintenant*) : Programme suit le programme hebdomadaire ; Confort, Éco, Nuit et Absent gardent leur température jusqu’au retour à Programme. *Tous absents* et *Tous sur programme* valent pour tous les écrans avec thermostat. L’ouverture des [commandes locales](Display-Settings.fr.md#local-controls) quand HA est indisponible se règle sous *Matériel et présence › Commandes locales › Si HA est indisponible*, plus sur le thermostat.

La **correction de température** (−10 à +10 °C) s'applique au capteur choisi et seulement dans le thermostat. Pour le capteur intégré, préférez la [correction de température sous Matériel et présence › Capteurs et caméra](Features.md#hardware) : elle s'applique aussi au capteur dans HA. Les deux s'additionnent.

</details>
<!-- /help:thermostat -->

<!-- help:schedule -->
<details><summary>Programme</summary>
<a id="schedule"></a>

![Programme](../images/wiki/help/day.fr.svg)

Le programme contient des plages pour chaque jour (Confort, Éco, Nuit). En dehors des plages, le préréglage par défaut s’applique. Régler les températures dans Températures.

Toucher un jour ou une barre pour modifier. Il est aussi possible d’utiliser une entrée Programme HA avec les données supplémentaires « preset: comfort, eco ou sleep ».

L’icône de copie de chaque carte copie le programme, les températures et la régulation vers d’autres écrans (état enregistré) ; relais, capteur et correction de température restent propres à l’appareil.

</details>
<!-- /help:schedule -->
