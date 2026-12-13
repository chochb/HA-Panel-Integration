# Funktionen

Was das Display über das Dashboard hinaus kann: Hardware, Sprachassistent, Bluetooth-Proxy und Kamera.

## Einrichten

1. Öffne **HA Panel** in der Seitenleiste, wähle das Display, Bereich **Funktionen**.
2. Schalte ab, was du nicht brauchst; die Entitäten verschwinden.

<!-- help:hardware -->
<a id="hardware"></a>

## Hardware

Abgewählte Funktionen liest das Display nicht mehr, und ihre Entitäten verschwinden aus HA. Das spart Last und hält das Gerät übersichtlich.

Ein Relais, das das Thermostat schaltet, bleibt gesperrt. Bluetooth-Proxy: das Display leitet Bluetooth-Pakete an HA weiter (ESPHome), danach in HA unter Entdeckt hinzufügen.

Kamera (Bewegung): die Frontkamera erkennt Bewegung auf dem Display selbst, ohne Bilder zu speichern oder zu senden. HA bekommt nur Bewegung ja/nein, sie weckt wie die Annäherung.

Welche Zeilen erscheinen, hängt vom Gerät ab: Shelly-Displays haben Relais, Eingang und Sensoren; NSPanel Pro Gen1 nur Licht und Näherung, Gen2 zusätzlich 2 Relais; Tablets Licht, Näherung und Kamera.

<!-- /help:hardware -->

<!-- help:voice -->
<a id="voice"></a>

## Sprachassistent

Das Display hört lokal auf das Aktivwort und schickt erst danach die Sprache an den Assistenten in HA (Einstellungen › Sprachassistenten). Welcher Assistent antwortet, legt die Entität „Assistent“ des Displays fest.

Empfindlichkeit: höher erkennt leiser und weiter weg, löst aber öfter versehentlich aus.

**Ton**: kurzer Ton, wenn das Aktivwort erkannt ist (mehrere Töne oder keiner), mit eigener Lautstärke; **Anhören** spielt ihn am Display.

**Optischer Hinweis** (optional, Standard aus): **Leuchtrand**, **Blase** oder **Beides**, in wählbarer Farbe. Zeigt Zuhören, Denken, Antwort und Fehler, auch über dem Bildschirmschoner.

Zweites Aktivwort: unter **Zweites Aktivwort** ein weiteres Wort wählen. Es hat eigene Empfindlichkeit, eigenen Ton, eigene Lautstärke und Farbe; die Entität **Assistent 2** legt seinen Assistenten fest (wie bei Voice PE). Beide Wörter sind gleichzeitig aktiv; Rückfragen bleiben beim Wort, mit dem das Gespräch begann.

<!-- /help:voice -->
