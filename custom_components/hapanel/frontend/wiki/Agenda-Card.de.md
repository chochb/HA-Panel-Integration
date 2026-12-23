# Karte Termine & To-dos

`custom:hapanel-agenda-card` zeigt Termine und To-dos **nur, solange sie wichtig sind**: Jeder Eintrag erscheint eine einstellbare Zeit vor Beginn (bzw. Fälligkeit) und verschwindet eine einstellbare Zeit nach dem Ende. Steht nichts an, blendet sich die Karte aus. Sie läuft im Browser (die Integration lädt sie ab 3.2.2b4 auf jeder Home-Assistant-Seite) und nativ auf den Displays (ab App 3.4.2b5).

## Karte hinzufügen

1. Dashboard bearbeiten › **Karte hinzufügen** › nach **HA Panel: Termine & To-dos** suchen.
2. Einen oder mehrere **Kalender** und/oder **To-do-Listen** wählen.
3. **Anzeigen ab** (vor Beginn / Fälligkeit) und **Anzeigen bis** (nach Ende / Fälligkeit) einstellen.

```yaml
type: custom:hapanel-agenda-card
title: Demnächst
calendars:
  - calendar.familie
  - entity: calendar.muell
    color: "#8bc34a"
todos:
  - todo.haushalt
show_before: { hours: 2 }     # ab 2 Std. vor Beginn
show_after: { minutes: 30 }   # bis 30 Min. nach Ende
```

## Optionen

| Option | Standard | Bedeutung |
|---|---|---|
| `calendars` | – | Kalender-Entitäten, als Text oder `{entity, color}` |
| `todos` | – | To-do-Listen |
| `show_before` | `60` (Min.) | Wie lange vor Beginn (Termin) bzw. Fälligkeit (To-do) der Eintrag erscheint |
| `show_after` | `0` | Wie lange nach Ende (Termin) bzw. Fälligkeit (To-do) er bleibt |
| `until` | `end` | `start`: `show_after` ab Beginn des Termins statt ab Ende rechnen |
| `todo_without_due` | `hide` | `show`: To-dos ohne Fälligkeit immer zeigen |
| `keep_overdue` | `true` | Unerledigte To-dos bleiben (als *Überfällig*), bis sie erledigt sind |
| `show_description` | `false` | Die ersten zwei Zeilen der Beschreibung zeigen |
| `hide_when_empty` | `true` | `false`: *Nichts anstehend* zeigen statt die Karte auszublenden |
| `max_items` | `0` | Höchstens so viele Einträge (0 = alle) |
| `days_ahead` | `7` | Wie weit im Voraus Termine geladen werden (1–60 Tage); bei langem Vorlauf erhöhen |

Dauern gehen als Minuten (`90`), `HH:MM` (`01:30`), mit Einheiten (`1d 2h 30m`, auch `t`/`std`) oder als `{days, hours, minutes}` aus dem Editor.

Ein To-do nur mit Datum gilt für den ganzen Tag (00:00 bis 24:00), ganztägige Termine ebenso.

## Je Eintrag: `[anzeige …]` in der Beschreibung

Eine Zeile in der Beschreibung eines Termins oder To-dos überschreibt die Zeiten der Karte für diesen Eintrag (die Zeile selbst wird nicht angezeigt):

| Zeile | Wirkung |
|---|---|
| `[anzeige -1d]` | ab 1 Tag vor Beginn |
| `[anzeige -12h +1h]` | ab 12 Std. vor Beginn bis 1 Std. nach Ende |
| `[anzeige +2h]` | bis 2 Std. nach Ende, Beginn wie an der Karte |
| `[anzeige immer]` | immer zeigen (auch To-do ohne Fälligkeit) |

Englisch geht auch: `[show -1d +2h]`, `[show always]`.

**Beispiel:** Im Müllkalender steht am Freitag ganztägig *Papier*. Mit `[anzeige -6h]` erscheint der Eintrag am Donnerstag um 18:00 und verschwindet Freitag um Mitternacht.

## Bedienung

- Eintrag antippen öffnet den Kalender bzw. die Liste.
- Kästchen eines To-dos antippen hakt es ab; es verschwindet.
- Die Karte aktualisiert sich genau dann, wenn der nächste Eintrag erscheint oder verschwindet, nicht minütlich (keine Last am Display).
