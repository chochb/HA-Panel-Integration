# Schermbesturing

Het display gaat zelf van **Dashboard** naar **Schermbeveiliging** naar **Uit** en wordt wakker bij aanraking, nadering of meldingen.

![Schermtoestanden](../images/wiki/screen-states.nl.svg)

## Instellen

![Gebied Scherm in HA Panel](../images/wiki/screen-setup.nl.jpg)

1. **HA Panel** in de HA-zijbalk › display kiezen › gebied **Scherm**.
2. **Zonder aanraking**: *Schermbeveiliging na* en optioneel *Scherm automatisch uit*.
3. **Wekken en wakker houden**: wat aanraking, nadering, meldingen en aanwezigheid doen, zie [Aanwezigheid](Presence.md).
4. **Helderheid**: automatisch via de lichtsensor of vast.

De schermbeveiliging heeft een eigen gebied, zie [Schermbeveiliging](Screensaver.md). **Systeem › Geschiedenis** toont wat het scherm aan- of uitzette en waarom.

## Typische situaties

| Ik wil … | Instelling |
|---|---|
| dat het scherm donker wordt als niemand het gebruikt | *Zonder aanraking* › **Scherm automatisch uit** |
| de schermbeveiliging als iemand langsloopt | *Wekken en wakker houden* › **Nadering** = Schermbeveiliging |
| het dashboard als de deurbel gaat | automatisering: `light.turn_on` op `light.<display>_screen` |
| het scherm uit als de kamer leeg is | *Wekken en wakker houden* of automatisering `light.turn_off` |
| 's nachts geen zwart scherm, alleen de schermbeveiliging | *Scherm automatisch uit* uit, schermbeveiliging aan |

## In detail

<!-- help:timing -->
<details><summary>Zonder aanraking</summary>
<a id="timing"></a>

![Zonder aanraking](../images/wiki/help/timeline.nl.svg)

Zonder bediening gaat het display van het dashboard naar de schermbeveiliging en daarna uit. De tijdlijn bovenaan de kaart toont de ingestelde tijden.

*Schermbeveiliging na*: wachttijd tot de schermbeveiliging (alleen als die aan staat). *Scherm automatisch uit* schakelt daarna uit; *Uit na* telt vanaf het begin van de schermbeveiliging, zonder schermbeveiliging vanaf de laatste aanraking.

Automatiseringen kunnen altijd ingrijpen: lamp *Scherm* uit = scherm uit, aan = dashboard; schakelaar *Schermbeveiliging* aan = schermbeveiliging starten en vasthouden.

</details>
<!-- /help:timing -->

<!-- help:wake -->
<details><summary>Wekken en wakker houden</summary>
<a id="wake"></a>
<a id="presence"></a>

![Wekken en wakker houden](../images/wiki/help/wake.nl.svg)

![Wekken en wakker houden](../images/wiki/help/presencescreen.nl.svg)

Wat een donker scherm wekt of de schermbeveiliging beëindigt. De wekkende tik doet verder niets; vegen werkt meteen.

*Nadering* en *Melding*: **Schermbeveiliging** wekt een donker scherm naar de schermbeveiliging en laat een lopende schermbeveiliging staan, **Dashboard** beëindigt ook de schermbeveiliging. Belangrijke meldingen tonen altijd het dashboard, onbelangrijke wekken nooit.

Met aanwezigheid (gebied **Hardware en aanwezigheid**): *Zolang er iemand is* = niets, schermbeveiliging (het scherm gaat niet uit) of dashboard (geen schermbeveiliging en niet uit). *Als niemand er is* = niets, schermbeveiliging of scherm uit.

*Na het wekken*: was het scherm langer dan 10 s uit, dan toont het dashboard deze weergave.

</details>
<!-- /help:wake -->

<!-- help:brightness -->
<details><summary>Helderheid</summary>
<a id="brightness"></a>

![Helderheid](../images/wiki/help/lux.nl.svg)

*Automatische helderheid* volgt de lichtsensor: minimaal tot *Minimaal onder*, volledig vanaf *Volledig boven*, traploos daartussen.

Zonder automatiek geldt de schuif *Helderheid* (1–100 %); die stelt de lamp *Scherm* direct in.

*In de schermbeveiliging*: eigen helderheid zolang de schermbeveiliging loopt; 0 = zoals het dashboard.

</details>
<!-- /help:brightness -->

<details>
<summary>Entiteiten voor automatiseringen</summary>

| Entiteit | Toestand | Aanzetten | Uitzetten |
|---|---|---|---|
| Lamp *Scherm* (`light.<display>_screen`) | aan = dashboard of schermbeveiliging zichtbaar; helderheid = dashboardhelderheid | vanuit uit: dashboard; een lopende schermbeveiliging blijft | scherm uit |
| Schakelaar *Schermbeveiliging* (`switch.<display>_screensaver`) | aan = schermbeveiliging zichtbaar | toont de schermbeveiliging nu en **houdt** haar vast | dashboard |

**Vasthouden**: zolang HA de schermbeveiliging heeft aangezet, gaat het scherm niet vanzelf uit. Een aanraking toont het dashboard, na *Schermbeveiliging na* komt de schermbeveiliging terug. Het vasthouden stopt als HA de schakelaar of de lamp uitzet.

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
| geen aanraking gedurende *Schermbeveiliging na* | dashboard → schermbeveiliging (als die aan staat) |
| geen aanraking gedurende *Uit na* | → uit (alleen met *Scherm automatisch uit*) |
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
