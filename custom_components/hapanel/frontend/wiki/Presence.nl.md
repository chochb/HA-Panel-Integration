# Aanwezigheid

Een display kan weten of er iemand in de kamer is, en dan **live-activiteiten en badges alleen tonen als er iemand is**.

![Werking aanwezigheid](../images/wiki/presence-flow.nl.svg)

## Instellen

![Gebied Aanwezigheid in HA Panel](../images/wiki/presence-setup.nl.jpg)

1. **HA Panel** › display › gebied **Hardware en aanwezigheid**, kaart *Aanwezigheid*: zet het aan.
2. Kies onder **Sensoren** aanwezigheids- of bewegingssensoren, personen, apparaten of een hele ruimte.
3. Stel **Afwezig na** in (standaard 5 min; bewegingssensoren vallen vaak even weg).
4. Optioneel: kies onder **Scherm › Wekken en wakker houden** wat het scherm doet als iemand komt of gaat.

> [!TIP]
> Automatiseringen kunnen live-activiteiten gewoon naar **alle** displays sturen. Elk display beslist zelf of het ze toont.

## Typische situaties

| Als … | dan … |
|---|---|
| er niemand in de kamer is | lopen live-activiteiten onzichtbaar door |
| iemand binnenkomt | verschijnen ze meteen (balk, badge, schermbeveiliging) |
| er *Afwezig na* lang niemand is | schermbeveiliging of scherm uit (*Bij afwezigheid*) |
| er iemand is | blijft het scherm aan (*Zolang er iemand is*: schermbeveiliging of dashboard) |

## In detail

<!-- help:sensors -->
<details><summary>Aanwezigheid</summary>
<a id="sensors"></a>

![Aanwezigheid](../images/wiki/help/presence.nl.svg)

Er is iemand zodra een van de gekozen melders afgaat: bewegings-, aanwezigheids- of bezettingsmelder (aan) of een persoon (thuis). Ruimtes, verdiepingen, apparaten en labels tellen mee met alle passende melders; losse kun je uitsluiten.

Niemand meer aanwezig betekent: alle melders uit, langer dan „Afwezig na”. Bewegingsmelders vallen vaak even af, daarom de wachttijd.

Wat er dan gebeurt, staat in de lijst *Wat aanwezigheid regelt* op dezelfde kaart: scherm, live-activiteiten en badges, timer-meldingen, schermbeveiliging. **Wijzigen** opent het gebied waar het wordt ingesteld.

</details>
<!-- /help:sensors -->

<details>
<summary>Alle instellingen</summary>

| Waar (zijbalk *HA Panel* › display) | Instelling | Betekenis |
|---|---|---|
| **Aanwezigheid** | aan/uit | schakelaar in de kaartkop |
| | Sensoren | de doelkiezer van Home Assistant: entiteiten (aanwezigheids-/bewegings-/bezettings-`binary_sensor`, `person`, `device_tracker`, `input_boolean`, `switch`, `zone`), apparaten, ruimtes, verdiepingen of labels. Apparaten, ruimtes, verdiepingen en labels tellen met hun aanwezigheids-, bezettings- en bewegingssensoren (en personen daar; netwerktrackers en helpers in een ruimte tellen niet). **Doel uitsluiten** haalt sensoren er weer uit. Er is iemand als een ervan `on` / `home` / `occupied` / `detected` / boven 0 is |
| | Afwezig na | hoe lang niemand gedetecteerd mag zijn (standaard 5 min) |
| **Live-activiteiten en badges** | Live-activiteiten en badges alleen bij aanwezigheid | aan (standaard): zonder aanwezigheid lopen live-activiteiten onzichtbaar door en verschijnen zodra er iemand is |
| *Scherm* › **Wekken en wakker houden** | Bij afwezigheid | niets (standaard) / schermbeveiliging / scherm uit (na *Afwezig na*) |
| | Zolang er iemand is | niets (standaard) / schermbeveiliging / dashboard: wekt het scherm en houdt het daar zolang er iemand is |

</details>

<details>
<summary>Regels</summary>

- Tot een sensor iets meldt, telt het display als *aanwezig* (niets wordt verborgen).
- Het scherm met de hand aanzetten (aanraking, HA) heft de aanwezigheidsvergrendeling op tot het scherm weer uit gaat.
- Schermacties gebruiken de normale [schermbediening](Screen.md); op displays zonder regeling van de achtergrondverlichting wordt de schermbeveiliging direct beëindigd.

</details>
