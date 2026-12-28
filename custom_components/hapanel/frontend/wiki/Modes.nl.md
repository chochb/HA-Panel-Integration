# Modi

Een modus is een **set instellingen** die je met één tik omschakelt, zoals Focus op iOS: *Niet storen* dempt meldingen en aanraakgeluid en pauzeert spraak, *Slapen* maakt het display donker en stil. Een modus bewaart alleen wat **afwijkt van Standaard**; terug naar Standaard herstelt alles.

![Paginatitel met de moduspil](../images/wiki/modes-pills.nl.jpg)

## Instellen

![Gebied Modi in HA Panel](../images/wiki/modes-setup.nl.jpg)

1. **HA Panel** › display › gebied **Modi**.
2. **Actieve modus**: een modus meteen inschakelen (meer manieren hieronder).
3. **Modi**: op een modus tikken of **＋ Nieuwe modus** om hem te bewerken. Alle gebieden tonen dan de instellingen van die modus; een gewijzigde waarde geldt **alleen in deze modus** (● markeert een afwijking, ↺ zet terug naar Standaard). **Klaar** in de banner verlaat hem.
4. Optioneel: de modus een **schema** geven (zijn overzicht), dan schakelt hij vanzelf.

De **moduspil** naast de paginatitel opent de instellingen van een modus vanuit elk gebied; hij schakelt hem niet in.

Naam, pictogram, kleur en schema gelden voor alle displays; wat een modus verandert en het schakelen gelden per display. De kopieerknop in de banner zet een modus over naar andere displays.

## Typische situaties

| Ik wil … | Instelling |
|---|---|
| 's nachts donker en stil | *Slapen* met schema, bijv. 22:00–07:00 |
| geen banners tijdens een film | *Niet storen* voor 3 uur (*Overzicht › Huidig › Voor een tijd*) |
| het slaapkamerdisplay donker als ik naar bed ga | automatisering met `hapanel.set_mode` (voorbeeld onder) |
| dat een timer stil blijft in *Slapen* | in *Slapen*: **Rinkelt op** *Nergens* (kaart *Timer · Rinkelen*) |
| de actieve modus zien op de schermbeveiliging | *Timers en live-activiteiten* › *In de schermbeveiliging* › **Modus-pictogram** |

## Modus wisselen

- **Overzicht › Huidig**: *Modus*, optioneel *Voor een tijd* (1, 3 of 8 uur, daarna terug naar Standaard).
- **Op het display**: instellingenpagina › Scherm › Modus, of een knop/gebaar met *Modus*.
- **Entiteit**: selectie *Modus* van het display, bijv. in een dashboard.
- **Schema**: een schema-helper op de modus; begint een blok, dan gaat de modus aan, aan het einde terug naar Standaard.
- **Automatisering**:

```yaml
action: hapanel.set_mode
data:
  area_id: slaapkamer
  mode: Slapen          # naam of id van de modus, "Standard" schakelt terug
  duration: "08:00:00" # optioneel; of until: "2026-12-14 07:00:00"
```

## In detail

<a id="more"></a>
<details>
<summary>Wat de regels tonen, „Meer instellingen van de modus”</summary>

![Instellingen van de modus Slapen](../images/wiki/modes-layer.nl.jpg)

| Regel toont | Betekenis |
|---|---|
| ● en ↺ | de modus zet een eigen waarde |
| *Standaard: …* zonder ● | de modus kan deze instelling wijzigen, maar gebruikt de getoonde standaardwaarde |
| niets onder de naam | geen modus kan dit veranderen; een wijziging geldt overal |

Het **overzicht** van de modus bevat naam, pictogram, kleur, schema, *Modus verwijderen* en een lijst van alle afwijkingen. Modusinstellingen zonder eigen regel in een gebied (bijv. *Meldingen gedempt*, of die van de schermbeveiliging zolang die in Standaard uit staat) staan in de kaart **Meer instellingen van de modus**.

</details>

<details>
<summary>Wat een modus kan veranderen</summary>

| Gebied | Instellingen |
|---|---|
| Scherm | helderheid, automatische helderheid, automatisch uit en tijd, wekken bij aanraking/nadering, startweergave |
| Schermbeveiliging | aan/uit, inhoud, tijd, helderheid, afbeeldingswissel, weereffecten |
| Meldingen | actie, dempen, live-badges, live-badges op de schermbeveiliging |
| Geluid en spraak | aanraakgeluid, spraakassistent, wekwoord, wekwoordgeluid, toon na het spreken, spraak gepauzeerd, rinkelt op, beltoon, belduur, belvolume (timers) |
| Uiterlijk | licht/donker, thema, titelbalk, dashboard |
| Aanwezigheid | wat het scherm doet als iemand komt of gaat |

Knoppen en gebaren zijn in elke modus hetzelfde.

**Spraak gepauzeerd** in plaats van *spraakassistent uit*: het display luistert niet, speelt geen geluid en toont geen gloed, maar satelliet en ESPHome-apparaat blijven bestaan, hervatten vraagt geen instelling. Aankondigingen en timers werken door. *Niet storen* en *Slapen* gebruiken dit.

**Timers rinkelen in elke modus**, zoals een wekker: een afgelopen timer klinkt en wekt het display ook bij gedempte meldingen, zoals ingesteld bij *Rinkelt op*. Standaard veranderen *Niet storen* en *Slapen* daar niets aan. In de kaart *Timer · Rinkelen* kan een modus **Rinkelt op** (*Nergens*: display en luidspreker stil, de melding verschijnt toch; *Display*: de luidspreker blijft stil; *Luidspreker*; *Beide*), **Beltoon**, **Belduur** en **Belvolume** anders instellen, bijv. *Slapen*: zachter en kort. In een modus zien deze rijen eruit als in *Standard*, met ● en ↺. Eindigt de modus, dan geldt weer *Standard*.

</details>
