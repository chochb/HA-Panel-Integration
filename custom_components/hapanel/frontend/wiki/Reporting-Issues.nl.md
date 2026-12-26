# Een probleem melden

Werkt iets niet? Eén bestand vertelt ons bijna alles. Voeg het toe aan elke bugmelding.

## 1. Diagnose downloaden

Instellingen › Apparaten & diensten › HA Panel › je display › ⋮ › **Diagnose downloaden**.

Snelkoppeling: HA Panel-zijbalk › display › Systeem › Zelftest › **Diagnose downloaden** of **Probleem melden** (opent het formulier met je versies).

Het bestand bevat versies, de instellingen van het display, de zelftest, de geschiedenis (wat het scherm schakelde en waarom), dashboardbevindingen, het app-log (laatste 500 regels), crashrapporten met stacktrace (app 3.1 of nieuwer), de toestand van scherm en hardware en het hardwarerapport.

Het bevat **geen** IP- of MAC-adressen, e-mailadressen, hostnamen, sleutels, tokens of de displaynaam. Kijk er toch even naar voordat je het uploadt.

Display offline? Het bestand bevat toch het laatste app-rapport dat Home Assistant ontving.

## App-crash, veilige modus, foutkaarten

Vanaf app 3.3.4 met integratie 3.1.3 verschijnen problemen op het scherm onder *Instellingen › Reparaties*:

- **HA Panel gecrasht** – de app is onverwacht gesloten. De reparatie noemt de fout en de coderegel.
- **HA Panel in veilige modus** – de app is drie keer in vijf minuten gecrasht bij het tonen van het dashboard en start nu zonder, zodat het scherm verbonden blijft. Zodra je het dashboard in Home Assistant wijzigt of een ander kiest voor het scherm, wordt het opnieuw geladen; *Dashboard opnieuw laden* op het scherm doet hetzelfde.
- **Kaart(en) niet weer te geven** – een kaart is mislukt; die toont een foutkaart, de rest van het dashboard werkt.

Voor alle drie: voeg de diagnose en de **YAML van het dashboard** toe (dashboard › ⋮ › Bewerken › ⋮ › Ruwe configuratie-editor; verwijder privégegevens) – daarmee kunnen we de crash op onze testschermen nabootsen.

## Geheugen blijft groeien

Vanaf app 3.4.5b6 bewaakt het display zijn eigen geheugen. Bereikt het geheugen na een opruimbeurt drie keer de waarde na de start (en minstens 48 MB meer), dan telt het op het display welke soorten objecten het geheugen vullen en bewaart het een **geheugenrapport**: klassenamen met aantal en grootte plus enkele interne tellers. Geen teksten, entiteiten of dashboardinhoud; de momentopname voor het tellen wordt meteen gewist. 15 minuten na de start ontstaat een vergelijkingsrapport. Een rapport pauzeert de app 1–3 seconden, hoogstens elke 6 uur.

De rapporten staan in de diagnose (`memory_reports`) en in het app-log (regels met *Speicherbericht*). Wordt je display na uren traag of start het opnieuw, download dan de diagnose **voordat** je de app herstart.

## 2. Optioneel: debuglog

Alleen als we erom vragen, of bij problemen met installeren of aan de kant van Home Assistant: Instellingen › Apparaten & diensten › HA Panel › ⋮ › **Debuglogboekregistratie inschakelen**, probleem nadoen, dan **Debuglogboekregistratie uitschakelen**. Home Assistant downloadt het logbestand. Met integratie 3.0.1b8 en app 3.1b7 schakelen de displays tegelijk naar uitgebreide logging: hun log, sensorwaarden en helderheidswijzigingen komen in hetzelfde bestand.

> [!WARNING]
> Dit log komt van Home Assistant en is **niet** door HA Panel geanonimiseerd. Zoek naar IP-adressen en namen voordat je het uploadt.

## 3. Issue openen

[Nieuwe bugmelding](https://github.com/chochb/HA-Panel-Integration/issues/new?template=bug_report.yml): wat je deed, wat je verwachtte, wat er gebeurde, en sleep de bestanden erin.

## Tips

- Noteer het tijdstip: geschiedenis en log hebben tijdstempels.
- Bij weergaveproblemen helpt een foto of screenshot veel.
