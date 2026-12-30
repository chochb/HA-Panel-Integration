# Anwesenheit

Ein Display kann wissen, ob jemand im Raum ist, und dann **Live-Aktivitäten und Badges nur zeigen, wenn jemand da ist**.

![Ablauf Anwesenheit](../images/wiki/presence-flow.de.svg)

## Einrichten

![Bereich Anwesenheit in HA Panel](../images/wiki/presence-setup.de.jpg)

1. **HA Panel** › Display › Bereich **Hardware und Anwesenheit**, Karte *Anwesenheit*: einschalten.
2. Unter **Melder** Präsenz- oder Bewegungsmelder, Personen, Geräte oder einen ganzen Bereich wählen.
3. **Abwesend nach** einstellen (Standard 5 min; Bewegungsmelder fallen oft kurz ab).
4. Optional: unter **Bildschirm › Aufwecken und wach halten** festlegen, was der Bildschirm tut, wenn jemand kommt oder geht.

> [!TIP]
> Automationen können Live-Aktivitäten einfach an **alle** Displays senden. Jedes Display entscheidet selbst, ob es sie zeigt.

## Typische Fälle

| Wenn … | dann … |
|---|---|
| niemand im Raum ist | laufen Live-Aktivitäten unsichtbar weiter |
| jemand hereinkommt | erscheinen sie sofort (Leiste, Badge, Schoner) |
| *Abwesend nach* lang niemand da ist | Schoner oder Bildschirm aus (*Bei Abwesenheit*) |
| jemand da ist | bleibt der Bildschirm an (*Solange jemand da ist*: Schoner oder Dashboard) |

## Im Detail

<!-- help:sensors -->
<details><summary>Anwesenheit</summary>
<a id="sensors"></a>

![Anwesenheit](../images/wiki/help/presence.de.svg)

Jemand ist da, sobald einer der gewählten Melder anschlägt: Bewegungs-, Präsenz- oder Belegungsmelder (an) oder eine Person (zuhause). Bereiche, Etagen, Geräte und Labels zählen mit allen passenden Meldern; einzelne lassen sich abwählen.

Niemand mehr da heißt: alle Melder aus, und zwar länger als „Abwesend nach“. Bewegungsmelder fallen oft kurz ab, darum die Wartezeit.

Was dann passiert, zeigt die Liste *Was Anwesenheit steuert* in derselben Karte: Bildschirm, Live-Aktivitäten und Badges, Timer-Ansagen, Bildschirmschoner. **Ändern** führt in den Bereich, in dem es eingestellt wird.

</details>
<!-- /help:sensors -->

<details>
<summary>Alle Einstellungen</summary>

| Wo (Seitenleiste *HA Panel* › Display) | Einstellung | Bedeutung |
|---|---|---|
| **Anwesenheit** | an/aus | Schalter im Kartenkopf |
| | Melder | die Zielauswahl von Home Assistant: Entitäten (Präsenz-/Bewegungs-/Belegungs-`binary_sensor`, `person`, `device_tracker`, `input_boolean`, `switch`, `zone`), Geräte, Bereiche, Etagen oder Labels. Geräte, Bereiche, Etagen und Labels zählen mit ihren Präsenz-, Belegungs- und Bewegungsmeldern (und dort zugeordneten Personen; Netzwerk-Tracker und Helfer im Bereich zählen nicht). **Ziel ausnehmen** nimmt einzelne Melder wieder heraus. Jemand ist da, wenn einer davon `on` / `home` / `occupied` / `detected` / über 0 ist |
| | Abwesend nach | wie lange niemand erkannt sein muss (Standard 5 min) |
| **Live-Aktivitäten und Badges** | Live-Aktivitäten und Badges nur bei Anwesenheit | an (Standard): ohne Anwesenheit laufen Live-Aktivitäten unsichtbar weiter und erscheinen, sobald jemand da ist |
| *Bildschirm* › **Aufwecken und wach halten** | Bei Abwesenheit | nichts (Standard) / Schoner / Bildschirm aus (nach *Abwesend nach*) |
| | Solange jemand da ist | nichts (Standard) / Schoner / Dashboard: weckt den Bildschirm und hält ihn dort, solange jemand da ist |

</details>

<details>
<summary>Regeln</summary>

- Bis ein Melder meldet, gilt das Display als *anwesend* (nichts wird versteckt).
- Wird der Bildschirm von Hand eingeschaltet (Berührung, HA), gilt die Anwesenheitssperre nicht, bis der Bildschirm wieder aus ist.
- Bildschirmaktionen nutzen die normale [Bildschirmsteuerung](Screen.md); bei Displays ohne Hintergrundbeleuchtungs-Steuerung wird der Schoner direkt beendet.

</details>
