# Sonoff NSPanel Pro

HA Panel funziona su NSPanel Pro 86 e 120 (Gen1) e sull’86 Gen2. eWeLink continua in background per Zigbee e Matter.

## Configurazione

1. **Attiva adb sul pannello:**
   - Gen1: app eWeLink › impostazioni del pannello › tocca 8 volte l’**ID dispositivo** (modalità sviluppatore) › attiva ADB.
   - Gen2 / firmware recente: sul pannello *Impostazioni › Info*, tocca le info del dispositivo finché compare **Enable ADB**.
2. Home Assistant: Impostazioni › Dispositivi e servizi › HA Panel › **Aggiungi dispositivo** › indirizzo IP del pannello.
3. Segui la procedura (plancia, funzioni, autotest). L’app diventa la schermata iniziale.

> [!WARNING]
> Il firmware originale accetta adb **senza conferma**. Tieni il pannello in una rete fidata. Su Gen1, secondo Sonoff,
> attivare adb fa decadere il supporto in garanzia e gli aggiornamenti firmware.

## Casi tipici

| Se … | allora … |
|---|---|
| si sveglia da solo troppo spesso | alza la **Soglia di prossimità** (entità numerica, predefinito 20, 5–500) |
| non si sveglia quando ti avvicini | abbassa la **Soglia di prossimità** |
| vuoi tornare a eWeLink | *Sistema › Manutenzione remota* › **Passa a eWeLink** |
| eWeLink/MQTT deve tenere i relè del Gen2 | deseleziona i relè in *Hardware* |
| segnali un problema | pagina del dispositivo › ⋮ › **Scarica diagnostica** e allega il file |

## Nel dettaglio

<details>
<summary>Modelli</summary>

| Modello | Stato |
|---|---|
| NSPanel Pro 86 (Gen1, 480×480, Android 8.1) | ✅ sensore di luce, avvicinamento, luminosità, schermo spento/acceso; niente relè |
| NSPanel Pro 120 (Gen1, 750×1334) | ✅ come l’86; spegnimento immediato e risveglio al tocco |
| NSPanel Pro 86 Gen2 (RK3326-S, Android 11, 2 relè) | ✅ profilo proprio; 2 interruttori relè **sperimentali** (via adb) |

Testato dagli utenti su dispositivi reali ([#15](https://github.com/chochb/HA-Panel/issues/15)).

</details>

<details>
<summary>Cosa cambia l’integrazione sul pannello</summary>

- Sospensione dello schermo di Android disattivata (un Gen1 non si risveglia più al tocco dopo che Android ha spento lo schermo).
- Il diritto «blocca schermo» (amministratore del dispositivo, solo *force-lock*) perché HA Panel possa spegnere subito lo schermo.
  La disinstallazione dall’integrazione lo restituisce per primo; a mano: *Impostazioni Android › Sicurezza › App di amministrazione*.

</details>

<details>
<summary>Avvicinamento e rapporto hardware</summary>

- Il sensore di avvicinamento misura la luce riflessa, non una distanza. HA Panel impara il livello a riposo e considera
  «vicino» quando il valore sale della **Soglia di prossimità**. La diagnostica mostra il livello a riposo attuale.
- Il file di diagnostica contiene il rapporto hardware: dati di build Android, sensori, nodi retroilluminazione/LED/GPIO/input
  e app iniziali. Niente indirizzi IP o MAC, chiavi o token.

</details>
