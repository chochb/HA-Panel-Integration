# Funzioni

Cosa offre il display oltre alla plancia: hardware, assistente vocale, proxy Bluetooth e telecamera.

## Configurazione

1. Apri **HA Panel** nella barra laterale, scegli il display, sezione **Hardware**.
2. Disattiva ciò che non ti serve; le sue entità spariscono.

<!-- help:hardware -->
<a id="hardware"></a>

## Hardware

L'hardware disattivato non viene più letto e le sue entità scompaiono da HA, riducendo carico e disordine.

Un relè usato dal termostato resta bloccato. Il proxy Bluetooth inoltra i pacchetti a HA tramite ESPHome; aggiungilo poi tra i dispositivi rilevati.

Fotocamera (movimento): la fotocamera frontale rileva il movimento sul display stesso, senza salvare né inviare immagini. HA riceve solo movimento sì/no; risveglia come la prossimità.

Le righe visibili dipendono dal dispositivo: i display Shelly hanno relè, ingresso e sensori (l'X1 senza prossimità; l'X2 ha un relè, dall'app 3.4 compare solo il relè 1); NSPanel Pro Gen1 solo luce e prossimità, Gen2 anche 2 relè; i tablet luce, prossimità e fotocamera.

**Correzione temperatura** (in Sensori, dall'integrazione 3.1.1b6 e dall'app 3.3.2b7): il display si scalda da solo (elettronica, retroilluminazione), quindi il sensore integrato spesso misura troppo caldo, sull'X2 di circa 3–4 °C. Inserisci la differenza rispetto a un termometro di riferimento, ad es. −3,5 °C (da −10 a +10 °C, passi di 0,1). Il display la applica da sé: il sensore di temperatura in HA, il display e un termostato con il sensore del display vedono lo stesso valore, anche senza HA. Come entità nel dispositivo tramite l'icona a forma di occhio.

**LED dei pulsanti** (Wall Display XL, dall’integrazione 3.2.0 e dall’app 3.4): ognuno dei quattro pulsanti ha un LED, dall’alto in basso *LED pulsante 1* … *LED pulsante 4*, come interruttori in HA. Ad esempio per mostrare che una luce o l’allarme è acceso.

<!-- /help:hardware -->

<!-- help:voice -->
<a id="voice"></a>

## Assistente vocale

Il display ascolta localmente la parola di attivazione, poi invia il parlato ad Assist di HA (Impostazioni › Assistenti vocali). L'entità Assistente del display seleziona quale assistente risponde.

**Configura in Home Assistant**: subito dopo l’attivazione si apre la procedura di Home Assistant per satelliti vocali (prova la parola di attivazione, scegli assistente e voce), come *Configura assistente vocale* nella pagina del dispositivo. In seguito con **Configura …** nella scheda. Se la finestra non è ancora caricata, si apre la pagina del dispositivo.

Una sensibilità più alta rileva voci più deboli o più lontane, ma può attivarsi per errore più spesso.

**Suono**: un breve tono quando viene riconosciuta la parola di attivazione (diversi toni o nessuno) con volume proprio; **Ascolta** lo riproduce sul display.

**Indicazione visiva** (opzionale, disattivata di default): **Bordo luminoso**, **Bolla** o **Entrambi**, nel colore scelto. Mostra ascolto, elaborazione, risposta ed errore, anche sopra lo screensaver.

**In pausa**: non ascolta la parola di attivazione, niente suono né bordo luminoso, senza spegnere l’assistente vocale. Satellite, assistenti e dispositivo ESPHome restano, alla ripresa non parte nessuna configurazione; annunci e timer continuano. Pensato per modalità come *Do not disturb* (vedi [Modalità](Modes.it.md)). Come entità: interruttore *Voce in pausa* (icona occhio).

Seconda parola di attivazione: scegli un'altra parola in **Seconda parola di attivazione**. Ha sensibilità, suono, volume e colore propri, e l'entità **Assistente 2** seleziona il suo assistente (come Voice PE). Entrambe le parole sono attive insieme; le domande successive restano legate alla parola che ha avviato la conversazione.

Risposte rapide: se l’assistente trasmette la risposta in streaming (agente di conversazione LLM con un motore TTS che supporta lo streaming, ad es. Home Assistant Cloud o Piper), il display inizia a parlare dopo la prima frase invece di attendere l’intera risposta. Gli altri assistenti funzionano come prima.

Parola di attivazione personalizzata: in **Parola di attivazione personalizzata** inserisci l'indirizzo di un modello microWakeWord v2, nello stesso formato di ESPHome: il manifest (.json) con il modello .tflite accanto. Metti entrambi i file ad es. in `/config/www/wakewords/` e inserisci `/local/wakewords/hey_aether.json` (va bene anche un indirizzo http(s) completo). Il display scarica e verifica il modello una volta; poi compare con il nome del manifest come parola 1 o 2. Se non si carica, il display ascolta la parola integrata (*Okay Nabu*, parola 2 spenta) e Home Assistant mostra una riparazione con il motivo. Richiede l'app 3.3.9 o successiva. Con la voce tramite ESPHome (vedi *Tramite ESPHome* più sotto) le parole di attivazione personalizzate arrivano invece da `/config/custom_wake_words/`; HA Panel vi copia quella esistente al passaggio.

**Microfono** (dall’integrazione 3.2.1b1, qualsiasi versione dell’app): se molti comandi finiscono con *«Nessun testo riconosciuto»*, il microfono del display è troppo basso per il riconoscimento vocale. In **Microfono** Home Assistant elabora l’audio prima del riconoscimento, con le stesse impostazioni dei satelliti vocali ESPHome: **Guadagno automatico** (0–31 dB, amplifica la voce debole), **Soppressione del rumore** (disattivata fino a massima, filtra ventole o ronzii) e **Volume del microfono** (Standard, ×2 fino a ×10; nell’entità come fattore 1–10). Se la voce è semplicemente troppo bassa, alza prima il volume del microfono (ad es. da ×2 a ×4; ha risolto Int#64); troppo satura l’audio. Guadagno automatico e soppressione del rumore possono aiutare in aggiunta. Tutti e tre sono disattivati di default e valgono per entrambe le parole di attivazione. Sono disponibili anche come entità del display (icona a occhio).

**Tramite ESPHome** (dall'integrazione 3.2.2 e dall'app 3.4.2): con l'assistente vocale attivo il display è anche un dispositivo ESPHome (lo stesso del proxy Bluetooth, collegato al dispositivo HA Panel tramite MAC). Appena Home Assistant lo aggiunge in *Impostazioni › Dispositivi e servizi › ESPHome*, la voce passa dalla via standard ESPHome, come su Voice PE: il dispositivo ESPHome riceve il satellite, **Parola di attivazione** 1 e 2, **Assistente** 1 e 2, il rilevamento di fine parlato e l'elenco dei timer. Le parole personalizzate arrivano allora da `/config/custom_wake_words/` (manifesto .json e .tflite con lo stesso nome, letti all'avvio di Home Assistant) e si scelgono come quelle integrate. HA Panel passa da solo: il suo satellite e le entità assistente spariscono e i loro ID entità vanno alle entità ESPHome (le automazioni continuano a funzionare), assistenti e parole vengono ripresi, l'area passa al dispositivo ESPHome se non ne ha una, e una parola personalizzata da `/config/www` viene copiata in `/config/custom_wake_words/` (una riparazione chiede un riavvio). Le altre entità ESPHome (parole di attivazione, rilevamento di fine parlato, proxy Bluetooth, elenco timer) ricevono lo stesso inizio di ID entità delle entità HA Panel, e le parole di attivazione impostate in HA Panel restano. Suono, indicazione e microfono restano in questa scheda; **Apri dispositivo ESPHome** porta al resto. Il dispositivo ESPHome ha anche l'interruttore **Bluetooth proxy** e la scheda **Configura** di Home Assistant; **Configura** nelle info del dispositivo (anche in quello HA Panel) apre questa barra laterale con il display. Per tornare indietro disattiva la voce ESPHome: HA Panel riprende satellite e assistenti con i vecchi ID entità. Fallo prima di installare un'integrazione precedente alla 3.2.2.

**Verifica della parola di attivazione** (dall'app 3.4.5 e Home Assistant 2026.12, solo con voce tramite ESPHome): quando Home Assistant controlla la parola di attivazione una seconda volta (Impostazioni › Sistema › Labs › *Next-generation voice*; HA installa a questo scopo l'app *Voice Support*), il display invia anche gli ultimi 1,5 s di audio. Il suono e il bagliore arrivano solo quando HA ha accettato la parola (di solito dopo circa 0,4 s); se HA la rifiuta, il display continua ad ascoltare in silenzio. HA verifica solo se tutte le parole di attivazione scelte hanno un verificatore (per ora *Okay Nabu*, *Hey Jarvis* e *Hey Mycroft*, non le parole personalizzate); altrimenti tutto resta come prima. Con l'app 3.4.5, dopo aver cambiato una parola di attivazione Home Assistant poteva restare allo stato precedente (ancora nessuna verifica, oppure **Parola di attivazione 2** su "nessuna"); dall'app 3.4.6 il cambio vale subito. Grazie a @slawekwawrzyniak-glitch ([#85](https://github.com/chochb/HA-Panel/pull/85)).

**Timer vocali** (dall’integrazione 3.2.0 e dall’app 3.4): di’ ad es. *«Imposta un timer di 10 minuti»*. I timer attivi appaiono come attività live (dall’app 3.4.6), come quelle del servizio di notifica: barra sotto l’intestazione o badge live secondo l’impostazione del display (anche sullo screensaver), con nome, conto alla rovescia e avanzamento; scorrendo via si richiude, il timer continua. Alla fine di un timer l’integrazione mostra una notifica live su quel display (senza pulsanti; toccarla o scorrerla la conferma su tutti i display); su richiesta il bordo dello schermo pulsa in arancione. Toccando un timer in corso compaiono *+5 min*, *Tempo rimanente …*, *Pausa*/*Riprendi* e *Ferma* (app 3.4.6, integrazione 3.2.7); il suono di fine si imposta per display (spento, suono di sistema, sveglia, suoni della parola di attivazione). Altro: [Notifiche › Timer vocali](Notifications.md#voice-timers).

<!-- /help:voice -->
