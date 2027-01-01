# Modi

Een modus is een **set instellingen** die je met één tik omschakelt, zoals Focus op iOS: *Niet storen* dempt meldingen en aanraakgeluid en pauzeert spraak, *Slapen* maakt het display donker en stil. Een modus bewaart alleen wat **afwijkt van Standaard**; terug naar Standaard herstelt alles.

![Modus en gebruiker op het display](../images/wiki/a/a-modes.webp)

1. De cirkel toont de modus (gekleurde ring met klein symbool) en de gebruiker (afbeelding in het midden), hier in de schermbeveiliging als vak van de indeling.
2. Tikken opent *Modus en gebruiker*: direct een modus of gebruiker kiezen.

## Instellen

![Gebied Gebruikers en modi in HA Panel](../images/wiki/modes-setup.nl.jpg)

1. **HA Panel** › display › **Gebruikers en modi** (onder *Functies*), kaarten *Huidig*, *Modi* en *Omschakelen*. *Huidig* staat ook in het *Overzicht*.
2. **Huidig**: de actieve modus meteen wisselen, optioneel *Terug naar Standard* over 1, 3 of 8 uur (meer manieren hieronder).
3. **Modi**: **Bewerken** bij een modus, of **＋ Nieuwe modus**. Het venster toont *Algemeen* (naam, pictogram, kleur), *Automatisch inschakelen* (schema) en *Anders dan Standard*: alles wat de modus op dit display anders instelt (↺ = zoals Standard). De instellingen zijn per gebied gegroepeerd; elke groep toont *x van y anders dan Standard* en klapt open. Aanvinken neemt een instelling op in de modus, uitvinken haalt hem eruit.
4. Optioneel: **In de onderdelen bewerken** toont alle gebieden met de waarden van deze modus; een gewijzigde waarde geldt **alleen in deze modus** (● markeert een afwijking). **Klaar** in de balk verlaat hem.

Het **wisselsymbool** in de kopregel (links van het wikiboek) brengt je daar vanuit elk onderdeel: kies een modus of gebruiker om de waarden te zien en te wijzigen. Het schakelt niets in.

Naam, pictogram, kleur en schema gelden voor alle displays; wat een modus verandert en het schakelen gelden per display. De kopieerknop in het venster van de modus zet hem over naar andere displays.

## Typische situaties

| Ik wil … | Instelling |
|---|---|
| 's nachts donker en stil | *Slapen* met schema, bijv. 22:00–07:00 |
| geen banners tijdens een film | *Niet storen* voor 3 uur (*Overzicht › Huidig › Terug naar Standard*) |
| het slaapkamerdisplay donker als ik naar bed ga | automatisering met `hapanel.set_mode` (voorbeeld onder) |
| dat een timer stil blijft in *Slapen* | in *Slapen*: **Rinkelt op** *Nergens* (kaart *Timer · Rinkelen*) |
| de actieve modus zien op de schermbeveiliging | *Schermbeveiliging* › *Inhoud* › *Live-activiteiten* › **Modus-pictogram** |

## In detail

<details><summary>Modus wisselen</summary>
<a id="switch"></a>

- **Gebruikers en modi › Huidig** (ook *Overzicht*): *Actieve modus*, optioneel *Terug naar Standard* over 1, 3 of 8 uur.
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

</details>

<details><summary>Gebruikers</summary>
<a id="users"></a>

Een **gebruiker** is net als een modus een laag boven *Standaard*, maar voor een persoon: eigen dashboard, thema, foto's van de schermbeveiliging, afspelen, agenda's en takenlijsten in de schermbeveiliging, spraakpijplijn en geluiden. **Voorrang: Standaard < Gebruiker < Modus**, een modus wint dus (bijv. *Slapen* blijft donker). **Geen gebruiker** is de standaard: dan gelden de instellingen van het display. Een gast maak je zo nodig aan als eigen gebruiker.

![Kaarten Gebruiker, Op het display en Omschakelen](../images/wiki/users-setup.nl.jpg)

1. **Gebruikers en modi** › kaart **Gebruiker**: **Personen uit Home Assistant** neemt foto en naam van de personen over, **＋ Nieuwe gebruiker** maakt er een zonder persoon. **Bewerken** opent het venster zoals bij een modus. *Algemeen › Afbeelding*: standaard de afbeelding van de persoon uit Home Assistant, anders **Eigen** (uploaden) of alleen **Pictogram**. *Gebruiker beëindigen*: *Nooit*, *Na de schermbeveiliging* (de schermbeveiliging toont nog foto’s en afspraken van de gebruiker, bij het ontwaken is geen gebruiker meer actief) of *Als niemand er is* (vereist aanwezigheid in *Hardware en aanwezigheid*).
2. **Op het display** (kaart): Tabbladen **Dashboard**, **Schermbeveiliging** en **Muziek-schermbeveiliging**, elk met *Tonen*, *Tonen als* **Cirkel** (gebruikersfoto met ring in de kleur van de modus en klein modussymbool) of **Badge** (staat vooraan in de badgebalk zoals een live-badge, zonder eigen positie), *Toont* (*Modus*, *Gebruiker* of *Beide*; het symbool verschijnt alleen als een modus of gebruiker gekozen is), *Ook zonder modus en gebruiker* (toont het altijd), *Positie* (raster van 9; in de muziek-schermbeveiliging zonder het midden, daar staat de cover), *Plaatsing* (*Op de rand*/*In het beeld*), *Grootte* en *Tikken* (*Keuze*: lijst van modi en gebruikers, *Doorschakelen*, *Niets*). In de schermbeveiliging is de cirkel bij *In het beeld* een vak van de indeling (bedekt niets), bij *Op de rand* staat hij dicht bij de schermrand en blijft het vak leeg. In de muziek-schermbeveiliging (weergave *‘Nu speelt’*, standaard uit) maken klok, weer, cover en live-badges plaats voor de cirkel. Bij *Badge* vallen *Positie*, *Plaatsing* en *Grootte* weg. In het gebied Schermbeveiliging tonen de regels *Inhoud › Modus en gebruiker* en *Afspelen › Grote weergave › Modus en gebruiker* alleen de stand; *Wijzigen* opent hier het juiste tabblad. **Overnemen naar** kopieert de instellingen van het open tabblad naar een ander tabblad of naar *Beide*; is de gekopieerde positie het midden, dan houdt de muziek-schermbeveiliging haar eigen positie. Vereist app 3.4.10b1 of nieuwer (oudere apps gebruiken overal *Tonen als*, *Toont* en *Ook zonder modus en gebruiker* van het tabblad *Dashboard*).
3. **Omschakelen** (kaart met alle manieren): kaart *Huidig* › *Gebruiker* (ook *Overzicht › Huidig › Actieve gebruiker*), entiteit *Gebruiker* van het display, actie `hapanel.set_person` (`person`: naam of ID, `none` = geen gebruiker), op het display via het symbool of een toets/gebaar „Gebruiker wisselen”.

Naar een gebruiker met **meer rechten** (toegang tot instellingen) alleen met de pincode van de instellingen.

In een modus of gebruiker tonen de onderdelen alle regels zoals gewoonlijk; wat hij niet kan wijzigen is **vergrendeld** (vaag, met 🔒 na de naam; de tooltip zegt *Geldt in elke modus, aan te passen in Standard.* of *Geldt voor alle gebruikers, aan te passen in Standard.*). De kaart *Meer instellingen* noemt waarden die de modus of gebruiker wijzigt en die op de pagina geen regel hebben. In het venster van een modus is steeds één sectie open. In de schermbeveiliging zien *Klok*, *Afspelen* en *Afspraken & taken* eruit als in Standaard; *Bewerken* opent hetzelfde venster met klokstijl, spelers, agenda's en lijsten van de modus of gebruiker, de rest is daar vergrendeld. Wijzig je in *Standaard* een regel die een modus of gebruiker zet, dan geldt de wijziging meteen en blijft ze daarna als Standaard; een opmerking onder de regel zegt wat de actieve modus of gebruiker zet.

</details>

<a id="more"></a>
<details>
<summary>Wat de regels tonen</summary>

![Instellingen van de modus Slapen](../images/wiki/modes-layer.nl.jpg)

1. **Balk**: je bewerkt deze modus; **Klaar** verlaat hem.
2. **●** en *Standaard: …*: de modus zet hier een eigen waarde.
3. **🔒** bij een gebied of regel: geen modus verandert dat.

| Regel toont | Betekenis |
|---|---|
| ● en *Standaard: …* | de modus zet een eigen waarde; eronder de standaardwaarde |
| niets onder de naam | geen modus kan dit veranderen; een wijziging geldt overal |

Modusinstellingen zonder eigen regel in een gebied (bijv. *Meldingen gedempt*, of die van de schermbeveiliging zolang die in Standard uit staat) stel je in het venster van de modus in onder *Anders dan Standard* (aanvinken).

</details>

<details>
<summary>Wat een modus kan veranderen</summary>

| Gebied | Instellingen |
|---|---|
| Dashboard en uiterlijk | dashboard, titelbalk, zoom, thema, licht/donker, terugknop, groter tikvlak |
| Scherm | schermbeveiliging na, scherm uit, wekken bij aanraking/nadering/melding, aanwezigheid, na het wekken, vaste/automatische helderheid, helderheid, helderheid in de schermbeveiliging |
| Schermbeveiliging | aan/uit, achtergrond, bewegend weer, fotobron, afbeeldingswissel, dashboardpagina, klok, speler |
| Timer | melding/lichtrand aan het eind, rinkelt op, beltoon, belduur, belvolume, alleen rinkelen als er iemand is |
| Live-activiteiten en badges | live aan/uit, tonen als, alleen als er iemand is, meldingen gedempt |
| Spraakassistent | gepauzeerd, wekwoord en tweede wekwoord, gevoeligheid, tonen, visuele hint, uitvoer op luidspreker en volume |
| Thermostaat | werking (schema, comfort, eco …), comforttemperatuur |
| Systeem | toegang tot instellingen |

Knoppen en gebaren zijn in elke modus hetzelfde.

**Spraak gepauzeerd** in plaats van *spraakassistent uit*: het display luistert niet, speelt geen geluid en toont geen gloed, maar satelliet en ESPHome-apparaat blijven bestaan, hervatten vraagt geen instelling. Aankondigingen en timers werken door. *Niet storen* en *Slapen* gebruiken dit.

**Timers rinkelen in elke modus**, zoals een wekker: een afgelopen timer klinkt en wekt het display ook bij gedempte meldingen, zoals ingesteld bij *Rinkelt op*. Standaard veranderen *Niet storen* en *Slapen* daar niets aan. In de kaart *Timer · Rinkelen* kan een modus **Rinkelt op** (*Nergens*: display en luidspreker stil, de melding verschijnt toch; *Display*: de luidspreker blijft stil; *Luidspreker*; *Beide*), **Beltoon**, **Belduur** en **Belvolume** anders instellen, bijv. *Slapen*: zachter en kort. In een modus zien deze rijen eruit als in *Standard*, met ● en ↺. Eindigt de modus, dan geldt weer *Standard*.

</details>
