# Accu-automatisering (tablets)

Houdt de accu van een tablet tussen **20 % en 80 %**, zodat hij niet veroudert door continu laden.

![Accubereik](../images/wiki/battery-range.nl.svg)

## Instellen

1. **HA Panel** › tablet › gebied **Accu**, kaart *Accu-automatisering*: zet hem aan.
2. Pas de grenzen naar wens aan (laden aan bij ≤ 20 %, uit bij ≥ 80 %).
3. Kies **Laden regelen via**: *Automatisch*, *Apparaat* of *Stekker*.
4. Met *Stekker*: kies de stekker waarin de voeding zit.

> [!NOTE]
> De kaart verschijnt alleen voor displays die een accu melden. Shelly-displays hebben er geen.

## Typische situaties

| Als … | dan … |
|---|---|
| de tablet geroot is | *Apparaat*: HA Panel stopt het laden van Android zelf, geen extra hardware |
| hij niet geroot is | *Stekker*: HA schakelt een slimme stekker |
| de accu onder 10 % zakt (Apparaat) | zet de app laden aan, ook zonder Home Assistant |
| het display 10 min losgekoppeld is (Stekker) | wordt de stekker aangezet (accu leeg?) |
| je de automatisering uitzet | wordt laden weer aangezet |

## In detail

<!-- help:limits -->
<details><summary>Accu-automatisering</summary>
<a id="limits"></a>

![Accu-automatisering](../images/wiki/help/battery.nl.svg)

Voor displays met accu die altijd aan staan (tablets). De accu schommelt tussen twee grenzen in plaats van steeds op 100 % te staan. Onder 10 % laadt het display altijd. De kaart *Accu* toont het laadniveau, de grenzen als balk en het laatste schakelen.

Apparaat: HA Panel schakelt het laden in het apparaat zelf uit. Android staat dat alleen toe met root (volledige systeemtoegang); de meeste tablets hebben dat niet. Stopcontact: een schakelbare stekker onderbreekt de voeding. Automatisch: apparaat indien mogelijk, anders stopcontact.

Als het display zich niet meldt: meldt het display zich niet meer (accu leeg?), dan schakelt HA het stopcontact na de wachttijd in. Zet je de automatisering uit, dan wordt het laden weer ingeschakeld.

</details>
<!-- /help:limits -->

<details>
<summary>Regelen via het apparaat: vereisten</summary>

Android heeft **geen openbare API** om laden te stoppen. HA Panel gebruikt een laadschakelaar van de kernel onder
`/sys/class/power_supply` (bijv. `battery/charging_enabled`, `battery/input_suspend`, `battery/store_mode`), zoals
*Advanced Charging Controller*. Schrijven vraagt op bijna alle apparaten **root** (via `su`). Zonder root toont de kaart
*nee (geen root)*: gebruik een stekker of de laadgrens van de fabrikant (bijv. Samsung *Batterij beschermen* 85 %, Pixel
*Laadoptimalisatie* 80 %).

</details>

<details>
<summary>Opties en entiteiten</summary>

| Optie | Hoe |
|---|---|
| **Automatisch** (standaard) | apparaat als dat kan, anders de stekker |
| **Apparaat** | het laden van Android wordt gestopt en gestart |
| **Stekker** | `switch`, `input_boolean`, `light` of `fan` |

Entiteiten voor eigen automatiseringen: `sensor.<display>_battery`, `binary_sensor.<display>_charging`.

</details>
