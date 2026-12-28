# Salvaschermo

Quando nessuno tocca il display, mostra un orologio, foto o una pagina della plancia. Un tocco riporta la plancia.

![Salvaschermo: orologio, foto, meteo dietro il vetro](../images/screens/screensaver.jpg)

## Configurazione

![Area Salvaschermo in HA Panel](../images/wiki/saver-setup.it.jpg)

1. **HA Panel** nella barra laterale di HA › scegliere il display › area **Salvaschermo**.
2. Attivare il **Salvaschermo**.
3. Impostare **Tempo fino al salvaschermo** e scegliere il contenuto: **Orologio e info**, **Foto con orologio** o **Vista della plancia**.
4. Toccare un riquadro per scegliere cosa mostrare: **Orologio**, **Meteo**, **Entità informative**, **Riproduzione**, **Appuntamenti e attività**.

**Anteprima › Vedi salvaschermo** fa costruire il salvaschermo in background al display e invia un’immagine. Non viene salvato nulla.

## Casi tipici

| Voglio … | Impostazione |
|---|---|
| il meteo di fuori come immagine | *Foto con orologio* › Foto › **Meteo**, *Meteo animato* attivo |
| loop video tranquilli come un salvaschermo TV | Foto › **Ambiente** (chiave Pixabay gratuita) |
| foto di natura o città | Foto › **Soggetto** (chiave Pixabay gratuita) |
| le mie foto (media di HA, Immich, Google Photos) | Foto › **Personali** › cartelle multimediali |
| telecamere a riposo | Foto › **Entità immagine** (fino a 8, a rotazione o a griglia) |
| appuntamenti e attività | riquadro **Appuntamenti e attività** |
| copertina grande e comandi mentre suona la musica | riquadro **Riproduzione** › *Vista «In riproduzione»* |
| il salvaschermo da un’automazione | `switch.<display>_screensaver` acceso (mantenuto, vedi [Controllo dello schermo](Screen.md)) |

Sul salvaschermo: scorrere a sinistra/destra = foto successiva/precedente, in alto = plancia, in basso = schermo spento, doppio tocco = pausa. Si cambia in **Gesti nel salvaschermo**.

<!-- help:screensaver -->
<a id="screensaver"></a>

## Salvaschermo

![Salvaschermo](../images/wiki/help/timeline.it.svg)

Dopo il *Tempo fino al salvaschermo* senza tocchi, il salvaschermo sostituisce la plancia. Quando si spegne lo schermo si imposta in **Schermo › Tempistiche**. Le entità informative mostrano ad esempio il prossimo appuntamento o valori di sensori; i lettori multimediali compaiono solo mentre suonano. ↑/↓ accanto a un’entità cambia l’ordine.

<!-- /help:screensaver -->

<!-- help:photos -->
<a id="photos"></a>

## Foto

![Scheda Foto](../images/wiki/saver-photos.it.jpg)

Le foto vengono da **una** fonte:

| Fonte | Mostra |
|---|---|
| Meteo | foto adatte al tempo attuale (foto HA Panel o Pixabay), a scelta con meteo animato |
| Soggetto | foto Pixabay sui temi scelti: natura, paesaggio, montagne, mare, bosco, fiori, città, cielo |
| Personali | cartelle multimediali di HA (anche Immich o Google Photos tramite HA); URL immagine in *Altre fonti* |
| Entità immagine | fino a 8 entità `image.` / `camera.`, a rotazione o a griglia |
| Ambiente | loop video e/o immagini fisse (nuvole, mare, bosco, montagne, riprese aeree, cielo stellato, spazio, cascata) |

**Cambio immagine**: dopo un tempo, al cambio del momento della giornata, al cambio del meteo, combinabili liberamente. Senza attivatore resta la prima foto. **Anteprima › Vedi foto** mostra le foto tra cui sceglie il display, con il motivo (meteo, momento, stagione, soggetto).

<!-- /help:photos -->

## Nel dettaglio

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

Riquadro **Meteo**: l’entità meteo per foto, animazione e previsioni. A scelta, i sensori della propria **stazione meteo**:

| Sensore | Effetto |
|---|---|
| Temperatura | sostituisce la temperatura del servizio |
| Umidità | mostrata accanto |
| Pioggia | corregge la condizione: asciutto → nuvole invece di pioggia; pioggia → pioggia (sensore binario o intensità come mm/h, non un totale giornaliero) |

Finché un sensore non è disponibile, vale l’entità meteo.

</details>

<details>
<summary>Appuntamenti e attività</summary>

Fino a 8 calendari e 8 liste di attività per display, ogni voce con simbolo, titolo e ora.

| Impostazione | Effetto |
|---|---|
| Mostra prima / dopo | quanto prima dell’inizio e dopo la fine compare una voce (predefinito 1 h prima) |
| Mostra fino a | *Fine* o *Inizio* dell’evento |
| Mantieni scadute | le attività scadute restano finché non sono completate (attivo per impostazione predefinita) |
| Attività senza data | disattivato per impostazione predefinita |
| Per calendario / lista | valori propri, anche **Tutti i prossimi** |
| Aspetto | lista per giorno, riquadri o linea temporale |
| Al tocco | finestra di dettagli (attività con **Fatto**), scheda o niente |

Una riga nella descrizione cambia i tempi per una voce: `[show -1d +2h]`, `[show always]` (tedesco: `[anzeige -2t]`, `[anzeige immer]`).

</details>

<details>
<summary>Vista «In riproduzione»</summary>

Mentre un lettore scelto suona, il salvaschermo mostra una copertina grande, titolo, artista, avanzamento e pulsanti.

| Impostazione | Effetto |
|---|---|
| Sfondo | *Colore della copertina* (sfumatura) o *Foto del salvaschermo* (foto e meteo dietro il vetro, *Scurisci vetro*, *Sfumatura della copertina*) |
| Posizione orologio / meteo | in alto o in basso, a sinistra, al centro o a destra |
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
- **Disposizione**: posizione e dimensione di ogni contenuto si impostano nel suo riquadro (*Disposizione*); la scheda **Disposizione › Ripristina** torna all’impostazione originale. **Protezione burn-in** sposta il contenuto ogni minuto (solo per OLED).
- **Leggibilità**: lo sfondo dietro orologio e info si adatta alle foto chiare.
- **Cambio immagine › Transizione**: dissolvenza, dissolvenza con zoom lento, taglio netto; 200–5000 ms.

</details>
