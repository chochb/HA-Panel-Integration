# Original-App und Deinstallation

Du kannst jederzeit zur Original-App des Geräts zurück, HA Panel deinstallieren oder ein Shelly-Display zurücksetzen.

![Original-App oder HA Panel](../images/wiki/switch-back.de.svg)

## Zurückwechseln

![Bereich System in HA Panel](../images/wiki/stargate-setup.de.jpg)

1. In der Seitenleiste **HA Panel** öffnen, Display wählen, Bereich **System**.
2. Karte *Gerät verlassen*, Zeile *Zu … wechseln* (z. B. *Zu Shelly Stargate wechseln*, *Zu eWeLink wechseln*): **Umschalten** tippen. Die Original-App wird Startbildschirm; HA Panel bleibt installiert und ruht. Zurück mit **Zu HA Panel wechseln**.
3. HA Panel entfernen: Karte *Gerät verlassen*, **Deinstallieren** oder, nur Shelly, **Werkseinstellungen** (siehe unten).

> [!NOTE]
> Es ist immer genau eine App Startbildschirm. HA Panel und die Original-App laufen nie nebeneinander im Vordergrund.

## Typische Fälle

| Wenn … | dann … |
|---|---|
| du die Original-App wieder ausprobieren willst | **Zu … wechseln**: umkehrbar, Einstellungen bleiben |
| du HA Panel auf diesem Gerät nicht mehr willst | **Deinstallieren** (Karte *Gerät verlassen*): Einstellungen bleiben für eine spätere Einrichtung |
| ein Shelly-Display wie neu sein soll | **Werkseinstellungen**: Deinstallation + Shelly-Reset, WLAN geht verloren |
| Automationen HA-Panel-Entitäten nutzen, während Shelly läuft | Reparatur *„&lt;Display&gt; läuft mit Shelly Stargate“* listet sie |

## Im Detail

<!-- help:remote-maintenance -->
<details><summary>Fernwartung</summary>
<a id="remote-maintenance"></a>

adb ist der Wartungszugang über das Netzwerk. HA Panel schaltet es für Installation und Updates kurz selbst ein und danach wieder aus.

HA Panel bleibt installiert und ruht. Zurückschalten geht jederzeit hier, adb bleibt dafür an. Deinstallieren entfernt die App ganz (Gerät verlassen).

</details>
<!-- /help:remote-maintenance -->

<details>
<summary>Original-App je Gerät</summary>

| Gerät | Original-App | Werkseinstellungen |
|---|---|---|
| Shelly Wall Display | Shelly-App (Stargate) | ✅ über Shelly |
| Sonoff NSPanel Pro | eWeLink (läuft für Zigbee/Matter im Hintergrund weiter) | – |
| Android-Tablets und andere Panels | HA Companion App, falls installiert, sonst der vorherige Startbildschirm | – |

</details>

<details>
<summary>Was das Wechseln im Detail tut</summary>

- HA Panel startet nichts und lässt adb an, damit du zurückwechseln kannst, auch nach Neustarts.
- Nur Shelly: das HA-Panel-Gerät in HA wird deaktiviert, der Shelly-Eintrag aktiviert, bei der Einrichtung übernommene
  Entitäts-IDs gehen an die Shelly-Entitäten zurück, und eine Reparatur listet Automationen usw., die HA-Panel-Entitäten
  ohne Shelly-Gegenstück nutzen.
- **Zu HA Panel wechseln** macht alles rückgängig.

</details>

<details>
<summary>Deinstallation und Werkseinstellungen</summary>

- **Deinstallieren:** wie Zurückwechseln, dazu: die App wird vom Gerät und das Gerät aus HA Panel entfernt.
  Einstellungen (Thermostat, Sprachassistent, Funktionen, Display) bleiben und kommen bei einer neuen Einrichtung wieder.
  Du kannst das Gerät auch auf seiner HA-Geräteseite löschen. Beim NSPanel Pro wird zuerst das Sperrbildschirm-Recht
  (Geräteadministrator) zurückgegeben.
- **Werkseinstellungen (nur Shelly):** Deinstallation, dann `Shelly.FactoryReset` über Stargate. Das Display verliert
  WLAN und alle Einstellungen und muss in der Shelly-App neu eingerichtet werden.

</details>
