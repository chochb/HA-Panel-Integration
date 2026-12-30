# App originale e disinstallazione

Puoi tornare in qualsiasi momento all’app originale del dispositivo, disinstallare HA Panel o ripristinare un display Shelly.

![App originale o HA Panel](../images/wiki/switch-back.it.svg)

## Tornare indietro

![Area Sistema in HA Panel](../images/wiki/stargate-setup.it.jpg)

1. Apri **HA Panel** nella barra laterale, scegli il display, sezione **Sistema**.
2. Card *Lasciare il dispositivo*, riga *Passa a …* (es. *Passa a Shelly Stargate*, *Passa a eWeLink*): tocca **Cambia**. L’app originale diventa la schermata iniziale; HA Panel resta installato e a riposo. Per tornare: **Passa a HA Panel**.
3. Rimuovere HA Panel: card *Lasciare il dispositivo*, **Disinstalla** oppure, solo Shelly, **Ripristino impostazioni di fabbrica** (vedi sotto).

> [!NOTE]
> C’è sempre esattamente un’app come schermata iniziale. HA Panel e l’app originale non girano mai affiancate in primo piano.

## Casi tipici

| Se … | allora … |
|---|---|
| vuoi riprovare l’app originale | **Passa a …**: reversibile, le impostazioni restano |
| non vuoi più HA Panel su questo dispositivo | **Disinstalla** (card *Lasciare il dispositivo*): le impostazioni restano per dopo |
| un display Shelly deve tornare come nuovo | **Ripristino impostazioni di fabbrica**: disinstalla + reset Shelly, il Wi-Fi si perde |
| automazioni usano entità HA Panel mentre gira Shelly | la riparazione *«&lt;display&gt; usa Shelly Stargate»* le elenca |

## Nel dettaglio

<!-- help:remote-maintenance -->
<details><summary>Manutenzione remota</summary>
<a id="remote-maintenance"></a>

adb è l'accesso di manutenzione via rete. HA Panel lo attiva brevemente per installazione e aggiornamenti e poi lo disattiva.

HA Panel resta installato e a riposo. Puoi tornare indietro qui in qualsiasi momento; adb resta attivo per questo. Disinstalla rimuove completamente l'app (Lasciare il dispositivo).

</details>
<!-- /help:remote-maintenance -->

<details>
<summary>App originale per dispositivo</summary>

| Dispositivo | App originale | Ripristino di fabbrica |
|---|---|---|
| Shelly Wall Display | app Shelly (Stargate) | ✅ tramite Shelly |
| Sonoff NSPanel Pro | eWeLink (continua in background per Zigbee/Matter) | – |
| Tablet Android e altri pannelli | HA Companion App se installata, altrimenti la schermata iniziale precedente | – |

</details>

<details>
<summary>Cosa fa il passaggio nel dettaglio</summary>

- HA Panel non avvia nulla e tiene adb attivo per poter tornare, anche dopo i riavvii.
- Solo Shelly: il dispositivo HA Panel in HA viene disattivato, la voce Shelly attivata, gli ID entità adottati durante
  l’installazione tornano alle entità Shelly, e una riparazione elenca automazioni ecc. che usano entità HA Panel senza
  corrispondente Shelly.
- **Passa a HA Panel** annulla tutto.

</details>

<details>
<summary>Disinstallazione e ripristino di fabbrica</summary>

- **Disinstalla:** come tornare indietro, e in più: l’app viene rimossa dal dispositivo e il dispositivo da HA Panel. Le
  impostazioni (termostato, assistente vocale, funzionalità, display) restano e tornano con una nuova installazione. Puoi
  anche eliminare il dispositivo dalla sua pagina in HA. Sull’NSPanel Pro viene prima restituito il diritto di blocco
  (amministratore del dispositivo).
- **Ripristino di fabbrica (solo Shelly):** disinstalla, poi `Shelly.FactoryReset` tramite Stargate. Il display perde il
  Wi-Fi e tutte le impostazioni e va riconfigurato nell’app Shelly.

</details>
