# Display ESP (sperimentale)

HA Panel funziona anche sui display touch ESP32. Ricevono il firmware **HA Panel ESP** (ESPHome + LVGL); l'integrazione traduce una dashboard esistente in riquadri e la invia al display. Non c'è un editor di dashboard separato.

> [!WARNING]
> Sviluppo iniziale: testato solo su un display virtuale. Scheda prevista: Guition ESP32-S3-4848S040 (480 × 480).

## Configurazione

1. Installare il firmware HA Panel ESP e aggiungere il display in Home Assistant (ESPHome).
2. Dispositivo ESPHome › **Configura** › attivare **Consenti al dispositivo di eseguire azioni di Home Assistant** (serve per i tocchi).
3. Barra laterale **HA Panel** › **Display ESP** › scegliere **Dashboard** e **Vista** (*Tutte le viste* = ogni vista diventa pagine da scorrere).

## Cosa viene trasferito

| Dashboard | Sul display |
|---|---|
| Schede riquadro, entità, pulsante, luce, sensore … e schede personalizzate con `entity` | un riquadro |
| Schede entità e glance | un riquadro per riga, il titolo come intestazione |
| Scheda intestazione | intestazione a tutta larghezza |
| Griglia, pila verticale/orizzontale, condizionale | le loro schede |
| Tutto il resto (markdown, grafici, immagini …) | elencato in **Non trasferito** |

Luci e interruttori si commutano con un tocco; le luci dimmerabili hanno un cursore (due colonne). Scene e script partono con un tocco. Le altre entità mostrano il loro stato. Le modifiche alla dashboard arrivano da sole sul display.

## Regolare solo per il display ESP

In **Regola riquadri**, per entità: **larghezza**, **nome** o **nascondi**. La dashboard resta invariata. I riquadri nascosti sono elencati in **Nascosti** (**Mostra di nuovo**). Toccare un riquadro nell'**Anteprima** porta alla sua riga.
