# Verbindingsonderbrekingen

HA Panel bewaakt op de achtergrond de verbinding van elk display met Home Assistant. Valt de verbinding van een display steeds weer weg, dan verschijnt onder *Instellingen › Systeem › Reparaties* een **reparatie** – met de waarschijnlijke oorzaak en wat je kunt doen. Geen melding, hooguit één reparatie per display.

## Wanneer verschijnt de reparatie?

- Vanaf **5 onderbrekingen binnen 24 uur** op één display.
- Ze verdwijnt vanzelf zodra het er minder dan 3 in 24 uur zijn.
- **Herstarts van Home Assistant tellen niet mee** (alle displays verbinden dan opnieuw, dat is normaal), net als installaties of updates van de app.
- De reparatie toont het patroon en de laatste onderbrekingen met tijd, duur, oorzaak en reden.

## Waarschijnlijke oorzaken

HA Panel leidt de oorzaak af uit het patroon. Het kan niet in je wifi kijken – het resultaat is een aanwijzing, geen bewijs.

| Patroon | Waarschijnlijke oorzaak | Aanbeveling |
|---|---|---|
| Kort na "scherm aan" (binnen 60 s) | Wifi-energiebesparing van het display bij scherm uit (bijv. Shelly Wall Display X2i) | App up-to-date houden (vanaf 3.4.2 controleert HA Panel de verbinding direct na het ontwaken); access point in de buurt controleren |
| App ouder dan 3.4.2 | Bekend probleem na het ontwaken | App-update installeren |
| Meerdere displays tegelijk | Netwerk (router, access point, switch) of een druk Home Assistant | Logboek van router/access point, back-ups/updates in HA, voeding van netwerkapparaten |
| Ander access point na de onderbreking (app 3.4.11 of nieuwer) | Roaming tussen twee access points | Wifi bij het display controleren, zendvermogen van het verdere access point verlagen, snel roamen/band steering als test uit |
| Zwak wifi-signaal (onder −75 dBm) | Wifi-ontvangst bij het display | Access point dichterbij of extra, 2,4 GHz reikt verder |
| App gecrasht of herstart | Crash | Diagnose downloaden en [probleem melden](Reporting-Issues.md) |
| App of display herstart (HA verloor de verbinding, de app meldde daarna geen onderbreking) | Crash, handmatige herstart, herinstallatie, stroomstoring | Zelf herstart? Reparatie negeren. Anders diagnose + [melden](Reporting-Issues.md) |
| Geen patroon | onbekend | Wifi-signaal en voeding controleren; diagnose + melden als het aanhoudt |

## Waar zie ik de onderbrekingen?

- **Diagnose van het display** (*Instellingen › Apparaten & diensten › HA Panel › display › Diagnose downloaden*): sectie *connections* toont elke onderbreking van de laatste 7 dagen met tijd, reden, duur, seconden na "scherm aan", wifi-signaal en vermoedelijke oorzaak.
- Sensor **Verbonden** van het display: attributen *disconnects_24h* en *disconnect_cause*, plus *last_disconnect*, *last_disconnect_reason* en *last_disconnect_offline_s*.

> [!NOTE]
> Seconden na "scherm aan" en het wifi-signaal komen van de app (vanaf 3.4.10). Met oudere apps herkent HA Panel onderbrekingen na het ontwaken minder zeker.
