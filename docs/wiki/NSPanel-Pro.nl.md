# Sonoff NSPanel Pro

HA Panel draait op de NSPanel Pro 86 en 120 (Gen1) en de 86 Gen2. eWeLink blijft op de achtergrond draaien voor Zigbee en Matter.

## Instellen

1. **Zet adb aan op het paneel:**
   - Gen1: eWeLink-app › paneelinstellingen › tik 8 × op de **apparaat-ID** (ontwikkelaarsmodus) › ADB aan.
   - Gen2 / nieuwere firmware: op het paneel *Instellingen › Over*, tik op de apparaatinfo tot **Enable ADB** verschijnt.
2. Home Assistant: Instellingen › Apparaten en diensten › HA Panel › **Apparaat toevoegen** › IP-adres van het paneel.
3. Volg de wizard (dashboard, functies, zelftest). De app wordt startscherm.

> [!WARNING]
> De originele firmware accepteert adb **zonder bevestiging**. Houd het paneel in een vertrouwd netwerk. Volgens Sonoff
> stopt bij Gen1 met adb de garantie-ondersteuning en zijn er geen firmware-updates meer.

## Typische situaties

| Als … | dan … |
|---|---|
| het te vaak vanzelf wakker wordt | verhoog de **Drempel nabijheid** (getal-entiteit, standaard 20, 5–500) |
| het niet wakker wordt als je aankomt | verlaag de **Drempel nabijheid** |
| je eWeLink terug wilt | *Systeem › Onderhoud op afstand* › **Overschakelen naar eWeLink** |
| eWeLink/MQTT de Gen2-relais moet houden | vink de relais uit onder *Hardware* |
| je een probleem meldt | apparaatpagina › ⋮ › **Diagnostiek downloaden** en het bestand bijvoegen |

## In detail

<details>
<summary>Modellen</summary>

| Model | Status |
|---|---|
| NSPanel Pro 86 (Gen1, 480×480, Android 8.1) | ✅ lichtsensor, nadering, helderheid, scherm uit/aan; geen relais |
| NSPanel Pro 120 (Gen1, 750×1334) | ✅ zoals de 86; direct uit en wekken met aanraking |
| NSPanel Pro 86 Gen2 (RK3326-S, Android 11, 2 relais) | ✅ eigen profiel; 2 relaisschakelaars **experimenteel** (via adb) |

Door gebruikers op echte apparaten getest ([#15](https://github.com/chochb/HA-Panel/issues/15)).

</details>

<details>
<summary>Wat de integratie op het paneel verandert</summary>

- De eigen schermslaapstand van Android uit (een Gen1 wordt niet meer wakker door aanraking als Android het scherm uitzette).
- Het recht „scherm vergrendelen” (apparaatbeheerder, alleen *force-lock*), zodat HA Panel het scherm meteen kan uitzetten.
  Verwijderen via de integratie geeft het eerst terug; met de hand: *Android-instellingen › Beveiliging › Apparaatbeheerders*.

</details>

<details>
<summary>Nadering en hardwarerapport</summary>

- De naderingssensor meet teruggekaatst licht, geen afstand. HA Panel leert het rustniveau en telt als „dichtbij” als de
  waarde met de **Drempel nabijheid** stijgt. De diagnostiek toont het huidige rustniveau.
- Het diagnostiekbestand bevat het hardwarerapport: Android-builddata, sensoren, achtergrondlicht-/LED-/GPIO-/invoerknooppunten
  en start-apps. Geen IP- of MAC-adressen, sleutels of tokens.

</details>
