# Sonoff NSPanel Pro

HA Panel läuft auf dem NSPanel Pro 86 und 120 (Gen1) und dem 86 Gen2. eWeLink läuft für Zigbee und Matter im Hintergrund weiter.

## Einrichten

1. **adb am Panel einschalten:**
   - Gen1: eWeLink-App › Panel-Einstellungen › 8 × auf die **Geräte-ID** tippen (Entwicklermodus) › ADB einschalten.
   - Gen2 / neuere Firmware: am Panel *Einstellungen › Über*, auf die Geräteinfo tippen, bis **ADB aktivieren** erscheint.
2. Home Assistant: Einstellungen › Geräte & Dienste › HA Panel › **Gerät hinzufügen** › IP-Adresse des Panels.
3. Dem Assistenten folgen (Dashboard, Funktionen, Selbsttest). Die App wird Startbildschirm.

> [!WARNING]
> Die Original-Firmware nimmt adb **ohne Bestätigung** an. Das Panel nur in einem vertrauenswürdigen Netz betreiben.
> Bei Gen1 endet laut Sonoff mit adb die Garantie-Unterstützung und es gibt keine Firmware-Updates mehr.

## Typische Fälle

| Wenn … | dann … |
|---|---|
| es zu oft von selbst aufwacht | **Näherungsschwelle** erhöhen (Zahlen-Entität, Standard 20, 5–500) |
| es beim Herangehen nicht aufwacht | **Näherungsschwelle** senken |
| du eWeLink zurück willst | *System › Fernwartung* › **Zu eWeLink wechseln** |
| eWeLink/MQTT die Gen2-Relais behalten soll | Relais unter *Hardware* abwählen |
| du ein Problem meldest | Geräteseite › ⋮ › **Diagnose herunterladen** und die Datei anhängen |

## Im Detail

<details>
<summary>Modelle</summary>

| Modell | Status |
|---|---|
| NSPanel Pro 86 (Gen1, 480×480, Android 8.1) | ✅ Lichtsensor, Annäherung, Helligkeit, Bildschirm aus/an; keine Relais |
| NSPanel Pro 120 (Gen1, 750×1334) | ✅ wie das 86; sofort aus und Wecken per Berührung |
| NSPanel Pro 86 Gen2 (RK3326-S, Android 11, 2 Relais) | ✅ eigenes Profil; 2 Relais-Schalter **experimentell** (über adb) |

Von Nutzern an echten Geräten getestet ([#15](https://github.com/chochb/HA-Panel/issues/15)).

</details>

<details>
<summary>Was die Integration am Panel ändert</summary>

- Androids eigenen Bildschirm-Ruhezustand aus (ein Gen1 lässt sich nicht mehr per Berührung wecken, wenn Android den Bildschirm ausgeschaltet hat).
- Das Recht „Bildschirm sperren“ (Geräteadministrator, nur *force-lock*), damit HA Panel den Bildschirm sofort ausschalten kann.
  Die Deinstallation über die Integration gibt es zuerst zurück; von Hand: *Android-Einstellungen › Sicherheit › Geräteadministratoren*.

</details>

<details>
<summary>Annäherung und Hardwarebericht</summary>

- Der Annäherungssensor meldet reflektiertes Licht, keinen Abstand. HA Panel lernt den Ruhewert und zählt als „nah“,
  wenn der Wert um die **Näherungsschwelle** steigt. Die Diagnose zeigt den aktuellen Ruhewert.
- Die Diagnosedatei enthält den Hardwarebericht: Android-Builddaten, Sensoren, Hintergrundlicht-/LED-/GPIO-/Eingabe-Knoten
  und Start-Apps. Keine IP- oder MAC-Adressen, Schlüssel oder Tokens.

</details>
