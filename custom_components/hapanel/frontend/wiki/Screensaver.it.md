# Salvaschermo

Quando nessuno tocca il display, mostra un orologio, foto o una pagina della plancia. Un tocco riporta la plancia.

![Salvaschermo con orologio, appuntamenti, meteo e riproduzione](../images/wiki/a/a-saver.webp)

1. **Orologio**, qui analogico; si imposta in *Contenuti › Orologio*.
2. **Appuntamenti e attività**: appuntamenti e attività aperte dai calendari e dalle liste scelti.
3. **Meteo** con la data; lo stesso meteo sceglie la foto adatta.
4. **Riproduzione**: cosa sta suonando ora, con la copertina.
5. **Foto** sullo sfondo, qui una foto meteo. In alternativa: nero o una vista della plancia.

## Configurazione

![Area Salvaschermo in HA Panel](../images/wiki/saver-setup.it.jpg)

1. **HA Panel** nella barra laterale di HA › scegliere il display › area **Salvaschermo**.
2. Attivare il **Salvaschermo**.
3. Scegliere lo **Sfondo**: **Nero**, **Foto** o **Vista della plancia**. Quando parte e quanto è luminoso: **Schermo**.
4. **Anteprima › Guarda** fa costruire il salvaschermo in background al display e invia un’immagine. Non viene salvato nulla.

![Scheda Contenuti dell’area Salvaschermo](../images/wiki/saver-content.it.jpg)

Cosa mostra si imposta nella scheda **Contenuti**: toccare **Modifica** su una riga per **Orologio**, **Meteo**, **Info**, **Riproduzione**, **Appuntamenti e attività**.

## Casi tipici

| Voglio … | Impostazione |
|---|---|
| il meteo di fuori come immagine | *Foto* › Foto › **Meteo**, *Meteo animato* attivo |
| loop video tranquilli come un salvaschermo TV | Foto › **Ambiente** (chiave Pixabay gratuita) |
| foto di natura o città | Foto › **Soggetto** (chiave Pixabay gratuita) |
| le mie foto (media di HA, Immich, Google Photos) | Foto › **Personali** › cartelle multimediali |
| telecamere a riposo | Foto › **Entità immagine** (fino a 8, a rotazione o a griglia) |
| appuntamenti e attività | Contenuti › **Appuntamenti e attività** |
| copertina grande e comandi mentre suona la musica | Contenuti › **Riproduzione** › *Vista grande* › *Vista «In riproduzione»* |
| il salvaschermo da un’automazione | `switch.<display>_screensaver` acceso (mantenuto, vedi [Controllo dello schermo](Screen.md)) |

Sul salvaschermo: scorrere a sinistra/destra = foto successiva/precedente, in alto = plancia, in basso = schermo spento, doppio tocco = pausa. Si cambia in **Tocco e scorrimento nello screensaver**.

## Nel dettaglio

<!-- help:screensaver -->
<details><summary>Salvaschermo</summary>
<a id="screensaver"></a>

Dopo l'attesa il salvaschermo sostituisce la plancia. *Sfondo*: **Nero** (orologio e info su nero), **Foto** (orologio e info su foto) o una **Vista della plancia** attenuata. Un tocco riporta alla plancia.

*Meteo* vale per tutto il salvaschermo: info meteo, foto meteo e meteo animato. *Meteo animato* mostra il meteo dietro un vetro. *Anteprima › Guarda* fa costruire il salvaschermo in modo invisibile e invia un'immagine; *Tutte le foto* mostra le foto tra cui sceglie.

Quando parte il salvaschermo, quanto è luminoso e quando lo schermo si spegne dopo: area **Schermo**.

</details>
<!-- /help:screensaver -->

<!-- help:photos -->
<details><summary>Foto</summary>
<a id="photos"></a>

![Scheda Foto](../images/wiki/saver-photos.it.jpg)

Le foto vengono da **una** fonte:

| Fonte | Mostra |
|---|---|
| Meteo | foto adatte al tempo attuale (foto HA Panel o Pixabay), a scelta con meteo animato |
| Soggetto | foto Pixabay sui temi scelti: natura, paesaggio, montagne, mare, bosco, fiori, città, cielo |
| Personali | cartelle multimediali di HA (anche Immich o Google Photos tramite HA); URL immagine in *Foto* |
| Entità immagine | fino a 8 entità `image.` / `camera.`, a rotazione o a griglia |
| Ambiente | loop video e/o immagini fisse (nuvole, mare, bosco, montagne, riprese aeree, cielo stellato, spazio, cascata) |

**Cambio immagine**: dopo un tempo, al cambio del momento della giornata, al cambio del meteo, combinabili liberamente. Senza attivatore resta la prima foto. **Anteprima › Tutte le foto** mostra le foto tra cui sceglie il display, con il motivo (meteo, momento, stagione, soggetto).

</details>
<!-- /help:photos -->

<!-- help:contents -->
<details><summary>Contenuti</summary>
<a id="contents"></a>

Una riga per contenuto con riepilogo; **Modifica** apre le impostazioni: *Orologio*, *Meteo*, *Info* (entità informative), *Riproduzione*, *Appuntamenti e attività*. I lettori multimediali compaiono solo durante la riproduzione.

*Attività live* mostra timer e processi in corso anche nel salvaschermo (*Una riga*, *Icona della modalità*). *Modalità e utente* indica se il simbolo di *Utenti e modalità › Sul display* compare nel salvaschermo; si imposta lì (*Modifica* apre la scheda *Salvaschermo*: mostra, posizione, collocazione, dimensione, tocco). *Posizione e dimensione › Ripristina* ripristina il predefinito. *Protezione burn-in* sposta il contenuto ogni minuto (solo OLED).

</details>
<!-- /help:contents -->

<!-- help:touch -->
<details><summary>Tocco e scorrimento nello screensaver</summary>
<a id="touch"></a>

*Gesti* (predefiniti): scorrere a sinistra/destra = foto successiva/precedente, su = dashboard, giù = schermo spento, doppio tocco = pausa. Ora sono nell’elenco comune dei gesti: **Scorrimento e doppio tocco › Gesti e tasti**. Lì il salvaschermo ha tutte le azioni (anche vista, entità, script) e scorrimenti con 2 o 3 dita; «Solo evento» segnala il gesto con il suo nome all’entità *Gesto*.

*Tocco sul meteo*, *Tocco sulla riproduzione* e *Tocco su attività live* stabiliscono cosa fa un tocco su quel contenuto. Un tocco altrove termina il salvaschermo.

</details>
<!-- /help:touch -->

<details>
<summary>Meteo animato dietro il vetro</summary>

![Livelli da dietro a davanti](../images/wiki/help/glass.it.svg)

Con la fonte *Meteo* (anche *Ambiente*, senza rifrazione) l’immagine è composta da quattro livelli: **foto** (tinta secondo il meteo) › **meteo in profondità** (pioggia, neve, fulmini, nebbia, sole, stelle) › **vetro** con gocce, cristalli o polvere › **orologio e info**.

| | | |
|---|---|---|
| ![Soleggiato](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/sunny.webp) Soleggiato | ![Parzialmente nuvoloso](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/partlycloudy.webp) Parzialmente nuvoloso | ![Nuvoloso](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/cloudy.webp) Nuvoloso |
| ![Pioggia](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/rainy.webp) Pioggia | ![Acquazzone](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/pouring.webp) Acquazzone | ![Temporale](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/lightning-rainy.webp) Temporale |
| ![Neve](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/snowy.webp) Neve | ![Grandine](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/hail.webp) Grandine | ![Nebbia](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/fog.webp) Nebbia |
| ![Ventoso](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/windy.webp) Ventoso | ![Notte serena](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/clear-night.webp) Notte serena |  |

I display deboli (Android 8, p. es. Shelly X2) disegnano metà delle particelle. Le foto del repository che mostrano già gocce su un vetro vengono saltate mentre gira l’animazione.

</details>

<details>
<summary>Momento della giornata e foto personali</summary>

![Fasi della giornata](../images/wiki/help/phases.it.svg)

La giornata segue il sole in 6 fasi: notte, alba, sorgere del sole, giorno, tramonto, crepuscolo. Con *Al cambio del momento della giornata* le foto cambiano con la fase.

**Foto personali per momento**: metterle in sottocartelle (un livello) o dare ai file una parola di fase, p. es. `Sunrise`, `Day`, `Sunset`, `Night` (funzionano anche le parole nelle altre lingue del pannello; *Morning* = sorgere, *Evening* = tramonto). Le fasi mancanti ricadono su quella più ampia, poi sulle foto senza parola di fase.

**Stagione e regione** (Pixabay, attivo per impostazione predefinita): niente neve d’estate, niente palme in Europa centrale; invertito nell’emisfero sud. **L’immagine attuale non va bene** nasconde per sempre una foto Pixabay. Le foto HA Panel sono CC0 ([crediti](https://github.com/chochb/HA-Panel/blob/main/weather/CREDITS.md)).

**Ambiente**: *Contenuto* misto, video o immagini fisse; *Segui il meteo* sceglie scene per il meteo e il momento attuali; *Qualità video* Automatica = 720p sui display deboli, altrimenti 1080p. HA scarica i file una volta (fino a 1,5 GB) e li serve da sé.

</details>

<details>
<summary>Orologio</summary>

| Impostazione | Opzioni |
|---|---|
| Stile | digitale, analogico, a palette, da parete, orologio a parole (tedesco/inglese), orologio M3, clock-weather, grande e in grassetto con il colore della foto, minimale impilato |
| Aspetto | carattere (sistema, sottile, serif, monospace, stretto, arrotondato), colore (automatico o fisso), secondi, data |

</details>

<details>
<summary>Meteo e stazione meteo</summary>

Contenuti › **Meteo**: l’entità meteo per foto, animazione e previsioni. A scelta, i sensori della propria **stazione meteo**:

| Sensore | Effetto |
|---|---|
| Temperatura | sostituisce la temperatura del servizio |
| Umidità | mostrata accanto |
| Pioggia | corregge la condizione: asciutto → nuvole invece di pioggia; pioggia → pioggia (sensore binario o intensità come mm/h, non un totale giornaliero) |

Finché un sensore non è disponibile, vale l’entità meteo.

</details>

<details>
<summary>Appuntamenti e attività</summary>

Qualsiasi numero di calendari e liste di attività per display, ogni voce con simbolo, titolo e ora.

La finestra ha cinque parti: *Calendari ed elenchi* (chiuso, **Modifica** mostra la selezione), *Tempo di visualizzazione* (solo le righe adatte alle fonti scelte), *Per calendario / elenco* (una riga per fonte, **Modifica** apre i suoi valori), *Aspetto* e *Disposizione*.

| Impostazione | Effetto |
|---|---|
| Mostra prima / dopo | quanto prima dell’inizio e dopo la fine compare una voce (predefinito 1 h prima) |
| Mostra fino a | *Fine* o *Inizio* dell’evento |
| Giorni in anticipo | fin dove vengono caricati gli appuntamenti (predefinito 7) |
| Mantieni scadute | le attività scadute restano finché non sono completate (attivo per impostazione predefinita) |
| Attività senza data | disattivato per impostazione predefinita |
| Per calendario / lista | valori propri, anche **Tutti i prossimi** |
| Aspetto | lista per giorno, riquadri o linea temporale |
| Al tocco | finestra di dettagli (attività con **Fatto**), scheda o niente |

Una riga nella descrizione cambia i tempi per una voce: `[show -1d +2h]`, `[show always]` (tedesco: `[anzeige -2t]`, `[anzeige immer]`).

</details>

<details>
<summary>Vista «In riproduzione»</summary>

La finestra **Riproduzione** ha tre schede: *Entrambi* (lettori, contenuto e copertina – valgono per widget e vista grande), *Widget* (disposizione della riga piccola nello screensaver) e *Vista grande* (tutto quanto sotto).

Mentre un lettore scelto suona, il salvaschermo mostra una copertina grande, titolo, artista, avanzamento e pulsanti.

| Impostazione | Effetto |
|---|---|
| Sfondo | *Colore della copertina* (sfumatura) o *Foto del salvaschermo* (foto e meteo dietro il vetro, *Scurisci vetro*, *Sfumatura della copertina*) |
| Posizione orologio / meteo | in alto o in basso, a sinistra, al centro o a destra |
| Modalità e utente | solo lo stato; si imposta in *Utenti e modalità › Sul display*, scheda *Screensaver musicale* (*Modifica* la apre): cerchio in otto posizioni (non al centro, che è della copertina), orologio, meteo, copertina e badge live fanno spazio; badge nella barra dei badge; spento di fabbrica |
| Attiva automaticamente alla riproduzione | all’avvio della riproduzione (display acceso e non toccato da 10 s), disattivato per impostazione predefinita |
| Attivato da / Solo con app | quali lettori o app (p. es. Spotify su Apple TV) la mostrano |
| Radio, playlist, album | stazione, playlist o album sulla copertina come badge o mini copertina; il tocco apre «Sfoglia media» |

Toccare la copertina apre il lettore; toccare altrove termina il salvaschermo.

</details>

<details>
<summary>Vista della plancia come salvaschermo</summary>

La pagina scelta resta visibile, attenuata.

- **Il primo tocco agisce** (disattivato per impostazione predefinita): un tocco su una scheda agisce subito e termina il salvaschermo. Disattivato: il primo tocco lo termina soltanto.
- **Meteo sul vetro** (disattivato per impostazione predefinita): il meteo animato dietro il vetro sopra la pagina attenuata. Costa un po’ di prestazioni sui display deboli.

</details>

<details>
<summary>Luminosità, disposizione, leggibilità</summary>

- **Luminosità dello screensaver**: 0 = come la plancia.
- **Disposizione**: posizione e dimensione di ogni contenuto si impostano nel suo riquadro (*Disposizione*); *Contenuti* › **Posizione e dimensione › Ripristina** torna all’impostazione originale. **Protezione burn-in** sposta il contenuto ogni minuto (solo per OLED).
- **Leggibilità**: lo sfondo dietro orologio e info si adatta alle foto chiare.
- **Cambio immagine › Transizione**: dissolvenza, dissolvenza con zoom lento, taglio netto; 200–5000 ms.

</details>
