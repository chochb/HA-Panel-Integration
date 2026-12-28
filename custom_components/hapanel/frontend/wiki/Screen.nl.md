# Schermbesturing

Het display gaat zelf van **Dashboard** naar **Schermbeveiliging** naar **Uit** en wordt wakker bij aanraking, nadering of meldingen.

![Schermtoestanden](../images/wiki/screen-states.nl.svg)

## Instellen

![Gebied Scherm in HA Panel](../images/wiki/screen-setup.nl.jpg)

1. **HA Panel** in de HA-zijbalk › display kiezen › gebied **Scherm**.
2. **Timing**: het scherm na een tijd **automatisch uitschakelen** (optioneel).
3. **Wekken**: kiezen wat aanraking, nadering en meldingen doen.
4. **Aanwezigheid** (optioneel): reageren op mensen in de kamer, zie [Aanwezigheid](Presence.md).
5. **Helderheid**: vast of volgens de lichtsensor.

De schermbeveiliging heeft een eigen gebied, zie [Schermbeveiliging](Screensaver.md). **Systeem › Geschiedenis** toont wat het scherm aan- of uitzette en waarom.

## Typische situaties

| Ik wil … | Instelling |
|---|---|
| dat het scherm donker wordt als niemand het gebruikt | *Timing* › **Automatisch uitschakelen** |
| de schermbeveiliging als iemand langsloopt | *Wekken* › **Nadering** = Schermbeveiliging |
| het dashboard als de deurbel gaat | automatisering: `light.turn_on` op `light.<display>_screen` |
| het scherm uit als de kamer leeg is | *Aanwezigheid* of automatisering `light.turn_off` |
| 's nachts geen zwart scherm, alleen de schermbeveiliging | *Automatisch uitschakelen* uit, schermbeveiliging aan |

<!-- help:timing -->
<a id="timing"></a>

## Timing

![Timing](../images/wiki/help/timeline.nl.svg)

In rust doorloopt het display deze fases. Aanraking, nadering of meldingen starten de tijd opnieuw volgens *Wekken*.

*Automatisch uitschakelen* zet het scherm uit na *Tijd tot scherm uit*; met schermbeveiliging telt de tijd vanaf haar start. Automatiseringen kunnen altijd ingrijpen: lamp *Scherm* uit = scherm uit, aan = dashboard; schakelaar *Schermbeveiliging* aan = schermbeveiliging starten en vasthouden.

<!-- /help:timing -->

<!-- help:wake -->
<a id="wake"></a>

## Wekken

![Wekken](../images/wiki/help/wake.nl.svg)

Wat een donker scherm wekt of de schermbeveiliging beëindigt. De wektik activeert niets; vegen werkt meteen.

*Nadering* en *Melding*: **Schermbeveiliging** wekt een donker scherm naar de schermbeveiliging en laat een lopende schermbeveiliging met rust, **Dashboard** beëindigt ook de schermbeveiliging. Belangrijke meldingen tonen altijd het dashboard, meldingen met lage prioriteit wekken nooit.

<!-- /help:wake -->

<!-- help:brightness -->
<a id="brightness"></a>

## Helderheid

![Helderheid](../images/wiki/help/lux.nl.svg)

Automatische helderheid volgt de lichtsensor: minimum onder de donkerdrempel, vol boven de lichtdrempel, geleidelijk daartussen. Zonder blijft de helderheid vast; verander haar met de lamp *Scherm* in Home Assistant of op het display.

<!-- /help:brightness -->

<!-- help:presence -->
<a id="presence"></a>

## Aanwezigheid

![Aanwezigheid](../images/wiki/help/presencescreen.nl.svg)

Als niemand er is: niets, schermbeveiliging of scherm uit. Zolang iemand er is: *Schermbeveiliging* = het scherm gaat niet uit, *Dashboard* = geen schermbeveiliging en niet uit. Aanraking en automatiseringen blijven werken.

<!-- /help:presence -->

## In detail

<details>
<summary>Entiteiten voor automatiseringen</summary>

| Entiteit | Toestand | Aanzetten | Uitzetten |
|---|---|---|---|
| Lamp *Scherm* (`light.<display>_screen`) | aan = dashboard of schermbeveiliging zichtbaar; helderheid = dashboardhelderheid | vanuit uit: dashboard; een lopende schermbeveiliging blijft | scherm uit |
| Schakelaar *Schermbeveiliging* (`switch.<display>_screensaver`) | aan = schermbeveiliging zichtbaar | toont de schermbeveiliging nu en **houdt** haar vast | dashboard |

**Vasthouden**: zolang HA de schermbeveiliging heeft aangezet, gaat het scherm niet vanzelf uit. Een aanraking toont het dashboard, na *Tijd tot schermbeveiliging* komt de schermbeveiliging terug. Het vasthouden stopt als HA de schakelaar of de lamp uitzet.

Attributen: `bildschirmschoner` (lamp: schermbeveiliging zichtbaar), `gehalten` (schakelaar: vastgehouden), `ausloeser` (oorzaak van de laatste wijziging: `touch`, `proximity`, `notification`, `ha`, `timer`, `app`).

```yaml
# Badkamer: schermbeveiliging zolang iemand er is, uit als de kamer leeg is
triggers:
  - trigger: state
    entity_id: binary_sensor.bathroom_occupancy
actions:
  - if: "{{ trigger.to_state.state == 'on' }}"
    then:
      - action: switch.turn_on
        target: { entity_id: switch.bathroom_shelly_wall_display_x2i_screensaver }
    else:
      - action: light.turn_off
        target: { entity_id: light.bathroom_shelly_wall_display_x2i_screen }
```

</details>

<details>
<summary>Regels</summary>

| Gebeurtenis | Effect |
|---|---|
| geen aanraking gedurende *Tijd tot schermbeveiliging* | dashboard → schermbeveiliging (als die aan staat) |
| geen aanraking gedurende *Tijd tot scherm uit* | → uit (alleen met *Automatisch uitschakelen*) |
| aanraking | dashboard (vanuit uit alleen met *Aanraking* aan) |
| nadering / melding | wekt naar het gekozen doel; verhoogt de toestand alleen, verlaagt nooit |
| belangrijke melding (`importance`/`priority` high of max) | altijd dashboard; low/min wekken nooit |

</details>

<details>
<summary>Android-tablets: scherm echt uitschakelen</summary>

Shelly-displays en de NSPanel Pro schakelen het scherm zelf uit. Andere tablets verduisteren het scherm alleen, totdat je het één keer op de tablet toestaat:

1. **HA Panel-instellingen › Systeem › Onderhoud en geavanceerd › Scherm echt uitschakelen** → Android-dialoog bevestigen (*Scherm vergrendelen*, zonder adb of root).
2. **Batterijoptimalisatie** op dezelfde plek → *Onbeperkt*, zodat de verbinding blijft als het scherm uit is.

Wekken werkt daarna met de aan/uit-knop, Home Assistant en de nabijheidssensor als die er is. Bewegingsdetectie met de camera pauzeert zolang het scherm uit is.

</details>
