# Verbindungsabbrüche

HA Panel beobachtet im Hintergrund die Verbindung jedes Displays zu Home Assistant. Bricht sie an einem Display immer wieder ab, erscheint unter *Einstellungen › System › Reparaturen* eine **Reparatur** – mit der wahrscheinlichen Ursache und was du tun kannst. Keine Benachrichtigung, höchstens eine Reparatur je Display.

## Wann erscheint die Reparatur?

- Ab **5 Abbrüchen in 24 Stunden** an einem Display.
- Sie verschwindet von selbst, sobald es weniger als 3 in 24 Stunden sind.
- **Neustarts von Home Assistant zählen nicht** (dann verbinden sich alle Displays neu, das ist normal), ebenso wenig Installationen oder Updates der App.
- Die Reparatur nennt das Muster und die letzten Abbrüche mit Uhrzeit, Dauer, Ursache und Grund.

## Wahrscheinliche Ursachen

HA Panel schließt die Ursache aus dem Muster der Abbrüche. In dein WLAN sieht es nicht hinein – das Ergebnis ist ein Hinweis, kein Beweis.

| Muster | Wahrscheinliche Ursache | Empfehlung |
|---|---|---|
| Kurz nach „Bildschirm an“ (innerhalb 60 s) | WLAN-Stromsparen des Displays bei Bildschirm aus (z. B. Shelly Wall Display X2i) | App aktuell halten (ab 3.4.2 prüft HA Panel die Verbindung gleich nach dem Aufwachen und verbindet sich in Sekunden neu); Access Point in der Nähe prüfen |
| App älter als 3.4.2 | Bekanntes Problem nach dem Aufwachen | App-Update installieren |
| Mehrere Displays gleichzeitig | Netzwerk (Router, Access Point, Switch) oder ausgelastetes Home Assistant | Protokoll von Router/Access Point zu diesen Zeiten, Sicherungen/Updates in HA, Stromversorgung der Netzwerkgeräte |
| Anderer Access Point nach dem Abbruch (App ab 3.4.11) | Roaming zwischen zwei Access Points | WLAN am Display prüfen, Sendeleistung des entfernteren Access Points senken, zum Test schnelles Roaming/Band-Steering aus |
| Schwacher WLAN-Empfang (unter −75 dBm) | WLAN-Empfang am Display | Access Point näher oder zusätzlich, 2,4 GHz reicht weiter |
| App abgestürzt oder neu gestartet | Absturz | Diagnose herunterladen und [Fehler melden](Reporting-Issues.md) |
| App oder Display neu gestartet (HA verlor die Verbindung, die App meldete danach keinen Abbruch) | Absturz, Neustart von Hand, Neuinstallation, Stromausfall | Selbst neu gestartet? Reparatur ignorieren. Sonst Diagnose + [melden](Reporting-Issues.md) |
| Kein Muster | unbekannt | WLAN-Empfang und Stromversorgung prüfen; hält es an, Diagnose + Fehler melden |

## Wo sehe ich die Abbrüche?

- **Diagnose des Displays** (*Einstellungen › Geräte & Dienste › HA Panel › Display › Diagnose herunterladen*): Abschnitt *connections* listet jeden Abbruch der letzten 7 Tage mit Uhrzeit, Grund, Dauer, Sekunden nach „Bildschirm an“, WLAN-Empfang und vermuteter Ursache.
- Sensor **Verbunden** des Displays: Attribute *disconnects_24h* und *disconnect_cause*, dazu *last_disconnect*, *last_disconnect_reason* und *last_disconnect_offline_s*. Nutzbar in eigenen Automationen.

> [!NOTE]
> Sekunden nach „Bildschirm an“ und WLAN-Empfang liefert die App (ab 3.4.10). Mit älteren Apps erkennt HA Panel Abbrüche nach dem Aufwachen weniger sicher.
