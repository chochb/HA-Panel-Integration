# Automatisme batterie (tablettes)

Garde la batterie d’une tablette entre **20 % et 80 %**, pour qu’elle ne vieillisse pas à force d’être chargée en continu.

![Plage de batterie](../images/wiki/battery-range.fr.svg)

## Mise en place

1. **HA Panel** › tablette › zone **Batterie**, carte *Automatisme batterie* : activez-le.
2. Ajustez les limites si besoin (charge activée à ≤ 20 %, coupée à ≥ 80 %).
3. Choisissez **Piloter la charge via** : *Automatique*, *Appareil* ou *Prise*.
4. Avec *Prise* : choisissez la prise sur laquelle est branché le chargeur.

> [!NOTE]
> La carte n’apparaît que pour les panneaux qui signalent une batterie. Les écrans Shelly n’en ont pas.

## Cas typiques

| Si … | alors … |
|---|---|
| la tablette est rootée | *Appareil* : HA Panel arrête lui-même la charge d’Android, sans matériel |
| elle n’est pas rootée | *Prise* : HA commute une prise connectée |
| la batterie passe sous 10 % (Appareil) | l’app active la charge, même sans Home Assistant |
| le panneau est déconnecté 10 min (Prise) | la prise est allumée (batterie vide ?) |
| vous désactivez l’automatisme | la charge est réactivée |

## En détail

<!-- help:limits -->
<details><summary>Automatisme batterie</summary>
<a id="limits"></a>

![Automatisme batterie](../images/wiki/help/battery.fr.svg)

Pour les écrans avec batterie en service continu (tablettes). La batterie oscille entre deux limites au lieu de rester à 100 %. En dessous de 10 %, l'écran charge toujours. La carte *Batterie* affiche le niveau, les limites sous forme de barre et la dernière commutation.

Appareil : HA Panel coupe lui-même la charge dans l'appareil. Android ne le permet qu'avec root (accès complet au système) ; la plupart des tablettes ne l'ont pas. Prise : une prise commandée coupe l'alimentation. Automatique : appareil si possible, sinon prise.

Si l'écran ne répond plus: si l'écran ne répond plus (batterie vide ?), HA allume la prise après le délai. Désactiver l'automatisme réactive la charge.

</details>
<!-- /help:limits -->

<details>
<summary>Pilotage par l’appareil : prérequis</summary>

Android n’a **aucune API publique** pour arrêter la charge. HA Panel utilise un interrupteur de charge du noyau sous
`/sys/class/power_supply` (p. ex. `battery/charging_enabled`, `battery/input_suspend`, `battery/store_mode`), comme
*Advanced Charging Controller*. L’écrire demande **root** sur presque tous les appareils (demande via `su`). Sans root la
carte affiche *non (pas de root)* : utilisez une prise ou la limite de charge du fabricant (p. ex. Samsung *Protéger la
batterie* 85 %, Pixel *Optimisation de la charge* 80 %).

</details>

<details>
<summary>Options et entités</summary>

| Option | Comment |
|---|---|
| **Automatique** (par défaut) | appareil si possible, sinon la prise |
| **Appareil** | la charge Android est arrêtée et relancée |
| **Prise** | `switch`, `input_boolean`, `light` ou `fan` |

Entités pour vos automatisations : `sensor.<display>_battery`, `binary_sensor.<display>_charging`.

</details>
