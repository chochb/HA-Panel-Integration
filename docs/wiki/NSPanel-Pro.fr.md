# Sonoff NSPanel Pro

HA Panel fonctionne sur les NSPanel Pro 86 et 120 (Gen1) et le 86 Gen2. eWeLink continue en arrière-plan pour Zigbee et Matter.

## Mise en place

1. **Activez adb sur le panneau :**
   - Gen1 : app eWeLink › réglages du panneau › touchez 8 fois l’**ID de l’appareil** (mode développeur) › activez ADB.
   - Gen2 / firmware récent : sur le panneau *Paramètres › À propos*, touchez les infos de l’appareil jusqu’à voir **Enable ADB**.
2. Home Assistant : Paramètres › Appareils et services › HA Panel › **Ajouter un appareil** › adresse IP du panneau.
3. Suivez l’assistant (tableau de bord, fonctions, autotest). L’app devient l’écran d’accueil.

> [!WARNING]
> Le firmware d’origine accepte adb **sans confirmation**. Gardez le panneau sur un réseau de confiance. Sur Gen1,
> Sonoff indique qu’activer adb met fin au support de garantie et aux mises à jour du firmware.

## Cas typiques

| Si … | alors … |
|---|---|
| il se réveille trop souvent tout seul | augmentez le **Seuil de proximité** (entité nombre, 20 par défaut, 5–500) |
| il ne se réveille pas quand vous approchez | baissez le **Seuil de proximité** |
| vous voulez retrouver eWeLink | *Système › Maintenance à distance* › **Passer à eWeLink** |
| eWeLink/MQTT doit garder les relais Gen2 | décochez les relais sous *Matériel* |
| vous signalez un problème | page de l’appareil › ⋮ › **Télécharger les diagnostics** et joignez le fichier |

## En détail

<details>
<summary>Modèles</summary>

| Modèle | État |
|---|---|
| NSPanel Pro 86 (Gen1, 480×480, Android 8.1) | ✅ capteur de lumière, approche, luminosité, écran éteint/allumé ; pas de relais |
| NSPanel Pro 120 (Gen1, 750×1334) | ✅ comme le 86 ; extinction immédiate et réveil au toucher |
| NSPanel Pro 86 Gen2 (RK3326-S, Android 11, 2 relais) | ✅ profil propre ; 2 interrupteurs de relais **expérimentaux** (via adb) |

Testé par des utilisateurs sur de vrais appareils ([#15](https://github.com/chochb/HA-Panel/issues/15)).

</details>

<details>
<summary>Ce que l’intégration change sur le panneau</summary>

- Mise en veille de l’écran par Android désactivée (un Gen1 ne se réveille plus au toucher une fois qu’Android a éteint l’écran).
- Le droit « verrouiller l’écran » (administrateur de l’appareil, seulement *force-lock*) pour que HA Panel puisse éteindre l’écran tout de suite.
  La désinstallation via l’intégration le rend d’abord ; à la main : *Paramètres Android › Sécurité › Applis d’administration*.

</details>

<details>
<summary>Approche et rapport matériel</summary>

- Le capteur d’approche mesure la lumière réfléchie, pas une distance. HA Panel apprend le niveau au repos et considère
  « proche » quand la valeur monte du **Seuil de proximité**. Les diagnostics montrent le niveau au repos actuel.
- Le fichier de diagnostics contient le rapport matériel : données de build Android, capteurs, nœuds rétroéclairage/LED/GPIO/entrée
  et apps d’accueil. Pas d’adresses IP ou MAC, de clés ni de jetons.

</details>
