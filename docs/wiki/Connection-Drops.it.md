# Interruzioni di connessione

HA Panel controlla in background la connessione di ogni display a Home Assistant. Se un display perde la connessione più volte, compare una **riparazione** in *Impostazioni › Sistema › Riparazioni*, con la causa probabile e cosa puoi fare. Nessuna notifica, al massimo una riparazione per display.

## Quando compare la riparazione?

- Da **5 interruzioni in 24 ore** su un display.
- Scompare da sola quando sono meno di 3 in 24 ore.
- **I riavvii di Home Assistant non contano** (tutti i display si riconnettono, è normale), né le installazioni o gli aggiornamenti dell'app.
- La riparazione mostra lo schema e le ultime interruzioni con ora, durata, causa e motivo.

## Cause probabili

HA Panel deduce la causa dallo schema delle interruzioni. Non può vedere dentro il tuo Wi-Fi: il risultato è un indizio, non una prova.

| Schema | Causa probabile | Consiglio |
|---|---|---|
| Poco dopo l'accensione dello schermo (entro 60 s) | Risparmio energetico Wi-Fi a schermo spento (es. Shelly Wall Display X2i) | Tenere aggiornata l'app (dalla 3.4.2 HA Panel controlla la connessione subito dopo il risveglio); controllare l'access point vicino |
| App precedente alla 3.4.2 | Problema noto al risveglio | Installare l'aggiornamento dell'app |
| Più display contemporaneamente | Rete (router, access point, switch) o Home Assistant occupato | Registro di router/access point, backup/aggiornamenti in HA, alimentazione della rete |
| Access point diverso dopo l'interruzione (app 3.4.11 o successiva) | Roaming tra due access point | Controllare il Wi-Fi al display, ridurre la potenza dell'access point più lontano, roaming veloce/band steering disattivato come prova |
| Segnale Wi-Fi debole (sotto −75 dBm) | Ricezione Wi-Fi al display | Access point più vicino o aggiuntivo, i 2,4 GHz arrivano più lontano |
| L'app si è bloccata o riavviata | Arresto anomalo | Scaricare la diagnostica e [segnalare il problema](Reporting-Issues.md) |
| App o display riavviati (HA ha perso la connessione, l'app non ha segnalato interruzioni dopo) | Arresto, riavvio manuale, reinstallazione, blackout | Riavviato da te? Ignora la riparazione. Altrimenti diagnostica + [segnala](Reporting-Issues.md) |
| Nessuno schema | sconosciuta | Controllare segnale Wi-Fi e alimentazione; diagnostica + segnalazione se continua |

## Dove vedere le interruzioni

- **Diagnostica del display** (*Impostazioni › Dispositivi e servizi › HA Panel › display › Scarica diagnostica*): la sezione *connections* elenca ogni interruzione degli ultimi 7 giorni con ora, motivo, durata, secondi dopo l'accensione, segnale Wi-Fi e causa probabile.
- Sensore **Connesso** del display: attributi *disconnects_24h* e *disconnect_cause*, oltre a *last_disconnect*, *last_disconnect_reason* e *last_disconnect_offline_s*.

> [!NOTE]
> I secondi dopo l'accensione e il segnale Wi-Fi arrivano dall'app (dalla 3.4.10). Con app più vecchie HA Panel riconosce meno bene le interruzioni al risveglio.
