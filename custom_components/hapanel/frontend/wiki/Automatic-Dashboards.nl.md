# Automatische dashboards

Dashboards die zichzelf bouwen (het HA-**Overzicht**, Ruimtes, simon42, Grafit en andere strategieën) werken ook op het display, zonder browser.

![Zo ontstaan automatische dashboards](../images/wiki/strategy-flow.svg)

## Instellen

1. Installeer het strategiedashboard zoals gewoonlijk in Home Assistant (bijv. simon42 via HACS).
2. Open **HA Panel** › display › **Dashboard en uiterlijk** › kaart **Dashboard** en kies het. Het **Overzicht** staat in de lijst.
3. Klaar. De integratie berekent de weergaven en stuurt ze naar het display.

> [!TIP]
> Subpagina’s die de huidige weergave linkt, worden vooraf gebouwd en openen meteen. Instelbaar onder *Dashboard en uiterlijk › Prestaties*.

## Typische situaties

| Als … | dan … |
|---|---|
| je een apparaat, ruimte of entiteit toevoegt | wordt het dashboard op de achtergrond opnieuw berekend |
| er niets echt veranderd is | laadt het display niet opnieuw |
| je op een ruimte- of samenvattingstegel tikt | opent de pagina tijdelijk; veeg naar rechts of tik terug |
| een strategie niet kan draaien | staat de fout op het display en in het HA-log (`custom_components.hapanel.strategy`) |
| een strategiekaart opties heeft die de app niet tekent | wordt ze als probleem getoond, zonder reparatie (automatische dashboards kun je niet bewerken) |

<details>
<summary>Compatibiliteit</summary>

| Dashboard | Strategie | Status | Opmerkingen |
|---|---|---|---|
| Overzicht (HA 2026.x-startpagina) | `home` | ✅ | ook het standaarddashboard `lovelace` zonder eigen configuratie |
| Ruimtes | `areas` | ✅ | |
| Kaart | `map` | ✅ | |
| Ongebruikte entiteiten / originele toestanden | `original-states` | ✅ | |
| [simon42 Dashboard Strategy](https://github.com/TheRealSimon42/simon42-dashboard-strategy) | `custom:simon42-dashboard` | ✅ | samenvatting-, licht-, rolluik- en klimaatgroepkaarten native |
| [Grafit](https://github.com/dnlbbrg/grafit-cards) | `custom:grafit` | ✅ | ruimte-, glance-, home-, kolom-, media- en knopkaarten native met live-updates; knoppen ordenen, sheets en wandmodus niet beschikbaar |
| Automatische secties | `common-controls`, `device`, `entities` | ✅ | sectie- en weergavestrategieën in gewone dashboards |
| Andere eigen strategieën | `custom:…` | 🟡 meestal | werkt als klassieke scriptresource geladen; ES-module-resources nog niet |

[Meld](https://github.com/chochb/HA-Panel-Integration/issues/new) graag strategieën die niet werken.

</details>

<details>
<summary>Zo werkt het</summary>

- De integratie voert de **eigen strategiecode** van het dashboard uit in een ingebouwde JavaScript-engine
  ([QuickJS](https://pypi.org/project/quickjs-ng/), of V8 via [mini-racer](https://pypi.org/project/mini-racer/) op
  glibc-systemen) met de rechten van de HA-gebruiker van het display. Niets wordt nagebouwd of geraden: het resultaat is
  hetzelfde als in de browser.
- Het resultaat wordt gecachet en opnieuw berekend na wijzigingen in register of dashboard en elke 15 minuten.
- Eigen kaarten van een strategie worden native getekend als HA Panel ze kent; entiteiten, tegels, koppen en teksten
  komen uit de code van de kaart, de app vult de live-toestanden in.
- Grafit-kaarten die met de hand in een normaal dashboard staan (ruimte, home, glance, media, toets, camera’s) worden
  op dezelfde manier berekend (integratie 3.1.3b2 en app 3.3.4b3 of nieuwer); de rest van zo’n dashboard blijft zoals opgeslagen.
- Vooraf geladen pagina’s: *Automatisch* (2, 4 of 6 naar apparaatgeheugen) of 0–16. Een pagina kost ongeveer 5 MB; bij
  60 % app-geheugen stopt het vooraf bouwen.

</details>

<details>
<summary>Vereisten</summary>

- Integratie 2.0 / app 2.35 of nieuwer.
- `quickjs-ng` en `mini-racer` zijn vereisten van de integratie; Home Assistant installeert ze (x86-64, ARM64).
  Tijdens het draaien wordt niets gedownload. De eerste berekening van een groot dashboard duurt enkele seconden, latere komen uit de cache.

</details>
