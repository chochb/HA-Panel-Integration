# Fehler melden

Etwas geht nicht? Eine Datei verrät uns fast alles. Bitte häng sie an jede Fehlermeldung.

## 1. Diagnose herunterladen

Einstellungen › Geräte & Dienste › HA Panel › dein Display › ⋮ › **Diagnose herunterladen**.

Abkürzung: HA-Panel-Seitenleiste › Display › System › Selbsttest › **Diagnose herunterladen** oder **Fehler melden** (öffnet das Formular mit deinen Versionen).

Die Datei enthält Versionen, die Einstellungen des Displays, den Selbsttest, den Verlauf (was hat den Bildschirm geschaltet und warum), Dashboard-Befunde, das App-Log (letzte 500 Zeilen), Absturzberichte mit Stacktrace (ab App 3.1), Zustand von Bildschirm und Hardware und den Hardware-Bericht.

Sie enthält **keine** IP- oder MAC-Adressen, E-Mail-Adressen, Hostnamen, Schlüssel, Tokens oder den Displaynamen. Schau trotzdem kurz rein, bevor du sie hochlädst.

Display offline? Die Datei enthält trotzdem den letzten App-Bericht, den Home Assistant bekommen hat.

## 2. Optional: Debug-Protokoll

Nur wenn wir darum bitten oder bei Problemen mit der Installation bzw. auf Home-Assistant-Seite: Einstellungen › Geräte & Dienste › HA Panel › ⋮ › **Debug-Protokollierung aktivieren**, Problem nachstellen, dann **Debug-Protokollierung deaktivieren**. Home Assistant lädt die Protokolldatei herunter. Ab Integration 3.0.1b8 und App 3.1b7 schalten die Displays dabei auf ausführliches Protokoll: ihr Log, Sensorwerte und Helligkeitsänderungen landen in derselben Datei.

> [!WARNING]
> Dieses Protokoll kommt von Home Assistant und ist **nicht** von HA Panel anonymisiert. Such vor dem Hochladen nach IP-Adressen und Namen.

## 3. Issue anlegen

[Neue Fehlermeldung](https://github.com/chochb/HA-Panel-Integration/issues/new?template=bug_report.yml): was du gemacht hast, was du erwartet hast, was passiert ist, dann die Dateien hineinziehen.

## Tipps

- Notier die Uhrzeit: Verlauf und Log haben Zeitstempel.
- Bei Anzeigeproblemen hilft ein Foto oder Screenshot sehr.
