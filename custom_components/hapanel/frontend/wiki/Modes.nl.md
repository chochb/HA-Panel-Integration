# Modi

Een modus is een **set instellingen** die je met één tik omschakelt, zoals Focus op de iPhone: *Do not disturb* zet meldingen en het aanraakgeluid stil en pauzeert spraak, *Sleep* maakt het display donker en stil. Een modus bewaart alleen wat **afwijkt van Standaard**; terug naar Standaard herstelt alles.

Standaardmodi: **Do not disturb**, **Focus** en **Sleep** (namen aanpasbaar). Je kunt ze wijzigen, verwijderen en eigen modi toevoegen. Naam, pictogram, kleur en schema gelden voor alle displays; **wat een modus wijzigt en het omschakelen gelden per display**.

## Modus bewerken

![Paginatitel met de moduspil](../images/wiki/modes-pills.png)

1. Open **HA Panel** in de zijbalk en kies een display.
2. Open de sectie **Modi** en tik op een modus in de lijst, of op **＋ Nieuwe modus**. De **moduspil** naast de paginatitel (pictogram en naam, eerst *Standaard*) doet hetzelfde vanuit elke sectie.
3. Alle gebieden tonen nu **de instellingen van deze modus**. Een banner bovenaan noemt de modus.
4. Wijzig een waarde: die geldt **alleen in deze modus** (● markeert een afwijking, ↺ zet terug naar Standaard).
5. **Klaar** in de banner (of *Standaard* kiezen) verlaat de modus.

Een modus kiezen in de pil zet hem **niet** aan; je ziet alleen zijn instellingen.

![Instellingen van de modus Sleep](../images/wiki/modes-layer.jpg)

| Rij toont | Betekenis |
|---|---|
| ● en ↺ | de modus zet een eigen waarde |
| *zoals Standaard* | de modus laat deze instelling met rust |
| *alle modi* | geen modus kan dit wijzigen; een wijziging geldt overal |

**Overzicht** bevat naam, pictogram, kleur, schema, *Modus verwijderen* en een lijst van alle afwijkingen. Elke afwijking geldt alleen voor het gekozen display. Een modus zet je over naar andere displays met de kopieerknop in de banner (één modus) of in de kaart *Modi* (meerdere modi). Nieuwe displays starten met de standaardwaarden van de modus.

<a id="more"></a>

Modusinstellingen zonder eigen rij in dit gebied (bijv. *Meldingen stil*, of de schermbeveiliging zolang die in Standaard uit staat) staan in de kaart **Meer instellingen van de modus**.

## Wat een modus kan wijzigen

| Gebied | Instellingen |
|---|---|
| Scherm | helderheid, automatische helderheid, automatisch uit en tijd, wekken bij aanraking/nadering, startpagina |
| Schermbeveiliging | aan/uit, inhoud, tijd, helderheid, fotowissel, weereffecten |
| Meldingen | actie, stil, live-badges, live-badges in de schermbeveiliging |
| Geluid en spraak | aanraakgeluid, spraakassistent, activeringswoord, toon bij activeringswoord, spraak gepauzeerd, geluid bij einde timer |
| Uiterlijk | licht/donker, thema, titelbalk, dashboard |
| Aanwezigheid | wat het scherm doet als iemand komt of gaat |

> [!NOTE]
> **Spraak gepauzeerd** in plaats van *spraakassistent uit*: het display luistert niet naar het activeringswoord, speelt geen toon en toont geen gloeirand. Satelliet, assistenten en ESPHome-apparaat blijven bestaan, bij hervatten start geen installatie. Aankondigingen en timers werken door. *Do not disturb* en *Sleep* gebruiken dit automatisch vanaf integratie 3.2.4 (app 3.4.4).

> [!NOTE]
> **Timers gaan in elke modus af**, zoals een wekker: vanaf integratie 3.2.8 (app 3.4.7) laat een afgelopen timer ook bij stille meldingen (*Do not disturb*, *Sleep*) geluid horen, wekt het display en toont zijn melding, zolang het display een *Geluid bij einde timer* heeft. Moet een modus stil blijven, zet dan in die modus **Geluid bij einde timer** op *Uit* (gebied *Timers en live-activiteiten*, kaart *Timer*). Staat het geluid voor het display uit, dan verandert er niets: een stil display blijft stil.

Knoppen en gebaren zijn in elke modus gelijk.

## Modus omschakelen

- **Overzicht › Huidig**: selectie *Modus*, optioneel *Voor een tijd* (1, 3 of 8 uur, daarna terug naar Standaard).
- **Op het display**: Instellingen › Scherm › Modus, of een knop/gebaar met *Modus*.
- **Entiteit**: selectie *Modus* van het display, bijv. in een dashboard.
- **Automatisering**: actie `hapanel.set_mode` (displays of ruimtes, optioneel duur of einde).
- **Schema**: geef de modus een schema-helper (Instellingen › Apparaten & diensten › Helpers › Schema) en kies de displays. Begint een blok, dan gaat de modus aan; eindigt het, dan terug naar Standaard.

```yaml
action: hapanel.set_mode
data:
  area_id: slaapkamer
  mode: Sleep          # naam of id van de modus, "Standard" schakelt terug
  duration: "08:00:00" # optioneel; of until: "2026-12-14 07:00:00"
```

> [!TIP]
> Onder **Live-badges › In de schermbeveiliging** kan het pictogram van de actieve modus links in de badgebalk van de schermbeveiliging staan (*Modus-pictogram*, standaard uit).
