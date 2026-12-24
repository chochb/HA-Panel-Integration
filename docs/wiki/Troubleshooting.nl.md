# Probleemoplossing

Zoek je probleem hieronder. Elk antwoord begint met wat je moet doen.

> [!TIP]
> Kijk eerst in **HA Panel › display › Systeem › Diagnose › Zelftest**, en onder **Systeem › Geschiedenis** wat het display deed en waarom.

> [!NOTE]
> Diagnosesensoren van het display: vanaf integratie 3.2.0 met app 3.4 ook **Vrije opslag** en **CPU-temperatuur** (attribuut *thermal_status* van Android).

<details>
<summary>De wizard zegt dat het display niet antwoordt op poort 5555</summary>

Zet adb aan zoals in [Installatie](Installation.md). Na een fabrieksreset staat het weer uit.

</details>

<details>
<summary>Een andere app gebruikt een andere adb-poort (bijv. Glassworks: 5556)</summary>

Vul de poort in bij **HA Panel › display › Systeem › Onderhoud op afstand › adb-poort** (standaard 5555). Installatie, updates en herstart gebruiken hem dan. Bij een nieuw display vul je hem in bij de adb-stap van de wizard. Glassworks blokkeert 5555; zet netwerk-adb aan op de beheerpagina (poort 8099) onder *Security* en bevestig „USB-foutopsporing toestaan?” één keer met *Altijd toestaan*.

</details>

<details>
<summary>Reparatie „adb-toegang op het display toestaan”</summary>

Bevestig „USB-foutopsporing toestaan?” met *Altijd toestaan*. Geen vraag: voer de actie **HA Panel: allow adb access** uit. Mislukt een app-update met „USB-foutopsporing is niet toegestaan”, dan is de oorzaak dezelfde: displays kunnen de toestemming vergeten, bijv. na een firmware-update.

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

Shelly Stargate past op de achtergrond nog zijn eigen weergave-instellingen toe. Zet dimmen en uitschakelen uit in de
weergave-instellingen van Stargate; *Automatisch uitschakelen* en de schermbeveiliging van HA Panel nemen het over.
HA Panel zet bij elke verbinding ook de eigen schermtime-out van Android uit.

</details>

<details>
<summary>Thermostaatreparatie „sensor niet bereikbaar via Bluetooth”</summary>

De sensor is te ver weg of de batterij is leeg; intussen gebruikt het display de waarde uit HA. Het display zet
Bluetooth zelf aan en herstart het als Android stopt met scannen (hooguit elk uur).

</details>

<details>
<summary>Een live-activiteit is na het vegen verdwenen</summary>

Ze loopt door als badge in de badgerij (of als gloeibalk als live-badges uit staan). Houd de badge vast om haar weer te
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
<summary>Een probleem melden</summary>

Download de diagnose van het display en open een bugmelding: [Een probleem melden](Reporting-Issues.md).

</details>
