# Funzioni

Ciò che il display offre oltre alla plancia: hardware (relè, sensori, tasti), assistente vocale, proxy Bluetooth e telecamera.

## Configurazione

![Area Hardware in HA Panel](../images/wiki/hardware-setup.it.jpg)

1. **HA Panel** › display › area **Hardware e presenza**, card *Relè e ingressi*, *Sensori e fotocamera*, *Bluetooth*.
2. **Relè e ingressi**: disattivare ciò che non è collegato; le sue entità spariscono.
3. **Sensori e fotocamera**: luce, prossimità, temperatura (con correzione), telecamera sui tablet.
4. **Bluetooth**: proxy Bluetooth; poi aggiungere il dispositivo ESPHome che HA rileva.
5. **Lettore musicale (Sendspin)**: il display diventa un lettore in Music Assistant.

![Area Assistente vocale in HA Panel](../images/wiki/voice-setup.it.jpg)

1. **HA Panel** › display › area **Assistente vocale**.
2. **Generale**: attivarlo; si apre la configurazione di Home Assistant (assistente, voce, prova della parola di attivazione). Scegliere la **Parola di attivazione** e, a scelta, una **Seconda parola di attivazione**.
3. **Rilevamento**: sensibilità e suono quando la parola viene sentita (**Ascolta** lo riproduce). **Suono dopo aver parlato** (spento di serie) dà un breve suono sul display appena hai finito di parlare, così sai che l’assistente è al lavoro.

## Casi tipici

| Voglio … | Impostazione |
|---|---|
| che la temperatura integrata corrisponda al mio termometro | **Correzione temperatura** in *Sensori*, p. es. −3,5 °C |
| che l’ingresso SW commuti il relè 1 | area *Gesti e tasti* › ingresso › *Commuta entità* |
| che un LED di un tasto dell’XL mostri l’allarme inserito | commutare *LED pulsante n* in un’automazione |
| che la voce non reagisca di notte | *In pausa*, meglio nella modalità *Sonno* |
| risposte e timer su un altoparlante (HomePod, Sonos, Music Assistant) | scheda *Uscita*: **Altoparlante**, poi *Risposte vocali e annunci*; scheda *Timer*: *Fine timer su* |
| sentire che la mia frase è arrivata mentre la risposta richiede ancora un attimo (soprattutto con altoparlante) | **Suono dopo aver parlato** (scheda *Rilevamento*); viene sempre dal display |
| troppo spesso «nessun testo riconosciuto» | **Volume del microfono** da 2× a 4× (scheda *Microfono*) |
| che le risposte inizino prima | un assistente in streaming (LLM + TTS in streaming, p. es. HA Cloud o Piper) |
| «Imposta un timer pasta di 8 minuti» | funziona appena la voce è attiva, vedi [Timer](Notifications.it.md#timers) |

## Nel dettaglio

<!-- help:hardware -->
<details><summary>Hardware</summary>
<a id="hardware"></a>

L’hardware disattivato non viene più letto e le sue entità spariscono da HA: meno carico e meno confusione. Un relè usato dal termostato resta bloccato. Ogni riga mostra a cosa serve ora la funzione (ad es. il sensore di luce regola la luminosità, tasti assegnati).

Le righe dipendono dal dispositivo: i display Shelly hanno relè, ingresso e sensori (X1 senza prossimità, X2 un relè); NSPanel Pro Gen1 luce e prossimità, Gen2 anche 2 relè; tablet luce, prossimità e telecamera.

**Correzione temperatura**: il display si scalda da solo, il sensore integrato spesso segna troppo caldo (X2 circa 3–4 °C). Inserire la differenza rispetto a un termometro di riferimento; HA, il display e il termostato usano il valore corretto.

**Telecamera (movimento)**: la telecamera frontale rileva il movimento sul display stesso, senza salvare né inviare immagini. HA riceve solo movimento sì/no; riattiva come la prossimità.

</details>
<!-- /help:hardware -->

<!-- help:voice -->
<details><summary>Assistente vocale</summary>
<a id="voice"></a>

Il display ascolta localmente la parola di attivazione, poi invia il parlato a HA Assist (Impostazioni › Assistenti vocali). L’entità *Assistente* del display sceglie quale assistente risponde.

Una sensibilità maggiore sente voci più basse o lontane, ma si attiva più spesso per errore. *In pausa* ferma ascolto, suono e luce senza spegnere la voce; annunci e timer continuano.

**Altoparlante** (scheda *Uscita*): risposte vocali e annunci su un lettore multimediale al posto del display, o in aggiunta. Le domande successive funzionano: il display torna ad ascoltare appena l’altoparlante ha finito. Vale per la voce tramite HA Panel e tramite ESPHome. Se l’altoparlante non è raggiungibile, il display riproduce la risposta. Sui lettori Music Assistant il **suono di preavviso** (circa 2 s) si può disattivare, del tutto con *Mai* o con *Non per le risposte vocali* solo per le risposte vocali: le risposte iniziano prima, gli annunci mantengono il suono. La fine dei timer ha una riga propria *Suono prima della fine del timer* nella scheda *Timer*.

</details>
<!-- /help:voice -->

<details>
<summary>Seconda parola di attivazione, parole personalizzate</summary>

La **Seconda parola di attivazione** ha sensibilità, suono, volume e colore propri; l’entità **Assistente 2** sceglie il suo assistente (come Voice PE). Entrambe sono attive insieme; le domande successive restano con la parola che ha iniziato.

**Parola di attivazione personalizzata**: l’indirizzo di un modello microWakeWord v2 (manifest `.json` con il `.tflite` accanto), p. es. file in `/config/www/wakewords/` e l’indirizzo `/local/wakewords/hey_aether.json`. Il display lo scarica e lo verifica una volta. Se non si carica, usa *Okay Nabu* e HA mostra una riparazione. Con la voce via ESPHome, le parole personalizzate vengono da `/config/custom_wake_words/`.

</details>

<details>
<summary>Microfono, indicazione visiva</summary>

**Microfono**: Home Assistant può elaborare l’audio prima del riconoscimento, come sui satelliti ESPHome: **Guadagno automatico** (0–31 dB), **Soppressione del rumore** e **Volume del microfono** (Predefinito, 2× … 10×). Se la voce è troppo bassa, alzare prima il volume (2×–4×); troppo distorce. Tutto spento di default, per entrambe le parole.

**Indicazione visiva** (spenta di default): **Bordo luminoso**, **Bolla** o **Entrambi** nel colore scelto; mostra ascolto, elaborazione, risposta ed errore, anche sopra il salvaschermo.

</details>

<details>
<summary>Voce via ESPHome</summary>

Con l’assistente vocale attivo, il display è anche un dispositivo ESPHome (lo stesso del proxy Bluetooth). Quando HA lo ha aggiunto in *Impostazioni › Dispositivi e servizi › ESPHome*, la voce funziona nel modo standard ESPHome, come su Voice PE: il dispositivo ESPHome riceve il satellite, le parole di attivazione 1 e 2, gli assistenti 1 e 2, il rilevamento di fine parlato e l’elenco dei timer.

HA Panel passa da solo: il proprio satellite e le entità assistente vengono rimossi e i loro ID passano alle entità ESPHome (le automazioni continuano a funzionare), parole e assistenti vengono ripresi, e una parola personalizzata viene copiata in `/config/custom_wake_words/` (una riparazione chiede un riavvio). Suono, indicazione e microfono restano in HA Panel; **Apri dispositivo ESPHome** porta al resto. Per tornare indietro, disattivare la voce ESPHome.

**Verifica della parola di attivazione** (Home Assistant 2026.12, *Impostazioni › Sistema › Labs › Next-generation voice*): il display invia anche gli ultimi 1,5 s di audio; segnale e luce arrivano solo quando HA ha accettato la parola. Funziona se ogni parola scelta ha un verificatore (*Okay Nabu*, *Hey Jarvis*, *Hey Mycroft*). Grazie a @slawekwawrzyniak-glitch ([#85](https://github.com/chochb/HA-Panel/pull/85)).

</details>

<details>
<summary>LED dei tasti (Wall Display XL)</summary>

Ognuno dei quattro tasti ha un LED, *LED pulsante 1* … *LED pulsante 4* (dall’alto in basso), come interruttori in HA, p. es. per mostrare che una luce o l’allarme è attivo.

</details>

<details><summary>Lettore musicale (Sendspin)</summary>

Dall’app 3.4.11b2 e dall’integrazione 3.3.3b3 il display può riprodurre musica da [Music Assistant](https://www.music-assistant.io/) come lettore **Sendspin**, in sincronia con gli altri lettori Sendspin.

1. **HA Panel** › display › area **Hardware e presenza** › card *Lettore musicale (Sendspin)* › **Lettore musicale** attivo.
2. Il display trova Music Assistant da solo. Altrimenti inserisci l’indirizzo in **Server**, ad es. `192.168.1.5:8927`.
3. **Associazione:** in Music Assistant scegli *Associa* sul nuovo lettore e inserisci il **token di associazione** mostrato nella scheda (pulsante *Copia*). Oppure attiva **Consenti senza associazione**: qualsiasi server Sendspin della rete potrà usare il display.
4. Il lettore compare in Music Assistant (e come `media_player` in HA) con il nome del display.

Mentre l’assistente vocale ascolta o risponde, la musica è silenziata e poi torna. Il lettore usa poca memoria (circa 17 MB in più a riposo) e non trattiene il focus audio quando non suona nulla. Stato sul display: *Impostazioni › Connessione › Lettore musicale*.

</details>
