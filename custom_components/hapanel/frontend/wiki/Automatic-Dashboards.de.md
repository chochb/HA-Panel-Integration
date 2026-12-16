# Automatische Dashboards

Dashboards, die sich selbst bauen (die HA-**Übersicht**, Bereiche, simon42, Grafit und andere Strategien), laufen auch auf dem Display, ohne Browser.

![So entstehen automatische Dashboards](../images/wiki/strategy-flow.svg)

## Einrichten

1. Das Strategie-Dashboard wie gewohnt in Home Assistant installieren (z. B. simon42 über HACS).
2. **HA Panel** › Display › **Dashboard und Aussehen** › Karte **Dashboard** öffnen und es wählen. Die **Übersicht** steht in der Liste.
3. Fertig. Die Integration berechnet die Ansichten und schickt sie ans Display.

> [!TIP]
> Unterseiten, die die aktuelle Ansicht verlinkt, werden vorab gebaut und öffnen sofort. Einstellbar unter *Dashboard und Aussehen › Leistung*.

## Typische Fälle

| Wenn … | dann … |
|---|---|
| du ein Gerät, einen Bereich oder eine Entität hinzufügst | wird das Dashboard im Hintergrund neu berechnet |
| sich nichts wirklich geändert hat | lädt das Display nicht neu |
| du eine Bereichs- oder Zusammenfassungs-Kachel tippst | öffnet die Seite vorübergehend; nach rechts wischen oder Zurück tippen |
| eine Strategie nicht laufen kann | steht ihr Fehler am Display und im HA-Log (`custom_components.hapanel.strategy`) |
| eine Strategie-Karte Optionen hat, die die App nicht zeichnet | erscheint ein Befund, aber keine Reparatur (automatische Dashboards lassen sich nicht bearbeiten) |

<details>
<summary>Kompatibilität</summary>

| Dashboard | Strategie | Status | Hinweise |
|---|---|---|---|
| Übersicht (HA-2026.x-Startseite) | `home` | ✅ | auch das Standard-Dashboard `lovelace` ohne eigene Konfiguration |
| Bereiche | `areas` | ✅ | |
| Karte | `map` | ✅ | |
| Unbenutzte Entitäten / Originalzustände | `original-states` | ✅ | |
| [simon42 Dashboard Strategy](https://github.com/TheRealSimon42/simon42-dashboard-strategy) | `custom:simon42-dashboard` | ✅ | Zusammenfassung, Licht-, Rollo- und Klima-Gruppenkarten nativ |
| [Grafit](https://github.com/dnlbbrg/grafit-cards) | `custom:grafit` | ✅ | Raum-, Glance-, Home-, Spalten-, Medien- und Tastenkarten nativ mit Live-Updates; Tasten anordnen, Sheets und Wandmodus gibt es nicht |
| Automatische Abschnitte | `common-controls`, `device`, `entities` | ✅ | Abschnitts- und Ansichts-Strategien in normalen Dashboards |
| Andere eigene Strategien | `custom:…` | 🟡 meist | läuft, wenn als klassische Skript-Ressource geladen; ES-Modul-Ressourcen noch nicht |

Bitte Strategien, die nicht laufen, [melden](https://github.com/chochb/HA-Panel-Integration/issues/new).

</details>

<details>
<summary>So funktioniert es</summary>

- Die Integration führt den **eigenen Strategie-Code** des Dashboards in einer eingebetteten JavaScript-Engine aus
  ([QuickJS](https://pypi.org/project/quickjs-ng/), oder V8 über [mini-racer](https://pypi.org/project/mini-racer/) auf
  glibc-Systemen), mit den Rechten des HA-Benutzers des Displays. Nichts wird nachgebaut oder geraten: das Ergebnis ist
  dasselbe wie im Browser.
- Das Ergebnis wird zwischengespeichert und nach Registry- oder Dashboard-Änderungen sowie alle 15 Minuten neu berechnet.
- Eigene Karten einer Strategie werden nativ gezeichnet, wo HA Panel sie kennt; Entitäten, Kacheln, Überschriften und
  Texte kommen aus dem Code der Karte, die App setzt die Live-Zustände ein.
- Grafit-Karten, die von Hand in ein normales Dashboard gesetzt sind (Raum, Home, Glance, Medien, Taste, Kameras), werden
  genauso berechnet (ab Integration 3.1.3b2 und App 3.3.4b3); der Rest eines solchen Dashboards bleibt wie gespeichert.
- Vorgeladene Seiten: *Automatisch* (2, 4 oder 6 je nach Gerätespeicher) oder 0–16. Eine Seite kostet etwa 5 MB;
  ab 60 % App-Speicher wird nicht mehr vorgebaut.

</details>

<details>
<summary>Voraussetzungen</summary>

- Integration 2.0 / App 2.35 oder neuer.
- `quickjs-ng` und `mini-racer` sind Abhängigkeiten der Integration; Home Assistant installiert sie (x86-64, ARM64).
  Zur Laufzeit wird nichts geladen. Die erste Berechnung eines großen Dashboards dauert einige Sekunden, spätere kommen aus dem Zwischenspeicher.

</details>
