# App d’origine et désinstallation

Vous pouvez revenir à tout moment à l’app d’origine de l’appareil, désinstaller HA Panel ou réinitialiser un écran Shelly.

![App d’origine ou HA Panel](../images/wiki/switch-back.fr.svg)

## Revenir en arrière

![Zone Système dans HA Panel](../images/wiki/stargate-setup.fr.jpg)

1. Ouvrez **HA Panel** dans la barre latérale, choisissez le panneau, section **Système**.
2. Carte *Quitter l'appareil*, ligne *Passer à …* (p. ex. *Passer à Shelly Stargate*, *Passer à eWeLink*) : touchez **Basculer**. L’app d’origine devient l’écran d’accueil ; HA Panel reste installé et au repos. Pour revenir : **Passer à HA Panel**.
3. Retirer HA Panel : carte *Quitter l'appareil*, **Désinstaller** ou, Shelly uniquement, **Paramètres d’usine** (voir plus bas).

> [!NOTE]
> Une seule app est l’écran d’accueil à la fois. HA Panel et l’app d’origine ne tournent jamais côte à côte au premier plan.

## Cas typiques

| Si … | alors … |
|---|---|
| vous voulez réessayer l’app d’origine | **Passer à …** : réversible, les réglages restent |
| vous ne voulez plus HA Panel sur cet appareil | **Désinstaller** (carte *Quitter l'appareil*) : les réglages sont gardés pour plus tard |
| un écran Shelly doit être comme neuf | **Paramètres d’usine** : désinstallation + réinitialisation Shelly, le Wi-Fi est perdu |
| des automatisations utilisent des entités HA Panel pendant que Shelly tourne | la réparation *« &lt;panneau&gt; utilise Shelly Stargate »* les liste |

## En détail

<!-- help:remote-maintenance -->
<details><summary>Maintenance à distance</summary>
<a id="remote-maintenance"></a>

adb est l'accès de maintenance via le réseau. HA Panel l'active brièvement pour l'installation et les mises à jour, puis le désactive.

HA Panel reste installé et en veille. Le retour est possible ici à tout moment ; adb reste activé pour cela. Désinstaller supprime complètement l'app (Quitter l'appareil).

</details>
<!-- /help:remote-maintenance -->

<details>
<summary>App d’origine par appareil</summary>

| Appareil | App d’origine | Paramètres d’usine |
|---|---|---|
| Shelly Wall Display | app Shelly (Stargate) | ✅ via Shelly |
| Sonoff NSPanel Pro | eWeLink (continue en arrière-plan pour Zigbee/Matter) | – |
| Tablettes Android et autres panneaux | HA Companion App si installée, sinon l’écran d’accueil précédent | – |

</details>

<details>
<summary>Ce que fait le changement en détail</summary>

- HA Panel ne lance rien et garde adb actif pour pouvoir revenir, même après un redémarrage.
- Shelly seulement : l’appareil HA Panel est désactivé dans HA, l’entrée Shelly activée, les ID d’entité repris lors de
  l’installation reviennent aux entités Shelly, et une réparation liste les automatisations etc. qui utilisent des
  entités HA Panel sans équivalent Shelly.
- **Passer à HA Panel** annule tout cela.

</details>

<details>
<summary>Désinstallation et paramètres d’usine</summary>

- **Désinstaller :** comme revenir en arrière, plus : l’app est supprimée de l’appareil et l’appareil de HA Panel.
  Les réglages (thermostat, assistant vocal, fonctions, affichage) sont conservés et reviennent lors d’une nouvelle
  installation. Vous pouvez aussi supprimer l’appareil sur sa page dans HA. Sur le NSPanel Pro, le droit de
  verrouillage (administrateur de l’appareil) est d’abord rendu.
- **Paramètres d’usine (Shelly seulement) :** désinstallation, puis `Shelly.FactoryReset` via Stargate. Le panneau perd
  le Wi-Fi et tous ses réglages et doit être reconfiguré dans l’app Shelly.

</details>
