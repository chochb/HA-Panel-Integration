# HOMEii Music Flow

HA Panel disegna la scheda [HOMEii Music Flow](https://github.com/r11a/homeii-music-flow) (`custom:homeii-music-flow`, `custom:homeii-music-mobile`) in modo nativo, senza WebView. Come l'originale, comunica con Music Assistant tramite l'**HOMEii Flow Engine**.

## Configurazione

1. Installa la scheda e l'integrazione **HOMEii Flow Engine** in Home Assistant come al solito (HACS/Marketplace). Il display ha bisogno del motore.
2. Aggiungi la scheda alla dashboard nell'editor di HA.
3. Assegna la dashboard al display. Fatto.

## Cosa funziona in modo nativo

| Area | Nativo |
|---|---|
| Lettore | copertina, titolo, avanzamento, precedente/play/successivo, volume, muto, pulsanti ± (`mobile_volume_step_buttons`), rotella del volume (tocca la percentuale, `volume_wheel`) |
| Scorciatoie radio | fino a 5 radio preferite di Music Assistant sopra la barra inferiore (`radio_shortcuts_enabled`, attivo per impostazione predefinita); ogni display ha le proprie stazioni fissate (pressione lunga su una scorciatoia o menu di una stazione, fino a 5) – la scheda salva le stazioni fissate nel browser, che un display a parete non può leggere. Con `shortcut_scope: user` o `global` (scheda 6.3.1, Engine 1.3.1) il display usa lo stesso elenco fissato della scheda nel browser; le stazioni condivise richiedono un account amministratore. |
| Ventaglio azioni | casuale, ripeti, preferito, coda, lettori, gruppo, trasferisci; con `mobile_quick_actions` anche timer di spegnimento, testo (Music Assistant, con `lrclib_lyrics_enabled` anche lrclib.net), Queue Flow (copertine della coda, tocca per saltare), radio del brano, cronologia |
| Coda | riproduci, riproduci dopo, su/giù, rimuovi, svuota |
| Lettori | scegli lettore, volume, muto, sposta la coda qui, unisci/lascia/sciogli gruppi |
| Libreria | playlist, artisti, album, brani, radio, podcast, filtro preferiti (`mobile_library_tabs`); apri album, playlist, artista |
| Ricerca | risultati raggruppati per tipo |
| Ogni elemento | riproduci ora, riproduci dopo, aggiungi alla coda, sostituisci la coda, avvia radio, preferito |

## Non (ancora) nativo

Se uno di questi extra è **attivato** nella scheda, il display mostra un avviso *parzialmente supportato* in **Impostazioni › Riparazioni**. Ogni avviso si può ignorare singolarmente.

| Opzione | Extra |
|---|---|
| `screensaver_enabled` | salvaschermo proprio della scheda (usa il [salvaschermo di HA Panel](Screensaver.it.md)) |
| `ambient_light_enabled` | luce ambientale dai colori della copertina |
| `voice_assistant_enabled` | assistente vocale e dettatura nella scheda |
| `power_button_enabled`, `aux_button_2…4_enabled` | pulsante di accensione e pulsanti aggiuntivi |
| `hotel_mode`, `night_mode` | modalità hotel, modalità notte |
| `mobile_home_shortcut`, `mobile_show_up_next`, `mobile_cover_flow` | scorciatoia home, anteprima «a seguire», cover flow |

Non previsto: annunci (TTS) e Sendspin (browser come lettore). Tutte le altre opzioni dell'originale funzionano o non hanno effetto su un display a parete; l'elenco completo è in [Schede supportate](Cards.it.md).

<details>
<summary>Crediti</summary>

Design, opzioni e motore della scheda: [r11a/homeii-music-flow](https://github.com/r11a/homeii-music-flow). HA Panel la ridisegna solo in modo nativo; segnala i problemi specifici del display a HA Panel, non a HOMEii.

</details>
