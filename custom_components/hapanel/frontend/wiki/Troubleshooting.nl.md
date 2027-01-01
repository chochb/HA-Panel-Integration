# Probleemoplossing

Zoek je probleem hieronder. Elk antwoord begint met wat je moet doen.

> [!TIP]
> Kijk eerst in **HA Panel › display › Systeem › Controleren en fouten melden › Zelftest**, en onder **Systeem › Controleren en fouten melden › Geschiedenis** wat het display deed en waarom.

> [!NOTE]
> Diagnosesensoren van het display (apparaatpagina › Diagnose): systeembelasting, geheugen, app-CPU/-RAM en **Vrije opslag** en **CPU-temperatuur** (attribuut *thermal_status*: none, light, moderate, severe … van Android). Een volle opslag of een hete CPU verklaart veel trage of crashende displays.

<details>
<summary>Het display verliest steeds de verbinding</summary>

Kijk onder *Instellingen › Systeem › Reparaties*: vanaf 5 onderbrekingen in 24 uur noemt HA Panel de waarschijnlijke oorzaak en wat te doen. Details in [Verbindingsonderbrekingen](Connection-Drops.md).

</details>

<details>
<summary>De wizard zegt dat het display niet antwoordt op poort 5555</summary>

Zet adb aan zoals in [Installatie](Installation.md). Na een fabrieksreset staat het weer uit.

</details>

<details>
<summary>Een andere app gebruikt een andere adb-poort (bijv. Glassworks: 5556)</summary>

Vul de poort in bij **HA Panel › display › Systeem › Onderhoud op afstand › adb-poort** (standaard 5555). Installatie, updates en herstart gebruiken hem dan. Bij een nieuw display vul je hem in bij de adb-stap van de wizard. Glassworks blokkeert 5555; zet netwerk-adb aan op de beheerpagina (poort 8099) onder *Security* en bevestig „USB-foutopsporing toestaan?” één keer met *Altijd toestaan*.

</details>

<details>
<summary>Het ESPHome-apparaat van het display verschijnt niet in Home Assistant</summary>

Zet de spraakassistent of de Bluetooth-proxy van het display aan: de ESPHome-verbinding (poort 6053) draait alleen zolang een van beide aan staat. Home Assistant toont het display dan onder *Instellingen › Apparaten & diensten › Ontdekt*. Gebeurt dat niet (bijv. mDNS geblokkeerd tussen netwerken), voeg het handmatig toe: *Integratie toevoegen › ESPHome*, host = IP-adres van het display, poort 6053.

</details>

<details>
<summary>Het ESPHome-apparaat blijft offline: een andere app gebruikt poort 6053 (bijv. Glassworks)</summary>

Slechts één app kan poort 6053 bedienen. Verwijder de andere app of schakel het ESPHome-deel ervan uit (Glassworks: volledig terugdraaien met de installer). HA Panel probeert het na 10 s en daarna tot elke 60 s zelf opnieuw; zodra de poort vrij is, is geen herstart van de app nodig.

</details>

<details>
<summary>De spraaksatelliet is niet beschikbaar na een herstart van Home Assistant</summary>

ESPHome geeft op als het display te traag antwoordt terwijl Home Assistant start. Laad de ESPHome-vermelding van het display opnieuw (*Instellingen › Apparaten & diensten › ESPHome › ⋮ › Opnieuw laden*).

</details>

<details>
<summary>Na de overstap naar ESPHome eindigen entiteit-ID's op _2/_3 of is wekwoord 2 leeg</summary>

Werk de integratie bij: vanaf 3.2.2b2 komen de oude entiteit-ID's bij de volgende start van Home Assistant terug; vanaf 3.2.2b3 blijven beide in HA Panel ingestelde wekwoorden behouden en krijgen de overige ESPHome-entiteiten het HA Panel-voorvoegsel. Is wekwoord 2 nog leeg, kies het opnieuw op het ESPHome-apparaat. Al bezette entiteit-ID's blijven ongemoeid; hernoem ze in de entiteitsinstellingen.

</details>

<details>
<summary>Log: “…-assist_satellite already exists - ignoring”</summary>

Tot integratie 3.2.2 kan dit een dode satelliet betekenen: na de overstap naar ESPHome blijft bij de volgende herstart van de app (bijvoorbeeld een app-update) een oude kopie van de satelliet achter. Het display hoort het activeringswoord, maar Home Assistant start niets en meldingen komen niet aan. Oplossing: Home Assistant één keer herstarten. Vanaf 3.2.2.1 hernoemt de integratie de entiteiten alleen als de ESPHome-invoer is ontladen, dan gebeurt dit niet meer.

</details>

<details>
<summary>Terug naar spraak via HA Panel (of vóór een integratie ouder dan 3.2.2)</summary>

Schakel de ESPHome-vermelding van het display uit (*Instellingen › Apparaten & diensten › ESPHome › ⋮ › Uitschakelen*). HA Panel neemt zijn satelliet- en assistent-entiteiten terug onder de oude ID's. Schakel de vermelding weer in om terug te gaan naar ESPHome.

</details>

<details>
<summary>Reparatie „adb-toegang op het display toestaan”</summary>

Bevestig „USB-foutopsporing toestaan?” met *Altijd toestaan*. Geen vraag: voer de actie **HA Panel: adb-toegang toestaan** uit. Mislukt een app-update met „USB-foutopsporing is niet toegestaan”, dan is de oorzaak dezelfde: displays kunnen de toestemming vergeten, bijv. na een firmware-update. Bij een app-update of omschakelen wacht HA Panel tot 60 s op jouw *Toestaan* en toont de bijbehorende reparatie.

</details>

<details>
<summary>„&lt;display&gt; wil verbinden” na herinstallatie van de app</summary>

Verwacht: de nieuwe installatie heeft een nieuwe sleutel. Keur hem goed.

</details>

<details>
<summary>Reparatie „Dashboard … niet ondersteund”</summary>

Het dashboard gebruikt kaarten of opties die de app niet tekent. Vervang ze (bijv. door tegels), verwijder ze of negeer
het probleem. Zie [Ondersteunde kaarten](Cards.md) en [Kaarten bijdragen](Contributing-Cards.md).

</details>

<details>
<summary>Het display toont na een herstart de Shelly-app</summary>

Zijbalk › Systeem: controleer of het op Stargate staat, dan *Overschakelen naar HA Panel*.

</details>

<details>
<summary>Een Shelly-display dimt na een paar seconden of wordt vanzelf zwart</summary>

Shelly Stargate is een beschermde systeemapp die op de achtergrond blijft draaien en zijn eigen weergave-instellingen toepast.
HA Panel zet bij elke verbinding de automatische helderheid, het automatisch dimmen en het wekken via radar van Stargate
uit (Shelly-RPC) en zet ze terug wanneer je terugschakelt naar Stargate. De eigen schermtime-out van Android zet het
één keer uit na de installatie of de overstap naar HA Panel (de oude waarden blijven bewaard en komen terug bij
terugschakelen of verwijderen). *Scherm automatisch uit* en de schermbeveiliging van HA Panel nemen het over.

</details>

<details>
<summary>Thermostaatreparatie „sensor niet bereikbaar via Bluetooth”</summary>

De sensor is te ver weg of de batterij is leeg; intussen gebruikt het display de waarde uit HA. Het display zet
Bluetooth zelf aan en herstart het als Android stopt met scannen (hooguit elk uur).

</details>

<details>
<summary>Een live-activiteit is na het vegen verdwenen</summary>

Ze loopt door als badge in de badgerij (of als gloeibalk als live-badges uit staan). Tik op de badge om haar weer te
tonen. Zie [Meldingen](Notifications.md).

</details>

<details>
<summary>Een app-update mislukt of wordt niet aangeboden</summary>

Controleer of adb aangezet kan worden (zijbalk › Systeem) en de app-bron in de integratie-opties. Bèta’s komen alleen
met updatekanaal *Bèta* ([Bètakanaal](Beta-Channel.md)).

</details>

<details>
<summary>Het display heet „Pegasus”, „Jenna” of „Blake”</summary>

Dat zijn Android-codenamen. HA Panel hernoemt zulke apparaten naar de modelnaam; werk de integratie bij.

</details>

<details>
<summary>Het display toont Stargate (of een andere app) in plaats van HA Panel</summary>

Sommige apps stoppen HA Panel van buitenaf – Shelly Stargate deed dat op een Wall Display XL na een update vanuit de Shelly-cloud. Android start HA Panel dan niet vanzelf opnieuw. HA Panel merkt dit: blijft een display losgekoppeld en draait de app niet meer, dan start het de app opnieuw via netwerk-adb (na 2, 7 en 22 minuten) en toont de reparatie *HA Panel opnieuw gestart*. Is adb niet bereikbaar, dan verschijnt de reparatie *HA Panel draait niet*: start HA Panel op het display en laat netwerk-adb ingeschakeld. Ze start de app ook na elke app-update en haalt ze HA Panel naar voren als de app alleen op de achtergrond draait terwijl een andere app (bijv. de Android-instellingen of Stargate) vooraan staat. Netwerk-adb blijft ook aan zolang de app niet aantoont dat ze na het opstarten van het display vanzelf start (sommige displays zoals de X2 blokkeren dat); anders kan na een stroomstoring niets HA Panel terughalen. Vanaf integratie 3.2.8 zet ze bij het verbinden (hoogstens elke 6 uur) HA Panel ook opnieuw als startscherm en zet het weer op de autostartlijst van de fabrikant; de aangetroffen toestand staat in het diagnosebestand onder start_check.

</details>

<details>
<summary>Een probleem melden</summary>

Download de diagnose van het display en open een bugmelding: [Een probleem melden](Reporting-Issues.md).

</details>
