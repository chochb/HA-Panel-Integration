# Sicurezza

HA Panel usa un proprio utente Home Assistant con permessi limitati, una chiave per display e adb solo quando serve.

![Livelli di sicurezza](../images/wiki/security-layers.it.svg)

## In breve

1. **Utente HA «HA Panel»:** utente normale (non amministratore), solo accesso locale. Ogni display ha il proprio token.
2. **Approvazione:** un display sconosciuto non riceve nulla finché non lo approvi in *Rilevati*.
3. **Chiave:** ogni display approvato riceve una chiave casuale; Home Assistant ne conserva solo lo SHA-256.
4. **adb:** spento nell’uso normale; aperto solo per installazioni, aggiornamenti e manutenzione remota.
5. **Rete:** l’app parla solo con il tuo Home Assistant. Internet solo per le funzioni foto e meteo che attivi.
6. **Impostazioni locali:** bloccabili sul display (solo senza connessione, con PIN o mai), vedi [Impostazioni del display](Display-Settings.it.md#local-settings-access).

> [!IMPORTANT]
> Approva solo display che hai configurato tu. Un display che si collega con un ID noto ma senza la chiave giusta viene trattenuto e segnalato.

## Casi tipici

| Se … | allora … |
|---|---|
| si collega un nuovo display | attende in *Rilevati* (nessun dispositivo, nessuna entità, nessun comando) |
| lo configuri con la procedura | chiave e token vengono assegnati prima, nessuna approvazione extra |
| revochi il suo token (profilo › token di aggiornamento) | si scollega solo quel display |
| un ID noto si collega senza chiave | riparazione *«accesso senza chiave valida»*; il display collegato resta collegato |
| rifiuti un display | non viene riproposto fino al riavvio di Home Assistant |

## Nel dettaglio

<details>
<summary>Utente Home Assistant e token</summary>

- L’integrazione crea e gestisce **un utente HA «HA Panel»**.
- Ogni display riceve il **proprio token di aggiornamento** `HA Panel: <display>` e ottiene token di accesso di breve durata tramite `/auth/token`.
- Se l’utente manca, l’integrazione lo ricrea e sposta i display al loro accesso successivo.

</details>

<details>
<summary>adb</summary>

- L’integrazione ha una propria chiave adb (`/config/.storage/hapanel_adbkey`), confermata una volta sul display
  («Consenti sempre da questo computer»).
- Nell’uso normale **l’app spegne adb**. L’integrazione lo apre solo se serve e l’app lo richiude (ripiego dopo 30
  minuti senza Home Assistant).
- Lo stato di adb si vede e si cambia in **Sistema › Manutenzione remota**.
- adb attivato a mano si richiude da solo dopo **adb si chiude dopo** (60 minuti predefiniti, 0 = resta attivo). L’interruttore mostra l’ora nell’attributo *off_at*. Installazioni e aggiornamenti non sono interessati. I display con una porta adb propria (altra app, ad es. Glassworks) non hanno limite.

</details>

<details>
<summary>Pacchetti dell’app e rete</summary>

- Gli APK vengono installati solo se lo SHA-256 in `hapanel.json` corrisponde al file, e solo dalla sorgente configurata.
- L’app usa WebSocket e REST sullo stesso URL dell’interfaccia di Home Assistant.
- Accesso a Internet facoltativo: foto del salvaschermo (Openverse, picsum, Pixabay con la tua chiave) e foto meteo.

</details>
