# HA Panel-wiki

HA Panel toont je Home Assistant-dashboards **native** op elk Android-apparaat, tablet of wandpaneel: snel en zonder browser.

| ![Je dashboard, native getekend](../images/screens/hero-xl.jpg) | ![Je thema, licht of donker](../images/screens/themes.jpg) | ![Live-activiteiten en live-badges](../images/screens/live-activities.jpg) | ![Pop-ups en detailvensters](../images/screens/popups.jpg) | ![Schermbeveiliging: klok, foto's, weer achter glas](../images/screens/screensaver.jpg) | ![M3 Cards en populaire custom cards](../images/screens/m3-overview-light.jpg) | ![Alle instellingen in Home Assistant](../images/screens/sidebar-overview.jpg) | ![Instellingen op het scherm, ook zonder HA](../images/screens/settings-display.jpg) |
|---|---|---|---|---|---|---|---|

| Ik wil … | Pagina |
|---|---|
| een display instellen | [Installatie](Installation.md) |
| de grote functies stap voor stap instellen | [Installatie-assistenten](Setup-Wizards.md) |
| regelen wanneer het scherm aan, gedimd of uit is | [Schermbediening](Screen.md) |
| in rust een klok, foto’s of het weer tonen | [Schermbeveiliging](Screensaver.md) |
| meldingen en live-activiteiten naar een display sturen | [Meldingen](Notifications.md) |
| meldingen zonder YAML maken | [Meldingen › Blueprint](Notifications.md#blueprint) |
| dingen alleen tonen als er iemand in de kamer is | [Aanwezigheid](Presence.md) |
| meerdere instellingen tegelijk omschakelen (Niet storen, Slapen …) | [Modi](Modes.nl.md) |
| zoom, titelbalk, startweergave of vegen aanpassen | [Display-instellingen](Display-Settings.md) |
| Overzicht, Ruimtes, simon42 of Grafit gebruiken | [Automatische dashboards](Automatic-Dashboards.md) |
| controleren of mijn kaarten ondersteund worden | [Ondersteunde kaarten](Cards.md) · [M3 Cards](M3-Cards.md) · [HOMEii Music Flow](HOMEii-Music-Flow.md) |
| de verwarming door het scherm laten regelen | [Thermostaat](Thermostat.md) |
| spraak, Bluetooth-proxy of camera gebruiken | [Functies](Features.md) |
| de accu van een tablet sparen | [Accu-automatisering](Battery-Automation.md) |
| een Sonoff NSPanel Pro gebruiken | [NSPanel Pro](NSPanel-Pro.md) |
| een ESP32-touchdisplay gebruiken (experimenteel) | [ESP-displays](ESP-Displays.md) |
| nieuwe versies als eerste testen | [Bètakanaal](Beta-Channel.md) |
| terug naar de originele app of verwijderen | [Originele app en verwijderen](Stargate-and-Uninstall.md) |
| een probleem oplossen | [Probleemoplossing](Troubleshooting.md) |
| een probleem melden | [Een probleem melden](Reporting-Issues.md) |
| ondersteuning voor een kaart bijdragen | [Kaarten bijdragen](Contributing-Cards.md) |
| begrijpen wat hoe beschermd is | [Beveiliging](Security.md) |

> [!TIP]
> In Home Assistant opent het boekpictogram in de kop van de pagina **HA Panel** deze wiki in jouw taal.

<details>
<summary>Ondersteunde apparaten</summary>

- **Shelly Wall Display** X2, X2i, XL (dagelijks in gebruik), X1i, X1 (gebruikersmeldingen; de X1 heeft geen nabijheidssensor)
- **Sonoff NSPanel Pro** 86/120 Gen1 en 86 Gen2 (zie [NSPanel Pro](NSPanel-Pro.md))
- **Android-tablets** vanaf Android 7.0 (bijv. Teclast T65) en andere Android-wandpanelen
  ([graag melden](https://github.com/chochb/HA-Panel-Integration/issues/new))

</details>

<details>
<summary>Opbouw</summary>

- De **Android-app** ([chochb/HA-Panel](https://github.com/chochb/HA-Panel)) tekent Lovelace native.
- De **Home Assistant-integratie** ([chochb/HA-Panel-Integration](https://github.com/chochb/HA-Panel-Integration))
  installeert, configureert en verbindt de app.
- README: [English](https://github.com/chochb/HA-Panel-Integration/blob/main/README.md) ·
  [Deutsch](https://github.com/chochb/HA-Panel-Integration/blob/main/README.de.md)
- Wijzigingslog: [app](https://github.com/chochb/HA-Panel/blob/main/CHANGELOG.md) ·
  [integratie](https://github.com/chochb/HA-Panel-Integration/blob/main/CHANGELOG.md)

</details>
