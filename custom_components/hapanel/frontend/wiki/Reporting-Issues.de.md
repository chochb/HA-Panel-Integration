# Fehler melden

Etwas geht nicht? Eine Datei verrät uns fast alles. Bitte häng sie an jede Fehlermeldung.

## 1. Diagnose herunterladen

Einstellungen › Geräte & Dienste › HA Panel › dein Display › ⋮ › **Diagnose herunterladen**.

Abkürzung: HA-Panel-Seitenleiste › Display › System › Selbsttest › **Diagnose herunterladen** oder **Fehler melden** (öffnet das Formular mit deinen Versionen).

Die Datei enthält Versionen, die Einstellungen des Displays, den Selbsttest, den Verlauf (was hat den Bildschirm geschaltet und warum), Dashboard-Befunde, das App-Log (letzte 500 Zeilen), Absturzberichte mit Stacktrace (ab App 3.1), Zustand von Bildschirm und Hardware und den Hardware-Bericht.

Sie enthält **keine** IP- oder MAC-Adressen, E-Mail-Adressen, Hostnamen, Schlüssel, Tokens oder den Displaynamen. Schau trotzdem kurz rein, bevor du sie hochlädst.

Display offline? Die Datei enthält trotzdem den letzten App-Bericht, den Home Assistant bekommen hat.

## App-Absturz, sicherer Modus, Fehlerkarten

Ab App 3.3.4 mit Integration 3.1.3 erscheinen Probleme am Display unter *Einstellungen › Reparaturen*:

- **HA Panel abgestürzt** – die App wurde unerwartet beendet. Die Reparatur nennt Fehler und Code-Zeile.
- **HA Panel im sicheren Modus** – die App ist beim Anzeigen des Dashboards dreimal in fünf Minuten abgestürzt und startet jetzt ohne Dashboard, damit das Display verbunden bleibt. Sobald du das Dashboard in Home Assistant änderst oder für das Display ein anderes wählst, wird es wieder geladen; *Dashboard erneut laden* am Display tut dasselbe.
- **Karte(n) nicht darstellbar** – eine Karte ist gescheitert; sie zeigt eine Fehlerkarte, der Rest des Dashboards funktioniert.

Für alle drei: Diagnose und das **YAML des Dashboards** anhängen (Dashboard › ⋮ › Bearbeiten › ⋮ › Raw-Konfigurationseditor; Privates entfernen) – damit können wir den Absturz auf unseren Testdisplays nachstellen.

## Speicher wächst immer weiter

Ab App 3.4.5b6 beobachtet das Display seinen eigenen Speicher. Erreicht der Speicher nach dem Aufräumen das Dreifache des Werts nach dem Start (und mindestens 48 MB mehr), zählt es auf dem Display, welche Arten von Objekten den Speicher füllen, und legt einen **Speicherbericht** an: Klassennamen mit Anzahl und Größe plus einige interne Zähler. Keine Texte, Entitäten oder Dashboard-Inhalte; der Schnappschuss zum Zählen wird sofort gelöscht. 15 Minuten nach dem Start entsteht ein Vergleichsbericht. Ein Bericht hält die App 1–3 Sekunden an, höchstens alle 6 Stunden.

Die Berichte stehen in der Diagnose (`memory_reports`) und im App-Log (Zeilen mit *Speicherbericht*). Wird dein Display nach Stunden langsam oder startet neu, lade die Diagnose herunter, **bevor** du die App neu startest.

## 2. Optional: Debug-Protokoll

Nur wenn wir darum bitten oder bei Problemen mit der Installation bzw. auf Home-Assistant-Seite: Einstellungen › Geräte & Dienste › HA Panel › ⋮ › **Debug-Protokollierung aktivieren**, Problem nachstellen, dann **Debug-Protokollierung deaktivieren**. Home Assistant lädt die Protokolldatei herunter. Ab Integration 3.0.1b8 und App 3.1b7 schalten die Displays dabei auf ausführliches Protokoll: ihr Log, Sensorwerte und Helligkeitsänderungen landen in derselben Datei.

> [!WARNING]
> Dieses Protokoll kommt von Home Assistant und ist **nicht** von HA Panel anonymisiert. Such vor dem Hochladen nach IP-Adressen und Namen.

## 3. Issue anlegen

[Neue Fehlermeldung](https://github.com/chochb/HA-Panel-Integration/issues/new?template=bug_report.yml): was du gemacht hast, was du erwartet hast, was passiert ist, dann die Dateien hineinziehen.

## Tipps

- Notier die Uhrzeit: Verlauf und Log haben Zeitstempel.
- Bei Anzeigeproblemen hilft ein Foto oder Screenshot sehr.
