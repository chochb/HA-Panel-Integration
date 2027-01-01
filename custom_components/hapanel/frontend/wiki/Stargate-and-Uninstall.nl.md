# Originele app en verwijderen

Je kunt altijd terug naar de originele app van het apparaat, HA Panel verwijderen of een Shelly-display resetten.

![Originele app of HA Panel](../images/wiki/switch-back.nl.svg)

## Terugschakelen

![Gebied Systeem in HA Panel](../images/wiki/stargate-setup.nl.jpg)

1. Open **HA Panel** in de zijbalk, kies het display, sectie **Systeem**.
2. Kaart *Apparaat verlaten*, regel *Overschakelen naar …* (bijv. *Overschakelen naar Shelly Stargate*, *… eWeLink*): tik op **Omschakelen**. De originele app wordt startscherm; HA Panel blijft geïnstalleerd en rust. Terug met **Overschakelen naar HA Panel**.
3. HA Panel verwijderen: kaart *Apparaat verlaten*, **Verwijderen** of, alleen Shelly, **Fabrieksinstellingen** (zie hieronder).

> [!NOTE]
> Er is altijd precies één app het startscherm. HA Panel en de originele app draaien nooit naast elkaar op de voorgrond.

## Typische situaties

| Als … | dan … |
|---|---|
| je de originele app weer wilt proberen | **Overschakelen naar …**: omkeerbaar, instellingen blijven |
| je HA Panel niet meer op dit apparaat wilt | **Verwijderen** (kaart *Apparaat verlaten*): instellingen blijven bewaard voor later |
| een Shelly-display als nieuw moet zijn | **Fabrieksinstellingen**: verwijderen + Shelly-reset, wifi gaat verloren |
| automatiseringen HA Panel-entiteiten gebruiken terwijl Shelly draait | reparatie *„&lt;display&gt; draait Shelly Stargate”* toont ze |

## In detail

<!-- help:remote-maintenance -->
<details><summary>Onderhoud op afstand</summary>
<a id="remote-maintenance"></a>

adb is de onderhoudstoegang via het netwerk. HA Panel zet het kort zelf aan voor installatie en updates en daarna weer uit.

HA Panel blijft geïnstalleerd en rust. Terugschakelen kan hier altijd; adb blijft daarvoor aan. Verwijderen haalt de app helemaal weg (Apparaat verlaten).

</details>
<!-- /help:remote-maintenance -->

<details>
<summary>Originele app per apparaat</summary>

| Apparaat | Originele app | Fabrieksinstellingen |
|---|---|---|
| Shelly Wall Display | Shelly-app (Stargate) | ✅ via Shelly |
| Sonoff NSPanel Pro | eWeLink (draait op de achtergrond door voor Zigbee/Matter) | – |
| Android-tablets en andere panelen | HA Companion App indien geïnstalleerd, anders het vorige startscherm | – |

</details>

<details>
<summary>Wat overschakelen precies doet</summary>

- HA Panel start niets en houdt adb aan zodat je terug kunt, ook na herstarts.
- Alleen Shelly: het HA Panel-apparaat in HA wordt uitgeschakeld, de Shelly-vermelding ingeschakeld, bij de installatie
  overgenomen entiteit-ID’s gaan terug naar de Shelly-entiteiten, en een reparatie toont automatiseringen enz. die
  HA Panel-entiteiten zonder Shelly-tegenhanger gebruiken.
- **Overschakelen naar HA Panel** draait alles terug.

</details>

<details>
<summary>Verwijderen en fabrieksinstellingen</summary>

- **Verwijderen:** zoals terugschakelen, plus: de app wordt van het apparaat verwijderd en het apparaat uit HA Panel.
  Instellingen (thermostaat, spraakassistent, functies, display) blijven en komen terug bij een nieuwe installatie. Je
  kunt het apparaat ook op zijn HA-apparaatpagina verwijderen. Op de NSPanel Pro wordt eerst het vergrendelrecht
  (apparaatbeheerder) teruggegeven.
- **Fabrieksinstellingen (alleen Shelly):** verwijderen, dan `Shelly.FactoryReset` via Stargate. Het display verliest
  wifi en alle instellingen en moet opnieuw in de Shelly-app worden ingesteld.

</details>
