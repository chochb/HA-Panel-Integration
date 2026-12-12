# Een probleem melden

Werkt iets niet? Eén bestand vertelt ons bijna alles. Voeg het toe aan elke bugmelding.

## 1. Diagnose downloaden

Instellingen › Apparaten & diensten › HA Panel › je display › ⋮ › **Diagnose downloaden**.

Snelkoppeling: HA Panel-zijbalk › display › Systeem › Zelftest › **Diagnose downloaden** of **Probleem melden** (opent het formulier met je versies).

Het bestand bevat versies, de instellingen van het display, de zelftest, de geschiedenis (wat het scherm schakelde en waarom), dashboardbevindingen, het app-log (laatste 500 regels), crashrapporten met stacktrace (app 3.1 of nieuwer), de toestand van scherm en hardware en het hardwarerapport.

Het bevat **geen** IP- of MAC-adressen, e-mailadressen, hostnamen, sleutels, tokens of de displaynaam. Kijk er toch even naar voordat je het uploadt.

Display offline? Het bestand bevat toch het laatste app-rapport dat Home Assistant ontving.

## 2. Optioneel: debuglog

Alleen als we erom vragen, of bij problemen met installeren of aan de kant van Home Assistant: Instellingen › Apparaten & diensten › HA Panel › ⋮ › **Debuglogboekregistratie inschakelen**, probleem nadoen, dan **Debuglogboekregistratie uitschakelen**. Home Assistant downloadt het logbestand. Met integratie 3.0.1b8 en app 3.1b7 schakelen de displays tegelijk naar uitgebreide logging: hun log, sensorwaarden en helderheidswijzigingen komen in hetzelfde bestand.

> [!WARNING]
> Dit log komt van Home Assistant en is **niet** door HA Panel geanonimiseerd. Zoek naar IP-adressen en namen voordat je het uploadt.

## 3. Issue openen

[Nieuwe bugmelding](https://github.com/chochb/HA-Panel-Integration/issues/new?template=bug_report.yml): wat je deed, wat je verwachtte, wat er gebeurde, en sleep de bestanden erin.

## Tips

- Noteer het tijdstip: geschiedenis en log hebben tijdstempels.
- Bij weergaveproblemen helpt een foto of screenshot veel.
