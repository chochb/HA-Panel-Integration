# Schermbediening

Het display gaat vanzelf van **Dashboard** naar **Schermbeveiliging** naar **Uit**, en wordt bij aanraking weer wakker.

![Schermtoestanden](../images/wiki/screen-states.svg)

## Instellen

![Pagina HA Panel, sectie Scherm](../images/wiki/screen-setup.jpg)

1. Open **HA Panel** in de zijbalk, kies het display en de sectie **Scherm**.
2. Zet onder **Timing** het scherm na een tijdje **automatisch uit** (optioneel).
3. Kies onder **Wekken** wat aanraking, nadering en meldingen doen.
4. Open de sectie **Schermbeveiliging** en zet die aan met de schakelaar naast de paginatitel.
5. Stel **Tijd tot schermbeveiliging** in, bijv. 60 s.

> [!TIP]
> Onder **Systeem › Geschiedenis** zie je wat het scherm aan- of uitzette en waarom.


## Android-tablets: scherm echt uit

Vanaf app 3.2.1b4. Shelly-displays en de NSPanel Pro schakelen het scherm zelf uit. Op andere Android-tablets verduistert HA Panel alleen, tot je het één keer op de tablet toestaat:

1. Op de tablet: **HA Panel-instellingen › Geavanceerd › Scherm echt uitschakelen** → Android-dialoog bevestigen (machtiging *Scherm vergrendelen*, zonder adb of root).
2. **Batterijoptimalisatie** op dezelfde plek → *Onbeperkt*, zodat de verbinding met Home Assistant blijft als het scherm uit is.

Wekken: aan/uit-knop, Home Assistant (lamp *Scherm*, meldingen, automatiseringen) en de nabijheidssensor als die er is. Zonder pincode/patroon wordt het vergrendelscherm overgeslagen. Bewegingsdetectie via de camera pauzeert als het scherm uit is (Android staat de camera dan niet toe).

## Typische situaties

| Als … | dan … |
|---|---|
| niemand het display aanraakt | schermbeveiliging na de ingestelde tijd |
| de schermbeveiliging lang genoeg loopt | gaat het scherm uit (*Automatisch uitschakelen*) |
| iemand langsloopt | schermbeveiliging of dashboard (*Wekken › Nadering*) |
| de deurbel gaat | dashboard: automatisering met `light.turn_on` |
| de kamer leeg is | scherm uit: automatisering met `light.turn_off` |

<!-- help:timing -->
<a id="timing"></a>

## Timing

![Timing](../images/wiki/help/timeline.nl.svg)

Bij inactiviteit doorloopt het display deze fasen. Aanraking, nadering of meldingen resetten de timer volgens de wekinstellingen.

Schermbeveiliging: toont een klok, foto's of een dashboardpagina. Automatisch uitschakelen: daarna gaat het scherm uit; met schermbeveiliging begint de tijd bij de start van de schermbeveiliging.

Automatiseringen kunnen altijd ingrijpen: zet het Scherm-licht uit om het scherm uit te schakelen of aan om het dashboard te tonen; zet de Schermbeveiliging-schakelaar aan om de schermbeveiliging direct te starten en vast te houden.

<!-- /help:timing -->

<!-- help:wake -->
<a id="wake"></a>

## Wekken

![Wekken](../images/wiki/help/wake.nl.svg)

Wat een donker scherm wekt of de schermbeveiliging beëindigt. Een tik om het scherm te wekken activeert geen actie; vegen werkt direct.

Nadering en meldingen: Schermbeveiliging wekt een donker scherm naar de schermbeveiliging en laat een actieve schermbeveiliging draaien. Dashboard sluit ook de schermbeveiliging. Belangrijke meldingen tonen altijd het dashboard; minder belangrijke meldingen wekken het display nooit.

<!-- /help:wake -->

<!-- help:brightness -->
<a id="brightness"></a>

## Helderheid

![Helderheid](../images/wiki/help/lux.nl.svg)

Automatische helderheid volgt de lichtsensor: minimale helderheid onder de donkerdrempel, volledige helderheid boven de lichtdrempel en geleidelijke aanpassing daartussen.

Zonder automatische regeling blijft de helderheid vast. Pas deze aan via het Scherm-licht in Home Assistant of op het display.

<!-- /help:brightness -->

<!-- help:presence -->
<a id="presence"></a>

## Aanwezigheid

![Aanwezigheid](../images/wiki/help/presencescreen.nl.svg)

Vult het tijdsverloop aan met aanwezigheid (Aanwezigheid).

Bij afwezigheid: niets, screensaver of scherm uit. Zolang er iemand is: „Screensaver” = het scherm gaat niet uit, „Dashboard” = geen screensaver en niet uit. Aanraken en automatiseringen blijven werken.

<!-- /help:presence -->

<details>
<summary>Automatiseringen: entiteiten en een voorbeeld</summary>

Elk display heeft twee bedieningen. In de zijbalk (**HA Panel** › display) kies je per bediening of het ook een
**entiteit** is (apparaatpictogram rechts in de regel). Standaard zijn beide entiteiten.

| Entiteit | Toestand | Aanzetten | Uitzetten |
|---|---|---|---|
| Licht *Scherm* (`light.<display>_screen`) | aan = er is iets zichtbaar (dashboard **of** schermbeveiliging); helderheid = dashboardhelderheid | vanuit uit: dashboard; een lopende schermbeveiliging blijft | scherm uit |
| Schakelaar *Schermbeveiliging* (`switch.<display>_screensaver`), alleen als de schermbeveiliging aan staat | aan = schermbeveiliging zichtbaar | toont de schermbeveiliging nu en **houdt** haar vast | dashboard |

**Vasthouden:** zolang HA de schermbeveiliging heeft aangezet, gaat het scherm niet automatisch uit. Een aanraking toont
het dashboard, na *Tijd tot schermbeveiliging* komt de schermbeveiliging terug. Vasthouden stopt als HA de schakelaar of
het licht uitzet. Een door de lokale timer gestarte schermbeveiliging wordt niet vastgehouden.

Attributen: `bildschirmschoner` (licht: schermbeveiliging zichtbaar), `gehalten` (schakelaar: vastgehouden),
`ausloeser` (beide: wat de laatste wijziging veroorzaakte: `touch`, `proximity`, `notification`, `ha`, `timer`, `app`).

```yaml
# Bathroom: screensaver while someone is there, off when the room is empty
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

Deurbel → `light.turn_on` (dashboard). Afwezig → `light.turn_off`.

</details>

<details>
<summary>Alle instellingen</summary>

*Display* en *Schermbeveiliging nu* (de bedieningen hierboven) staan onder *Overzicht* › *Huidig*.

| Instelling | Betekenis |
|---|---|
| Tijd tot schermbeveiliging | kaart *Schermbeveiliging* (rechterkolom), met haar aan/uit-schakelaar in de kaartkop |
| Automatisch uitschakelen | zet het scherm uit na *Tijd tot uit* zonder aanraking |
| Tijd tot uit | wachttijd; met schermbeveiliging geteld vanaf haar start |
| Wekken bij aanraking | een aanraking zet het donkere scherm aan |
| Nadering | niets / schermbeveiliging / dashboard |
| Melding | niets / schermbeveiliging / dashboard; belangrijke altijd dashboard |
| Automatische helderheid, Donker tot, Licht vanaf | helderheid uit de lichtsensor (los van *Automatisch uitschakelen*) |

Kaart *Schermbeveiliging* in sectie *Scherm* (aan/uit-schakelaar in de kaartkop; instellingen alleen als aan): inhoud,
klok, weer, fotobronnen, info-entiteiten en mediaspelers; subpagina’s *Klok*, *Weer*, *Informatie-entiteiten* en *Afspelen*; kaarten *Gebaren in schermbeveiliging*, *Helderheid schermbeveiliging* (0 = zoals dashboard) en *Indeling*. Met foto's als inhoud: kaarten *Afbeeldingswissel*, *Leesbaarheid*, *Weerweergave* en *Uitproberen*.

</details>

<details>
<summary>Regels in detail</summary>

| Gebeurtenis | Effect |
|---|---|
| Geen aanraking gedurende *Tijd tot schermbeveiliging* | dashboard → schermbeveiliging (als die aan staat) |
| Geen aanraking gedurende *Tijd tot uit* | schermbeveiliging (of dashboard zonder) → uit, alleen met *Automatisch uitschakelen*. Met schermbeveiliging telt de tijd vanaf haar start |
| Aanraking | dashboard (vanuit uit alleen met *Wekken bij aanraking*). De wekkende aanraking geldt niet als tik; vegen werkt meteen |
| Nadering / melding | wekt naar het gekozen doel: niets, schermbeveiliging of dashboard. Wekken verhoogt de toestand alleen, nooit omlaag, en herstart de timers |
| Belangrijke melding (`importance`/`priority` high of max) | altijd naar het dashboard; low/min wekken nooit |

</details>

<details>
<summary>Gewijzigd in 0.59.0</summary>

| Vroeger | Nu |
|---|---|
| Selectie *Schermtoestand* (uit/beveiliging/aan) | licht *Scherm* + schakelaar *Schermbeveiliging* |
| Knoppen *Scherm wekken* / *Scherm laten slapen* | `light.turn_on` / `light.turn_off` |
| Schakelaar *Schermbeveiliging actief* (was eigenlijk auto-uit) | zijbalkinstelling *Automatisch uitschakelen* |
| Schakelaar *Wekken bij nadering* | selectie *Nadering* |
| Nadering *Wekken* / *Wekken en beveiliging beëindigen* | *Schermbeveiliging* / *Dashboard* |
| Melding wekken *altijd/belangrijk/nooit* (alleen app) | *Melding* niets/beveiliging/dashboard (zijbalk en app) |

Automatiseringen die de verwijderde entiteiten gebruikten, moeten worden aangepast.

</details>
