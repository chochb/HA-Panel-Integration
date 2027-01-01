# Funktionen

Was das Display über das Dashboard hinaus mitbringt: Hardware (Relais, Sensoren, Tasten), Sprachassistent, Bluetooth-Proxy und Kamera.

## Einrichten

![Bereich Hardware in HA Panel](../images/wiki/hardware-setup.de.jpg)

1. **HA Panel** › Display › Bereich **Hardware und Anwesenheit**, Karten *Relais und Eingänge*, *Sensoren und Kamera*, *Bluetooth*.
2. **Relais und Eingänge**: abschalten, was nicht angeschlossen ist; die Entitäten verschwinden.
3. **Sensoren und Kamera**: Licht, Annäherung, Temperatur (mit Korrektur), Kamera bei Tablets.
4. **Bluetooth**: Bluetooth-Proxy; danach das gefundene ESPHome-Gerät in HA hinzufügen.
5. **Musik-Player (Sendspin)**: das Display wird ein Player in Music Assistant.

![Bereich Sprachassistent in HA Panel](../images/wiki/voice-setup.de.jpg)

1. **HA Panel** › Display › Bereich **Sprachassistent**.
2. **Allgemein**: einschalten; die Einrichtung von Home Assistant öffnet sich (Assistent, Stimme, Aktivwort-Test). **Aktivwort** wählen, optional ein **Zweites Aktivwort**.
3. **Erkennung**: Empfindlichkeit und Ton beim Aktivwort (**Anhören** spielt ihn ab). **Ton nach dem Sprechen** (ab Werk aus) gibt einen kurzen Ton am Display, sobald du fertig gesprochen hast, damit du weißt, dass der Assistent arbeitet.

## Typische Fälle

| Ich möchte … | Einstellung |
|---|---|
| dass die eingebaute Temperatur zum Thermometer passt | **Temperaturkorrektur** unter *Sensoren*, z. B. −3,5 °C |
| dass der SW-Eingang Relais 1 schaltet | Bereich *Gesten und Tasten* › Eingang › *Entität umschalten* |
| eine LED an einer XL-Taste zeigt die scharfe Alarmanlage | Schalter *Tasten-LED n* in einer Automation |
| nachts keine Reaktion auf Sprache | *Pausiert*, am besten im Modus *Schlafen* |
| Antworten und Timer über einen Lautsprecher (HomePod, Sonos, Music Assistant) | Karte *Ausgabe*: **Lautsprecher**, dann *Sprachantworten und Ansagen*; Karte *Timer*: *Timer-Ende auf* |
| hören, dass mein Satz angekommen ist, während die Antwort noch dauert (besonders mit Lautsprecher) | **Ton nach dem Sprechen** (Karte *Erkennung*); er kommt immer vom Display |
| zu oft „Kein Text erkannt“ | **Mikrofonlautstärke** 2-fach bis 4-fach (Karte *Mikrofon*) |
| schneller gesprochene Antworten | ein Assistent, der streamt (LLM + Streaming-TTS, z. B. HA Cloud oder Piper) |
| „Stell einen Nudel-Timer auf 8 Minuten“ | geht, sobald Sprache an ist, siehe [Timer](Notifications.md#timers) |

## Im Detail

<!-- help:hardware -->
<details><summary>Hardware</summary>
<a id="hardware"></a>

Abgeschaltete Hardware wird nicht mehr gelesen, ihre Entitäten verschwinden aus HA: weniger Last, weniger Durcheinander. Ein Relais, das das Thermostat nutzt, bleibt gesperrt. Jede Zeile zeigt, wofür die Funktion gerade genutzt wird (z. B. Lichtsensor steuert die Helligkeit, Tasten belegt).

Welche Zeilen erscheinen, hängt vom Gerät ab: Shelly-Displays haben Relais, Eingang und Sensoren (X1 ohne Annäherung, X2 ein Relais); NSPanel Pro Gen1 Licht und Annäherung, Gen2 zusätzlich 2 Relais; Tablets Licht, Annäherung und Kamera.

**Temperaturkorrektur**: Das Display wärmt sich selbst, der eingebaute Sensor misst deshalb oft zu warm (X2 etwa 3 bis 4 °C). Den Unterschied zu einem Referenzthermometer eintragen; HA, Display und Thermostat nutzen den korrigierten Wert.

**Kamera (Bewegung)**: Die Frontkamera erkennt Bewegung auf dem Display selbst, ohne Bilder zu speichern oder zu senden. HA bekommt nur Bewegung ja/nein; sie weckt wie die Annäherung.

</details>
<!-- /help:hardware -->

<!-- help:voice -->
<details><summary>Sprachassistent</summary>
<a id="voice"></a>

Das Display hört lokal auf das Aktivwort und schickt die Sprache dann an HA Assist (Einstellungen › Sprachassistenten). Die Entität *Assistent* des Displays wählt, welcher Assistent antwortet.

Höhere Empfindlichkeit hört leisere oder entferntere Sprache, löst aber öfter versehentlich aus. *Pausiert* stoppt Zuhören, Ton und Leuchtrand, ohne die Sprache auszuschalten; Ansagen und Timer laufen weiter.

**Sprachverstärkung am Display** (Karte *Ausgabe*, Integration 3.2.9, App 3.4.8): macht Sprachantworten und Ansagen am Display 0–15 dB lauter, für kleine Displays, die auch bei voller Lautstärke zu leise sind. Verstärkt wird nur die Antwort selbst; Musik, Timer und Systemlautstärke bleiben, wie sie sind. Hohe Werte können verzerren. 0 dB = aus (ab Werk).

**Lautsprecher** (Karte *Ausgabe*): Sprachantworten und Ansagen über einen Medienplayer statt am Display oder zusätzlich. Rückfragen gehen weiter: Das Display hört wieder zu, sobald der Lautsprecher fertig ist. Gilt für Sprache über HA Panel und über ESPHome. Ist der Lautsprecher nicht erreichbar, spielt das Display die Antwort selbst. Bei Music-Assistant-Playern lässt sich der **Ankündigungston** (Vorab-Gong, gut 2 s) abschalten, mit *Nie* ganz oder mit *Nicht bei Sprachantworten* nur für Sprachantworten: Antworten beginnen dann früher, Ansagen behalten ihren Gong. Für das Timer-Ende gibt es in der Karte *Timer* eine eigene Zeile *Gong vor Timer-Ende*.

</details>
<!-- /help:voice -->

<details>
<summary>Zweites Aktivwort, eigene Aktivwörter</summary>

Das **Zweite Aktivwort** hat eigene Empfindlichkeit, Ton, Lautstärke und Farbe; die Entität **Assistent 2** wählt seinen Assistenten (wie bei Voice PE). Beide sind gleichzeitig aktiv; Rückfragen bleiben beim Wort, das das Gespräch begonnen hat.

**Eigenes Aktivwort**: die Adresse eines microWakeWord-v2-Modells (Manifest `.json` mit der `.tflite` daneben), z. B. Dateien in `/config/www/wakewords/` und die Adresse `/local/wakewords/hey_aether.json`. Das Display lädt und prüft es einmal. Lässt es sich nicht laden, nutzt das Display *Okay Nabu* und HA zeigt eine Reparatur. Mit Sprache über ESPHome kommen eigene Wörter stattdessen aus `/config/custom_wake_words/`.

</details>

<details>
<summary>Mikrofon, optischer Hinweis</summary>

**Mikrofon**: Home Assistant kann den Ton vor der Erkennung aufbereiten, wie bei ESPHome-Satelliten: **Automatische Verstärkung** (0–31 dB), **Rauschunterdrückung** und **Mikrofonlautstärke** (Standard, 2-fach … 10-fach). Ist die Sprache zu leise, zuerst die Lautstärke erhöhen (2- bis 4-fach); zu viel übersteuert. Alles ab Werk aus, gilt für beide Aktivwörter.

**Optischer Hinweis** (ab Werk aus): **Leuchtrand**, **Blase** oder **Beides** in einer wählbaren Farbe; zeigt Zuhören, Nachdenken, Antwort und Fehler, auch über dem Bildschirmschoner.

</details>

<details>
<summary>Sprache über ESPHome</summary>

Mit eingeschaltetem Sprachassistenten ist das Display auch ein ESPHome-Gerät (dasselbe, das der Bluetooth-Proxy nutzt). Sobald HA es unter *Einstellungen › Geräte & Dienste › ESPHome* hinzugefügt hat, läuft die Sprache auf dem ESPHome-Standardweg, wie bei Voice PE: Das ESPHome-Gerät bekommt Satellit, Aktivwort 1 und 2, Assistent 1 und 2, Sprechende-Erkennung und die Timer-Liste.

HA Panel stellt selbst um: Die eigenen Satellit- und Assistent-Entitäten werden entfernt, ihre Entitäts-IDs wandern zu den ESPHome-Entitäten (Automationen laufen weiter), Aktivwörter und Assistenten werden übernommen, ein eigenes Aktivwort wird nach `/config/custom_wake_words/` kopiert (eine Reparatur bittet um einen Neustart). Ton, Hinweis und Mikrofon bleiben in HA Panel; **ESPHome-Gerät öffnen** führt zum Rest. Zurück: ESPHome-Eintrag deaktivieren.

**Aktivwort-Prüfung** (Home Assistant 2026.12, *Einstellungen › System › Labs › Next-generation voice*): Das Display schickt die letzten 1,5 s Ton mit; Ton und Leuchtrand kommen erst, wenn HA das Wort bestätigt hat. Geht, wenn jedes gewählte Aktivwort eine Prüfung hat (*Okay Nabu*, *Hey Jarvis*, *Hey Mycroft*). Danke an @slawekwawrzyniak-glitch ([#85](https://github.com/chochb/HA-Panel/pull/85)).

</details>

<details>
<summary>Tasten-LEDs (Wall Display XL)</summary>

Jede der vier Tasten hat eine LED, *Tasten-LED 1* … *Tasten-LED 4* (von oben nach unten), als Schalter in HA, z. B. um zu zeigen, dass ein Licht oder die Alarmanlage an ist.

</details>

<details><summary>Musik-Player (Sendspin)</summary>

Ab App 3.4.11b2 und Integration 3.3.3b3 kann das Display Musik von [Music Assistant](https://www.music-assistant.io/) als **Sendspin**-Player abspielen, synchron mit deinen anderen Sendspin-Playern.

1. **HA Panel** › Display › Bereich **Hardware und Anwesenheit** › Karte *Musik-Player (Sendspin)* › **Musik-Player** an.
2. Das Display findet Music Assistant selbst. Falls nicht, unter **Server** die Adresse eintragen, z. B. `192.168.1.5:8927`.
3. **Kopplung:** in Music Assistant beim neuen Player *Koppeln* wählen und das **Kopplungs-Token** von der Karte eintragen (Knopf *Kopieren*). Oder **Ohne Kopplung zulassen** einschalten – dann darf jeder Sendspin-Server im Heimnetz das Display nutzen.
4. Der Player erscheint in Music Assistant (und als `media_player` in HA) mit dem Namen des Displays.

Während der Sprachassistent zuhört oder antwortet, ist die Musik stumm und kommt danach zurück. Der Player braucht wenig Speicher (im Leerlauf etwa 17 MB mehr) und belegt keinen Audio-Fokus, solange nichts spielt. Status am Display: *Einstellungen › Verbindung › Musik-Player*.

</details>
