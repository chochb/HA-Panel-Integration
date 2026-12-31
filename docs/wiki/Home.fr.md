# Wiki HA Panel

HA Panel affiche vos tableaux de bord Home Assistant **en natif** sur n'importe quel appareil Android, tablette ou panneau mural : rapide et sans navigateur.

| ![Votre tableau de bord, dessiné en natif](../images/screens/hero-xl.jpg) | ![Votre thème, clair ou sombre](../images/screens/themes.jpg) | ![Activités en direct et badges en direct](../images/screens/live-activities.jpg) | ![Pop-ups et dialogues de détails](../images/screens/popups.jpg) | ![Économiseur : horloge, photos, météo derrière la vitre](../images/screens/screensaver.jpg) | ![M3 Cards et cartes personnalisées populaires](../images/screens/m3-overview-light.jpg) | ![Tous les réglages dans Home Assistant](../images/screens/sidebar-overview.jpg) | ![Réglages sur l'écran, même sans HA](../images/screens/settings-display.jpg) |
|---|---|---|---|---|---|---|---|

| Je veux … | Page |
|---|---|
| installer un panneau | [Installation](Installation.md) |
| configurer les grandes fonctions pas à pas | [Assistants de configuration](Setup-Wizards.md) |
| régler quand l’écran est allumé, en veille ou éteint | [Contrôle de l’écran](Screen.md) |
| afficher une horloge, des photos ou la météo au repos | [Écran de veille](Screensaver.md) |
| envoyer des notifications et activités en direct | [Notifications](Notifications.md) |
| créer des notifications sans YAML | [Notifications › Blueprint](Notifications.md#blueprint) |
| n’afficher certaines choses que si quelqu’un est là | [Présence](Presence.md) |
| changer plusieurs réglages d’un coup (Ne pas déranger, Dormir …) | [Modes](Modes.fr.md) |
| changer le zoom, la barre de titre, la vue d’accueil ou les balayages | [Réglages du panneau](Display-Settings.md) |
| utiliser Vue d’ensemble, Pièces, simon42 ou Grafit | [Tableaux de bord automatiques](Automatic-Dashboards.md) |
| vérifier si mes cartes sont prises en charge | [Cartes prises en charge](Cards.md) · [M3 Cards](M3-Cards.md) · [HOMEii Music Flow](HOMEii-Music-Flow.md) |
| faire réguler le chauffage par l'écran | [Thermostat](Thermostat.md) |
| utiliser la voix, le proxy Bluetooth ou la caméra | [Fonctions](Features.md) |
| ménager la batterie d’une tablette | [Automatisme batterie](Battery-Automation.md) |
| utiliser un Sonoff NSPanel Pro | [NSPanel Pro](NSPanel-Pro.md) |
| utiliser un écran tactile ESP32 (expérimental) | [Écrans ESP](ESP-Displays.md) |
| tester les nouvelles versions en premier | [Canal bêta](Beta-Channel.md) |
| revenir à l’app d’origine ou désinstaller | [App d’origine et désinstallation](Stargate-and-Uninstall.md) |
| résoudre un problème | [Dépannage](Troubleshooting.md) |
| signaler un problème | [Signaler un problème](Reporting-Issues.md) |
| ajouter la prise en charge d’une carte | [Contribuer des cartes](Contributing-Cards.md) |
| comprendre ce qui est protégé et comment | [Sécurité](Security.md) |

> [!TIP]
> Dans Home Assistant, l’icône de livre dans l’en-tête de la page **HA Panel** ouvre ce wiki dans votre langue.

<details>
<summary>Appareils pris en charge</summary>

- **Shelly Wall Display** X2, X2i, XL (en usage quotidien), X1i, X1 (retours d'utilisateurs ; le X1 n'a pas de capteur de proximité)
- **Sonoff NSPanel Pro** 86/120 Gen1 et 86 Gen2 (voir [NSPanel Pro](NSPanel-Pro.md))
- **Tablettes Android** à partir d’Android 7.0 (p. ex. Teclast T65) et autres panneaux muraux Android
  ([signalez-le](https://github.com/chochb/HA-Panel-Integration/issues/new))

</details>

<details>
<summary>Architecture</summary>

- L’**app Android** ([chochb/HA-Panel](https://github.com/chochb/HA-Panel)) dessine Lovelace en natif.
- L’**intégration Home Assistant** ([chochb/HA-Panel-Integration](https://github.com/chochb/HA-Panel-Integration))
  installe, configure et connecte l’app.
- README : [English](https://github.com/chochb/HA-Panel-Integration/blob/main/README.md) ·
  [Deutsch](https://github.com/chochb/HA-Panel-Integration/blob/main/README.de.md)
- Journal des modifications : [app](https://github.com/chochb/HA-Panel/blob/main/CHANGELOG.md) ·
  [intégration](https://github.com/chochb/HA-Panel-Integration/blob/main/CHANGELOG.md)

</details>
