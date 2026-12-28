# Funktionen

Was das Display über das Dashboard hinaus kann: Hardware, Sprachassistent, Bluetooth-Proxy und Kamera.

## Einrichten

1. Öffne **HA Panel** in der Seitenleiste, wähle das Display, Bereich **Hardware**.
2. Schalte ab, was du nicht brauchst; die Entitäten verschwinden.

<!-- help:hardware -->
<a id="hardware"></a>

## Hardware

Abgewählte Funktionen liest das Display nicht mehr, und ihre Entitäten verschwinden aus HA. Das spart Last und hält das Gerät übersichtlich.

Ein Relais, das das Thermostat schaltet, bleibt gesperrt. Bluetooth-Proxy: das Display leitet Bluetooth-Pakete an HA weiter (ESPHome), danach in HA unter Entdeckt hinzufügen.

Kamera (Bewegung): die Frontkamera erkennt Bewegung auf dem Display selbst, ohne Bilder zu speichern oder zu senden. HA bekommt nur Bewegung ja/nein, sie weckt wie die Annäherung.

Welche Zeilen erscheinen, hängt vom Gerät ab: Shelly-Displays haben Relais, Eingang und Sensoren (das X1 ohne Näherung; das X2 hat ein Relais, ab App 3.4 erscheint nur Relais 1); NSPanel Pro Gen1 nur Licht und Näherung, Gen2 zusätzlich 2 Relais; Tablets Licht, Näherung und Kamera.

**Temperaturkorrektur** (unter Sensoren, ab Integration 3.1.1b6 und App 3.3.2b7): Das Display erwärmt sich selbst (Elektronik, Hintergrundbeleuchtung), der eingebaute Sensor misst deshalb oft zu warm, beim X2 etwa 3 bis 4 °C. Trage den Unterschied zu einem Vergleichsthermometer ein, z. B. −3,5 °C (−10 bis +10 °C, Schritt 0,1). Das Display rechnet ihn selbst ein: der Temperatursensor in HA, die Anzeige am Display und ein Thermostat mit dem Display-Sensor sehen denselben Wert, auch ohne HA. Als Entität im Gerät über das Augen-Symbol.

**Tasten-LEDs** (Wall Display XL, ab Integration 3.2.0 und App 3.4): jede der vier Tasten hat eine LED, von oben nach unten *Tasten-LED 1* … *Tasten-LED 4*, als Schalter in HA. Damit zeigst du z. B., dass ein Licht oder die Alarmanlage an ist.

<!-- /help:hardware -->

<!-- help:voice -->
<a id="voice"></a>

## Sprachassistent

Das Display hört lokal auf das Aktivwort und schickt erst danach die Sprache an den Assistenten in HA (Einstellungen › Sprachassistenten). Welcher Assistent antwortet, legt die Entität „Assistent“ des Displays fest.

**In Home Assistant einrichten**: Direkt nach dem Einschalten öffnet sich die Einrichtung von Home Assistant für Sprach-Satelliten (Aktivwort testen, Assistent und Stimme wählen), wie *Sprachassistent einrichten* auf der Geräteseite. Später über **Einrichten …** in der Karte. Ist der Dialog noch nicht geladen, öffnet sich stattdessen die Geräteseite.

Empfindlichkeit: höher erkennt leiser und weiter weg, löst aber öfter versehentlich aus.

**Ton**: kurzer Ton, wenn das Aktivwort erkannt ist (mehrere Töne oder keiner), mit eigener Lautstärke; **Anhören** spielt ihn am Display.

**Optischer Hinweis** (optional, Standard aus): **Leuchtrand**, **Blase** oder **Beides**, in wählbarer Farbe. Zeigt Zuhören, Denken, Antwort und Fehler, auch über dem Bildschirmschoner.

**Pausiert**: hört nicht auf das Aktivwort, kein Ton, kein Leuchtrand – ohne den Sprachassistenten auszuschalten. Satellit, Assistenten und ESPHome-Gerät bleiben, beim Fortsetzen startet keine Einrichtung; Ansagen und Timer laufen weiter. Gedacht für Modi wie *Nicht stören* (siehe [Modi](Modes.de.md)). Als Entität: Schalter *Sprache pausiert* (Augen-Symbol).

Zweites Aktivwort: unter **Zweites Aktivwort** ein weiteres Wort wählen. Es hat eigene Empfindlichkeit, eigenen Ton, eigene Lautstärke und Farbe; die Entität **Assistent 2** legt seinen Assistenten fest (wie bei Voice PE). Beide Wörter sind gleichzeitig aktiv; Rückfragen bleiben beim Wort, mit dem das Gespräch begann.

Schnelle Antworten: Streamt der Assistent seine Antwort (LLM-Gesprächsagent mit einer TTS-Engine, die Streaming kann, z. B. Home Assistant Cloud oder Piper), spricht das Display schon nach dem ersten Satz, statt auf die ganze Antwort zu warten. Andere Assistenten funktionieren wie bisher.

Eigenes Aktivwort: unter **Eigenes Aktivwort** die Adresse eines microWakeWord-v2-Modells eintragen, im selben Format wie bei ESPHome: das Manifest (.json) mit dem .tflite-Modell daneben. Beide Dateien z. B. nach `/config/www/wakewords/` legen und `/local/wakewords/hey_aether.json` eintragen (eine volle http(s)-Adresse geht auch). Das Display lädt und prüft das Modell einmal; danach steht es unter dem Namen aus dem Manifest bei Aktivwort 1 oder 2 zur Wahl. Lädt es nicht, hört das Display auf das eingebaute Wort (*Okay Nabu*, Aktivwort 2 aus) und Home Assistant zeigt eine Reparatur mit dem Grund. Braucht App 3.3.9 oder neuer. Bei Sprache über ESPHome (siehe *Über ESPHome* unten) kommen eigene Aktivwörter stattdessen aus `/config/custom_wake_words/`; HA Panel kopiert ein vorhandenes beim Umzug dorthin.

**Mikrofon** (ab Integration 3.2.1b1, jede App-Version): Enden viele Befehle mit *„Kein Text erkannt“*, ist das Mikrofon des Displays für die Spracherkennung zu leise. Unter **Mikrofon** bereitet Home Assistant den Ton vor der Erkennung auf, mit denselben Einstellungen wie bei ESPHome-Sprachsatelliten: **Automatische Verstärkung** (0–31 dB, hebt leise Sprache an), **Rauschunterdrückung** (aus bis maximal, filtert Lüfter oder Brummen) und **Mikrofonlautstärke** (Standard, 2-fach bis 10-fach; in der Entität als Faktor 1–10). Ist die Sprache einfach zu leise, zuerst die Mikrofonlautstärke erhöhen (z. B. 2- bis 4-fach; das hat bei Int#64 geholfen); zu viel übersteuert. Automatische Verstärkung und Rauschunterdrückung können zusätzlich helfen. Alle drei sind anfangs aus und gelten für beide Aktivwörter. Sie gibt es auch als Entitäten des Displays (Augen-Symbol).

**Über ESPHome** (ab Integration 3.2.2 und App 3.4.2): Mit eingeschaltetem Sprachassistenten ist das Display auch ein ESPHome-Gerät (dasselbe wie für den Bluetooth-Proxy, über die MAC mit dem HA-Panel-Gerät verknüpft). Sobald Home Assistant es unter *Einstellungen › Geräte & Dienste › ESPHome* hinzugefügt hat, läuft die Sprache auf dem ESPHome-Standardweg wie bei Voice PE: Das ESPHome-Gerät bekommt den Satelliten, **Aktivierungswort** 1 und 2, **Assistent** 1 und 2, **Sprechende-Erkennung** und die Timer-Liste. Eigene Aktivwörter kommen dann aus `/config/custom_wake_words/` (Manifest .json und .tflite mit gleichem Namen, gelesen beim Start von Home Assistant) und sind wie die eingebauten wählbar. HA Panel stellt selbst um: Eigener Satellit und Assistent-Entitäten entfallen, ihre Entitäts-IDs gehen an die ESPHome-Entitäten (Automationen laufen weiter), Assistenten und Aktivwörter werden übernommen, der Bereich geht ans ESPHome-Gerät, falls es keinen hat, und ein eigenes Aktivwort aus `/config/www` wird nach `/config/custom_wake_words/` kopiert (eine Reparatur bittet um einen Neustart). Die übrigen ESPHome-Entitäten (Aktivierungswörter, Sprechende-Erkennung, Bluetooth-Proxy, Timer-Liste) bekommen denselben Anfang der Entitäts-ID wie die HA-Panel-Entitäten, und die in HA Panel eingestellten Aktivwörter bleiben erhalten. Ton, Anzeige und Mikrofon bleiben in dieser Karte; **ESPHome-Gerät öffnen** führt zum Rest. Am ESPHome-Gerät gibt es außerdem den Schalter **Bluetooth proxy** und die Karte **Einrichten** von Home Assistant; **Konfigurieren** in der Geräteinfo (auch beim HA-Panel-Gerät) öffnet diese Seitenleiste mit dem Display. Zurück: den ESPHome-Eintrag deaktivieren – HA Panel übernimmt Satellit und Assistenten wieder unter den alten Entitäts-IDs. Das vor dem Installieren einer Integration älter als 3.2.2 tun.

**Aktivwort-Prüfung** (ab App 3.4.5 und Home Assistant 2026.12, nur bei Sprache über ESPHome): Prüft Home Assistant das Aktivwort ein zweites Mal (Einstellungen › System › Labs › *Next-generation voice*; HA installiert dazu die App *Voice Support*), schickt das Display die letzten 1,5 s Ton mit. Ton und Leuchtrand kommen erst, wenn HA das Wort angenommen hat (meist nach etwa 0,4 s); lehnt HA ab, hört das Display still weiter. HA prüft nur, wenn alle eingestellten Aktivwörter einen Prüfer haben (derzeit *Okay Nabu*, *Hey Jarvis* und *Hey Mycroft*, keine eigenen Wörter); sonst bleibt alles wie bisher. Mit App 3.4.5 konnte Home Assistant nach einem Wechsel des Aktivworts beim alten Stand bleiben (noch keine Prüfung oder **Aktivierungswort 2** auf „kein Wort“); ab App 3.4.6 gilt der Wechsel sofort. Danke an @slawekwawrzyniak-glitch ([#85](https://github.com/chochb/HA-Panel/pull/85)).

**Sprach-Timer** (ab Integration 3.2.0 und App 3.4): sag z. B. *„Stell einen Timer auf 10 Minuten“* oder *„Stell einen Nudel-Timer auf 8 Minuten“*. Laufende Timer erscheinen als Live-Aktivität (ab App 3.4.6), wie beim Mitteilungsdienst: als Leiste unter der Kopfzeile oder als Live-Badge, je nach Einstellung der Live-Aktivitäten am Display (auch im Bildschirmschoner), mit Name, Countdown und Fortschritt; Wegwischen klappt sie ein, der Timer läuft weiter; Pausieren, Zeit dazu und Abbrechen gehen auch per Sprache. Läuft ein Timer ab, zeigt die Integration an diesem Display eine Live-Mitteilung (ohne Tasten; Antippen oder Wegwischen bestätigt sie auf allen Displays); auf Wunsch pulsiert der Bildschirmrand orange. Tippen auf einen laufenden Timer zeigt *+5 Min*, *Restzeit …*, *Pause*/*Fortsetzen* und *Stopp* (ab App 3.4.6, Integration 3.2.7); der Ton beim Ablauf ist je Display einstellbar (aus, Systemton, Wecker, Aktivwort-Töne). Mehr: [Mitteilungen › Sprach-Timer](Notifications.md#voice-timers).

<!-- /help:voice -->
