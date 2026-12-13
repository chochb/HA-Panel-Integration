# Funzioni

Cosa offre il display oltre alla plancia: hardware, assistente vocale, proxy Bluetooth e telecamera.

## Configurazione

1. Apri **HA Panel** nella barra laterale, scegli il display, sezione **Funzioni**.
2. Disattiva ciò che non ti serve; le sue entità spariscono.

<!-- help:hardware -->
<a id="hardware"></a>

## Hardware

L'hardware disattivato non viene più letto e le sue entità scompaiono da HA, riducendo carico e disordine.

Un relè usato dal termostato resta bloccato. Il proxy Bluetooth inoltra i pacchetti a HA tramite ESPHome; aggiungilo poi tra i dispositivi rilevati.

Fotocamera (movimento): la fotocamera frontale rileva il movimento sul display stesso, senza salvare né inviare immagini. HA riceve solo movimento sì/no; risveglia come la prossimità.

Le righe visibili dipendono dal dispositivo: i display Shelly hanno relè, ingresso e sensori; NSPanel Pro Gen1 solo luce e prossimità, Gen2 anche 2 relè; i tablet luce, prossimità e fotocamera.

<!-- /help:hardware -->

<!-- help:voice -->
<a id="voice"></a>

## Assistente vocale

Il display ascolta localmente la parola di attivazione, poi invia il parlato ad Assist di HA (Impostazioni › Assistenti vocali). L'entità Assistente del display seleziona quale assistente risponde.

Una sensibilità più alta rileva voci più deboli o più lontane, ma può attivarsi per errore più spesso.

**Suono**: un breve tono quando viene riconosciuta la parola di attivazione (diversi toni o nessuno) con volume proprio; **Ascolta** lo riproduce sul display.

**Indicazione visiva** (opzionale, disattivata di default): **Bordo luminoso**, **Bolla** o **Entrambi**, nel colore scelto. Mostra ascolto, elaborazione, risposta ed errore, anche sopra lo screensaver.

Seconda parola di attivazione: scegli un'altra parola in **Seconda parola di attivazione**. Ha sensibilità, suono, volume e colore propri, e l'entità **Assistente 2** seleziona il suo assistente (come Voice PE). Entrambe le parole sono attive insieme; le domande successive restano legate alla parola che ha avviato la conversazione.

<!-- /help:voice -->
