# Installation

Die Integration einmal installieren; jedes Display richtest du danach mit einem Assistenten in Home Assistant ein.

![Einrichtungsassistent](../images/wiki/install-wizard.svg)

## Einrichten

1. Einstellungen › **Marketplace** (HA 2026.11+) oder **HACS** › Repository `https://github.com/chochb/HA-Panel-Integration` hinzufügen, **HA Panel** installieren, Home Assistant neu starten.
2. Einstellungen › Geräte & Dienste › **Integration hinzufügen** › *HA Panel*. Damit kommt die Seite **HA Panel** in die Seitenleiste.
3. Am Display einmal **adb über WLAN** einschalten (siehe unten).
4. Das Display erscheint unter Einstellungen › Geräte & Dienste › **Entdeckt**. **Hinzufügen** klicken (oder *Gerät hinzufügen* › IP-Adresse).
5. Dem Assistenten folgen: was HA Panel ersetzt → adb → Dashboard → Funktionen → Shelly-Entitäten → Selbsttest.

> [!TIP]
> Shelly Wall Displays, die schon in der Shelly-Integration sind, werden von selbst entdeckt. Im Assistenten **Übernehmen** wählen, dann laufen deine Automationen mit denselben Entitäts-IDs weiter.

## Typische Fälle

| Wenn … | dann … |
|---|---|
| es ein Shelly Wall Display in der Shelly-Integration ist | erscheint es unter *Entdeckt* |
| es ein NSPanel Pro oder Tablet ist | *Gerät hinzufügen* › IP-Adresse, oder die App selbst installieren |
| du die App selbst installiert und die HA-Adresse eingetragen hast | wartet das Display unter *Entdeckt* auf Freigabe |
| Port 5555 nicht antwortet | zeigt der Assistent die adb-Anleitung für dieses Modell |
| das Display „USB-Debugging zulassen?“ fragt | **Von diesem Computer immer zulassen** ankreuzen und **Zulassen** tippen |
| der Selbsttest rote Punkte zeigt | beheben und **Erneut prüfen** klicken (auch später unter *System › Diagnose*) |

<details>
<summary>Voraussetzungen</summary>

- Home Assistant 2025.1 oder neuer (Marketplace ab 2026.11, davor HACS)
- Jedes Android-Gerät mit Android 7.0 oder neuer im selben Netz, z. B. ein Tablet oder ein Wandpanel. Zusätzliche
  Hardware-Unterstützung für Shelly Wall Display (X1, X1i, X2, X2i, XL) und Sonoff NSPanel Pro (Gen1, Gen2)
- adb über WLAN einmal eingeschaltet; bei manchen Geräten braucht das einen Computer mit `adb` und ein USB-Kabel

</details>

<details>
<summary>adb an einem Shelly Wall Display</summary>

1. Display: **Einstellungen › Allgemein › Über das Gerät**. Auf die Zeilen **FW-Version** (F) und **Hardware-Revision** (H) tippen:
   - ab Firmware 2.8.4, alle Modelle (auch 2.8.7): `H F H H F F F F`, höchstens 2 s zwischen den Tipps. Ist der Debug-Modus schon an, schaltet dieselbe Folge ihn wieder aus.
   - Firmware bis 2.8.3: `F H F F H F H H`
2. Die Shelly-**Developer Options** öffnen sich (nur auf Englisch), später auch unter **Einstellungen › Developer Options**. **Open Android settings** › **Entwickleroptionen** › **USB-Debugging** an.
3. Ab Firmware 2.8.5: in den Shelly-Developer-Options **Enable ADB** (adb über WLAN, Port 5555) einschalten. Ältere Firmware: Computer per USB anschließen,
   `adb devices` (am Display bestätigen) und `adb tcpip 5555`, abstecken. Port 5555 bleibt nach Neustarts offen.
   Beschriftungen wie in Firmware 2.8.7; die Shelly-Menüs folgen der Displaysprache, die Shelly-Developer-Options sind immer englisch.

**Firmware 2.8.6:** Hier wurde gemeldet, dass die Tippfolge die Entwickleroptionen nicht öffnet ([ShellyElevate #125](https://github.com/RapierXbox/ShellyElevate/issues/125)). In 2.8.7 ist die Freischaltung gegenüber 2.8.5 unverändert: auf 2.8.7 aktualisieren und die Folge oben tippen.

</details>

<details>
<summary>Firmware 2.8.6, 2.8.7 und adb</summary>

- Ab Firmware 2.8.4 bis 2.8.7 klappt die Freischaltung oben auf allen Modellen; 2.8.7 enthält dieselbe Folge wie 2.8.5.
- Für **2.8.6** wurde eine wirkungslose Folge gemeldet. Auf 2.8.6: auf 2.8.7 aktualisieren.
- adb blieb bei Updates bis 2.8.5 an (für spätere noch nicht bestätigt). Der Einrichtungsassistent liest die Firmware und gibt nur auf 2.8.6 einen
  Hinweis; solange HA Panel nicht installiert ist, warnt eine Reparaturmeldung, wenn die Shelly-Integration 2.8.6 anbietet.

</details>

<details>
<summary>adb an NSPanel Pro, Tablet oder anderem Panel</summary>

- **NSPanel Pro:** siehe [NSPanel Pro](NSPanel-Pro.md). Es nimmt adb ohne Abfrage an.
- **Tablets:** Android-Einstellungen › Über das Telefon › 7 × auf **Build-Nummer** tippen › Entwickleroptionen › **USB-Debugging** an.
  Android 11+: **Debugging über WLAN** an; älter: einmal per USB, `adb devices`, bestätigen, `adb tcpip 5555`.
  Manche Panels haben adb auf Port 5555 schon an.
- **Ohne adb:** `hapanel.apk` selbst installieren und in der App die Home-Assistant-Adresse eintragen. Das Display wartet
  dann unter *Entdeckt* auf Freigabe. Updates und Fernwartung brauchen trotzdem adb.

</details>

<details>
<summary>Was der Assistent Schritt für Schritt tut</summary>

1. **Modellkarte:** was HA Panel bei diesem Modell ersetzt, was bleibt, der Rückweg.
2. **adb:** prüft Port 5555 und verbindet mit dem eigenen adb-Schlüssel der Integration (am Display bestätigen, bis 60 s).
3. **Dashboard:** Vorschlag = Bereichsname des Displays.
4. **Installieren:** die App wird Startbildschirm; HA-Benutzer, Token und Schlüssel werden eingerichtet (keine extra Freigabe).
5. **Funktionen:** Werkseinstellungen für den Modelltyp (Annäherung, Schoner, Akkuautomatik, lokales Thermostat).
   Alles lässt sich später in der Seitenleiste ändern.
6. **Shelly-Entitäten** (nur Shelly): **Übernehmen** (empfohlen: HA-Panel-Entitäten bekommen die bisherigen IDs,
   Shelly-Entitäten `_shelly`, der Shelly-Eintrag wird deaktiviert), **Parallel** oder **Nur deaktivieren**.
7. **Selbsttest:** Verbindung, App-Version, Zugang, adb, Startbildschirm, Dashboard, Bildschirm, Uhr, Temperatur,
   Relais und Anwesenheit. Rote Punkte sagen, was zu tun ist.

Der Gerätetyp entscheidet, was angeboten wird: Relais, Tasten und Stargate bei Shelly, Android-Ruhezustand aus und
Sperrbildschirm-Recht beim NSPanel Pro, Akku und Kamera bei Tablets.

</details>

<details>
<summary>Die Seite HA Panel in der Seitenleiste</summary>

Oben das Display wählen. Links steht die Bereichsliste in den Gruppen *Anzeige*, *Funktionen* und *Gerät*, jeder Bereich mit Kurzstatus; rechts der gewählte Bereich. Auf dem Handy erscheint erst die Liste, dann der Bereich mit Zurück-Pfeil. Gesperrte Einstellungen zeigen ihren Grund und führen mit *Ändern* zur Ursache; die *Übersicht* sammelt sie unter *Hinweise*; die Zahl neben *Übersicht* zählt sie. *Ignorieren* zählt einen bewusst gewollten Hinweis nicht mehr (die Einstellung bleibt), *Wieder zeigen* holt ignorierte Hinweise zurück. Jeder Bereich ist eine Spalte aus Karten (z. B. *Zeitablauf*, *Aufwecken*); nur große Gruppen öffnen sich als Unterseite aus einer Liste, die Pfadzeile darüber führt zurück. Das Suchfeld in der Kopfzeile (am Handy über der Bereichsliste) findet jede Einstellung samt Bereich. Auf Desktop und Tablet stehen die Displays als Reiter in der Kopfzeile; was nicht mehr passt, wandert von rechts in die Auswahl *Weitere*. Die Reihenfolge ändert man durch Ziehen eines Reiters (Maus ziehen, am Tablet lange drücken) oder über *Reihenfolge ändern …* in *Weitere* mit den Pfeilen. Am Handy wählt man das Display über die Pille in der Kopfzeile; die Pfeile in dieser Liste ändern die Reihenfolge. Verbindung, Versionen und Befunde stehen in der Statuskarte der *Übersicht*. Der Seitentitel trägt Hilfe, die Modus-Auswahl und rechts das Zurücksetzen-Symbol ↺; der Hauptschalter ist die erste Zeile der ersten Karte. Vor einer Änderung, durch die etwas anderes nicht mehr wirkt, fragt die Seite nach. Der Bereich *Modi* listet alle Modi. Ein Bereich lässt sich direkt verlinken, z. B.
`/hapanel#screen`. Status-Chips zeigen Verbindung, Versionen und Last. *?* erklärt die Seite; das Buch-Symbol öffnet
dieses Wiki; das Info-Symbol einer Karte öffnet die ausführliche Hilfe. ↺ im Seitentitel öffnet ein Fenster, in dem du die Karten des Bereichs zum Zurücksetzen auswählst. Das Kopiersymbol im Kopf jedes Abschnitts (auch an Kacheln und Unterseiten; der erste Abschnitt eines Bereichs heißt *Allgemein*) überträgt Einstellungen auf andere Displays (im Fenster erst die Einstellungen, dann die Ziel-Displays wählen): Was du in dieser Sitzung im Abschnitt geändert hast, ist vorgewählt und abwählbar, alle übrigen Einstellungen des Abschnitts lassen sich dazuwählen. Vor dem Übertragen wird jedes Ziel geprüft: Was dort etwas kaputt machen würde (nichts weckt mehr das Display, Ansicht eines anderen Dashboards), wird nie übertragen; was dort nicht wirkt oder zum Raum gehört, steht mit Haken zur Wahl. *Rückgängig* stellt 10 Minuten lang den alten Stand her. Nach einer Änderung von Hand bietet eine Leiste an, sie auf Displays mit bisher gleichem Wert zu übernehmen (Displays als Pillen, antippen wählt ab oder an); *System › Ansicht › Übernehmen anbieten* schaltet das ab.

</details>

<details>
<summary>App-Quelle und Updates</summary>

Integration › **Konfigurieren** › **Quelle für App-Updates**:

```
https://github.com/chochb/HA-Panel/releases/latest/download
```

Alle 15 Minuten liest die Integration `hapanel.json` (Version, SHA-256, Notizen) und lädt `hapanel.apk`, wenn sie neu
ist. Die vorherige Version bleibt (`hapanel-prev.apk`) für ein Zurück. APKs je Architektur (`abis`) werden genutzt,
wo sie passen. Feld leer lassen, um `hapanel.apk` und `hapanel.json` selbst in `/config/hapanel/` abzulegen.

Neue App-Versionen erscheinen als `update.<display>_app`; die Installation behält Zugang, Schlüssel und Einstellungen.
Integrations-Updates kommen über den Marketplace (oder HACS). Siehe auch [Beta-Kanal](Beta-Channel.md).

</details>
