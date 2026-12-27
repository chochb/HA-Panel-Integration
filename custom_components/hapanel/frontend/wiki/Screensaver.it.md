# Salvaschermo

Quando nessuno tocca lo schermo, al suo posto mostra un orologio, foto, il meteo animato o una vista della plancia.

![Stati dello schermo](../images/wiki/screen-states.svg)

## Configurazione

1. Apri **HA Panel** nella barra laterale, scegli il display, sezione **Schermo**, e attiva il **Salvaschermo**.
2. Imposta **Tempo fino al salvaschermo** (secondi senza tocchi).
3. Scegli il contenuto: **Orologio**, **Foto** o **Vista della plancia**.
4. Con *Foto*: scegli la fonte (*Meteo*, *Tema*, *Proprie*, *Entità immagine*) e ogni quanto cambiano.

> [!TIP]
> Nel salvaschermo: scorri a sinistra/destra per la foto successiva/precedente, in alto per chiudere, in basso per spegnere lo schermo, doppio tocco per mettere in pausa.

## Casi tipici

| Se … | allora … |
|---|---|
| vuoi vedere il meteo esterno come immagine | *Foto* › fonte **Meteo**, **Meteo animato** attivo |
| vuoi vedere i prossimi appuntamenti e attività sul salvaschermo | scheda *Salvaschermo* › **Appuntamenti e attività**: calendari, liste di attività, tempo di visualizzazione |
| hai una tua stazione meteo | scheda *Salvaschermo* › Meteo › **Stazione meteo**: temperatura, umidità, sensore di pioggia |
| ti piacciono foto di natura o città | fonte **Tema** (chiave Pixabay gratuita) |
| hai le tue foto in HA, Immich o Google Foto | fonte **Proprie** › cartelle multimediali |
| vuoi vedere le telecamere a riposo | fonte **Entità immagine** (fino a 8, a rotazione o in griglia) |
| le foto devono seguire il momento della giornata | cambio **Al cambio del momento della giornata** (foto proprie: cartelle come `Sunset`, `Night`) |
| un'automazione deve mostrare il salvaschermo | `switch.<display>_screensaver` acceso (trattenuto, senza spegnimento auto; vedi [Controllo dello schermo](Screen.md)) |
| il testo si legge male su una foto chiara | lo sfondo dietro orologio e info si adatta da solo (*Foto › Leggibilità*) |

<!-- help:screensaver -->
<a id="screensaver"></a>

## Salvaschermo

![Salvaschermo](../images/wiki/help/timeline.it.svg)

Dopo il ritardo di inattività, il salvaschermo sostituisce la plancia con un orologio, delle foto o una vista della plancia. Un tocco riporta alla plancia.

Schermo › Tempi controlla quando parte lo screensaver e quando si spegne lo schermo. Le entità informative mostrano ad esempio il prossimo appuntamento, le attività in sospeso o le letture dei sensori; i lettori multimediali appaiono solo durante la riproduzione. Con ↑/↓ accanto a un’entità cambi l’ordine in cui appaiono.

**Animazioni per le occasioni** (app 3.4.7+, integrazione 3.2.8+): ogni tanto un'animazione breve e divertente sopra l'orologio o le foto – un pupazzo di neve d'inverno, fuochi d'artificio a San Silvestro, il coniglio pasquale, zucche e pipistrelli per Halloween, Babbo Natale in Avvento e a Natale, coriandoli a Carnevale, torta e coriandoli ai compleanni con «Buon compleanno, Anna!». I compleanni arrivano dai calendari scelti: eventi con «Compleanno» o «Birthday» nel titolo. Priorità: compleanno, poi festività, poi stagione. *Intervallo* imposta i minuti tra due animazioni; di notte riposano (tranne i fuochi di San Silvestro) e nelle modalità *Non disturbare* e *Notte*. *Prova animazione* ne riproduce subito una mentre lo screensaver è attivo. Le animazioni provengono da LottieFiles (Lottie Simple License) e le fornisce l'integrazione, non l'app. *Anche sulla dashboard* le riproduce ogni tanto anche sulla pagina della dashboard quando il salvaschermo è spento (intervallo proprio, predefinito 60 minuti): solo personaggi in un angolo o che attraversano lo schermo, niente effetti a schermo intero, e i tocchi arrivano alla dashboard. Durante un'animazione meteo nel salvaschermo anche gli effetti a schermo intero vengono saltati.

<!-- /help:screensaver -->

<!-- help:photos -->
<a id="photos"></a>

## Foto

![Foto](../images/wiki/help/phases.it.svg)

![Foto](../images/wiki/help/glass.it.svg)

Le foto arrivano da una fonte: foto meteo libere (HA Panel o Pixabay), cartelle proprie dai media di HA o entità immagine e fotocamera.

Il meteo animato (fonte Meteo) compone l'immagine in quattro livelli: la foto sullo sfondo, davanti il meteo in profondità, poi un vetro trasparente con gocce, scie o polvere, in primo piano orologio e informazioni. La foto è tinta in base al meteo. Anteprima: Foto › Anteprima › Vedi foto; *Vedi sul display* lo fa disegnare dal display con il meteo scelto.

Cambio foto a tempo, al cambio di momento della giornata e di meteo, combinabili. Il momento segue il sole in 6 fasi. Assegna le tue foto per sottocartella o nome file: morgendaemmerung, sonnenaufgang (o morgen), tag, sonnenuntergang (o abend), abenddaemmerung, nacht. Se manca una fase, si usa quella più generale, poi foto senza tale parola.

**Ambiente** (app 3.4.6+, integrazione 3.2.6+): video tranquilli in loop in stile salvaschermo TV – nuvole, mare, bosco, montagne, riprese aeree, cascate, cielo stellato, spazio – e/o immagini fisse sugli stessi temi (*Contenuto*: misto, video, immagini fisse). Con *Segui il meteo* sceglie prima scene adatte al meteo e all’ora del giorno. Richiede una chiave API Pixabay gratuita; HA scarica i file una volta, ne salva fino a 1,5 GB e li fornisce da sé, anche il display li memorizza. *Qualità video* Automatico = 720p sui display deboli (Shelly X2, NSPanel, Android 8), altrimenti 1080p; *Solo immagini fisse* non riproduce video. Il meteo animato funziona anche sopra i video, senza rifrazione.

<!-- /help:photos -->

<details>
<summary>Contenuti</summary>

| Modalità | Mostra |
|---|---|
| Orologio | orologio digitale o analogico con data, meteo ed entità informative (calendario, attività, valori di sensori, in riproduzione); come la scheda orologio: data nell'orologio, tutti gli stili di quadrante, *Sfondo* = disco dietro il quadrante |
| Foto | foto con orologio da **una fonte** |
| Vista della plancia | una vista della plancia assegnata |

**Il primo tocco agisce** (solo vista della plancia, disattivato di fabbrica): la vista resta visibile, solo attenuata; un tocco su una scheda agisce quindi subito e chiude allo stesso tempo il salvaschermo. Disattivato: il primo tocco chiude solo il salvaschermo. Uno schermo spento viene sempre solo risvegliato. Richiede l’app 3.4.6 o successiva.

**Meteo sul vetro** (solo vista della plancia, disattivato di fabbrica): il meteo animato sul vetro dello screensaver foto (gocce, neve, nebbia, grandine, fulmini, sole, stelle) si sovrappone alla vista attenuata e segue l’entità meteo del salvaschermo e l’ora del giorno. I tocchi arrivano comunque alla vista. Richiede un po’ di prestazioni sui display deboli. Richiede l’app 3.4.6 o successiva.

Toccare il meteo o il blocco multimediale apre la finestra di dettaglio corrispondente. Attività live e badge possono
comparire nel salvaschermo ([Notifiche](Notifications.md)).

**In riproduzione** (Multimedia › Aspetto): mentre un lettore scelto suona, il salvaschermo mostra una copertina grande,

*Posizione dei badge live*: bordo superiore (predefinito), bordo inferiore o sotto orologio e meteo; orologio, meteo e copertina fanno spazio. *Radio, playlist, album* (in *Contenuto*, solo con «In riproduzione») mostra la stazione, la playlist o l’album sulla copertina – come badge (icona + nome) o mini copertina (immagine della stazione o della playlist, solo se diversa dalla copertina del brano; album sempre come badge, app 3.4.5+), in una di sei posizioni, all’interno o centrato sul bordo. Il tocco apre «Sfoglia contenuti multimediali» proprio lì: stazioni radio, la playlist in riproduzione con i suoi brani o l’album. Music Assistant non passa l’origine di un brano a HA; con HOMEii Flow Engine HA Panel la legge dalla coda, senza, il tocco apre l’elenco di tutte le playlist (app 3.4.5+).

**Protezione burn-in** (*Disposizione*): sposta il contenuto di pochi pixel ogni minuto contro il burn-in OLED. Disattivata per impostazione predefinita, perché su LCD orologio e meteo saltano soltanto (app 3.4.5+).
titolo, artista, avanzamento e pulsanti precedente/play/successivo; orologio e meteo
in alto. *Sfondo*: *Colore della copertina* (sfumatura tranquilla) o *Foto del salvaschermo* (foto e animazione meteo dietro un vetro, *Scurisci vetro* 0–90 %). *Sfumatura della copertina* (con *Foto del salvaschermo*) sovrappone anche la sfumatura della copertina alla foto, 0–100 % (0 = disattivata). Toccare la copertina o titolo/artista/album apre il lettore come *Tocco sulla riproduzione*; toccare altrove chiude il salvaschermo; una nuova copertina e la sfumatura passano in dissolvenza. *Solo con app*: «In riproduzione» solo se sul lettore è in esecuzione una delle app scelte (ad es. Apple TV: Musica, Spotify). Con *Colore della copertina*, *Senza copertina: foto del salvaschermo* mostra foto e meteo dietro il vetro se la riproduzione non ha copertina. *Posizione orologio* e *Posizione meteo*: in alto o in basso, a sinistra, al centro o a destra (stessa posizione = uno sotto l'altro). Su richiesta si attiva da solo all’avvio della riproduzione (display acceso e non toccato da
10 s); spento di fabbrica. Con più lettori, *Attivato da* sceglie quali la mostrano (gli altri restano piccoli). Contenuto (titolo, artista, album, app) e *Mostra copertina* valgono anche qui. *Data* spenta nasconde ogni data, anche nell’orologio.

**Stili di orologio** (Orologio › Contenuto › Tipo): digitale, analogico, orologio a palette, orologio da parete, orologio a parole (griglia tedesca o inglese, minuti come punti negli angoli), orologio M3, Clock-Weather (simbolo e stato del meteo accanto all’ora, richiede un’entità meteo), grande in grassetto con sfumatura dalla foto, minimale impilato. In Aspetto: carattere e colore (automatico o fisso).

</details>

<details>
<summary>Stazione meteo locale</summary>

Accanto all'entità meteo puoi scegliere, per ogni display, i sensori della tua stazione meteo: scheda *Salvaschermo* › Meteo › **Stazione meteo**.

| Sensore | Effetto |
|---|---|
| Temperatura | mostrata al posto della temperatura del servizio meteo |
| Umidità | mostrata accanto alla temperatura (solo con un sensore) |
| Pioggia | corregge lo stato: segnala asciutto mentre il servizio dice pioggia → nuvole invece di pioggia (il temporale resta temporale, il nevischio diventa neve); segnala pioggia mentre il servizio dice asciutto → pioggia. Vale per foto, meteo animato e icona |

Stato, previsioni e foto meteo arrivano sempre dall'entità meteo. Un sensore di pioggia può essere un sensore binario (acceso = pioggia) o un sensore con intensità di pioggia, ad es. mm/h (sopra 0 = pioggia); un totale giornaliero non va bene. Finché un sensore non è disponibile vale il valore dell'entità meteo. Richiede l'app 3.3.5 o successiva.

</details>

<details>
<summary>Appuntamenti e attività</summary>

La scheda *Salvaschermo* › **Appuntamenti e attività** mostra gli appuntamenti dei calendari e le voci aperte delle liste di attività direttamente sul salvaschermo, ciascuna con simbolo, titolo e orario. Fino a 8 calendari e 8 liste per display. Posizione e dimensione come per gli altri contenuti (*Disposizione*).

**Quando appare una voce** (*Tempo di visualizzazione*):

| Impostazione | Effetto |
|---|---|
| Mostra prima | la voce appare questo tempo prima dell'inizio (appuntamento) o della scadenza (attività), ad es. 1 giorno; predefinito 1 h |
| Mostra dopo | resta questo tempo dopo la fine; predefinito disattivato |
| Mostra fino a | *Fine*: fino alla fine dell'appuntamento più *Mostra dopo*; *Inizio*: dall'inizio solo *Mostra dopo* |
| Mantieni scadute | le attività scadute restano visibili (evidenziate) finché non sono completate; predefinito attivo |
| Attività senza data | predefinito disattivato; allora solo con `[show always]` |

**Per voce**, una riga nella descrizione sostituisce i tempi: `[show -1d +2h]` (1 giorno prima, 2 ore dopo), `[show always]`. Unità: `d`, `h`, `m` (anche `HH:MM`). Un'attività con sola data vale per tutto il giorno.

**Per calendario / elenco** (da 3.2.4, app da 3.4.4): ogni calendario ed elenco di attività usa i valori di *Tempo di visualizzazione*, ma può impostarne di propri: *Mostra prima* (anche **Tutti i prossimi**), *Mostra dopo*, per i calendari *Mostra fino a* e *Giorni in anticipo*, per gli elenchi *Mantieni scadute* e *Attività senza data*. Esempio: elenco «Routine» con *Tutti i prossimi*, le altre fonti 1 h prima. *Tutti i prossimi* esiste anche come valore generale; gli eventi arrivano allora fino a *Giorni in anticipo*. La riga `[show …]` di una voce ha sempre la precedenza.

*Aspetto*: *Al massimo* 1–10 voci (scadute prima, poi per orario), *Giorni in anticipo* = fin dove vengono caricati gli appuntamenti. Senza voci visibili il blocco scompare. Il salvaschermo ridisegna solo quando una voce appare o scompare (e a mezzanotte), non ogni minuto. Richiede l'app 3.4.3 o successiva.

*Aspetto della lista* (app 3.4.4 o successiva): **Elenco per giorno** (predefinito; intestazione del giorno, ora a sinistra, colore del calendario come barra), **Riquadri** (un riquadro in vetro per voce con bordo colorato, ora grande, luogo sotto) o **Cronologia** (linea con punti nel colore del calendario e indicatore *ora*).

*Al tocco*: **Dettagli** (predefinito) apre un popup con ora, calendario, luogo e descrizione; le attività hanno **Fatto** per spuntarle. **Scheda** apre la scheda calendario o elenco attività come popup. **Niente** chiude solo il salvaschermo. Come tutti i popup sopra il salvaschermo si chiudono dopo il tempo impostato (predefinito 60 s).

</details>

<details>
<summary>Fonti foto e momento della giornata</summary>

La scheda **Foto** inizia dalla fonte; sono mostrate solo le sue opzioni.

| Fonte | Mostra | Opzioni |
|---|---|---|
| Meteo | foto secondo il meteo attuale (serve un'entità meteo, scheda *Salvaschermo* › Meteo) | fonte HA-Panel o Pixabay (+ soggetto), **Meteo animato** (vedi sotto) |
| Tema | foto Pixabay su uno o più temi, indipendenti dal meteo: natura, paesaggio, montagne, mare, bosco, fiori, città, cielo | temi (scelta multipla); serve una chiave API Pixabay gratuita |
| Proprie | cartelle multimediali di HA (anche Immich o Google Foto via HA); URL immagine in *Altre fonti* | cartelle |
| Entità immagine | fino a 8 entità `image.` / `camera.` | rotazione o griglia, intervallo di aggiornamento (nuova immagine telecamera), riempi o mostra intera |

Le immagini meteo seguono il **momento della giornata** secondo l'altezza del sole (alba, giorno, tramonto, notte): foto per
alba, tramonto e notte, foto diurne colorate nel crepuscolo. Le foto HA-Panel sono CC0 / pubblico dominio e
vengono dal [repository dell'app](https://github.com/chochb/HA-Panel/tree/main/weather)
([crediti](https://github.com/chochb/HA-Panel/blob/main/weather/CREDITS.md)). Home Assistant cerca e serve le foto
Pixabay (la chiave non lascia mai HA); **Non adatta** nasconde per sempre la foto Pixabay attuale. **Stagione e regione** (attivo di default) adatta le foto Pixabay alla stagione attuale e alla zona climatica della posizione di HA: niente neve d’estate, niente palme in Europa centrale; nell’emisfero sud le stagioni sono invertite.

**Momento della giornata in 6 passi** secondo l'altezza del sole: notte (sotto −6°), aurora (−6…0°, in salita), alba (0…8°),
giorno, tramonto (8…0°, in discesa), crepuscolo (0…−6°).

**Foto proprie per momento della giornata:** con il cambio *Al cambio del momento della giornata* il salvaschermo mostra solo foto
la cui sottocartella o nome contiene una parola del momento, ad es. una cartella `Screensaver` con sottocartelle `Dawn`,
`Sunrise`, `Day`, `Sunset`, `Dusk`, `Night` (valgono anche le parole nelle altre lingue del pannello; *Morning* conta
come alba, *Evening* come tramonto), o nomi come `lago_sunset.jpg`. Se un passo non ha foto si usa il passo
più ampio (mattina/sera), poi foto senza tale parola e poi foto diurne. Viene letto un solo livello di sottocartelle.
**Prova momento della giornata** (Meteo, Tema, Proprie) mostra per 2 minuti le immagini del momento scelto mentre il
salvaschermo è attivo.

</details>

<details>
<summary>Il meteo dietro il vetro (animazioni)</summary>

Con la fonte *Meteo* e **Meteo animato** attivo, il salvaschermo compone l'immagine in quattro livelli, ispirati ad Apple Meteo:

1. **Foto** – colorata secondo il meteo (pioggia più scura e desaturata, notte più blu).
2. **Meteo in profondità** – pioggia, neve, grandine, fulmini, nebbia, vento, sole e stelle tra la foto e il vetro.
3. **Vetro trasparente** – gocce, cristalli, condensa o polvere *sul* vetro che rifrangono la foto.
4. **Orologio e info** davanti.

| Meteo | Cosa si muove | |
|---|---|---|
| **Soleggiato** | raggi di sole, riflesso dell'obiettivo, polvere nella luce | ![Soleggiato: animazione](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/sunny.webp) |
| **Parzialmente nuvoloso** | raggi più tenui, ombre di nuvole, polvere | ![Parzialmente nuvoloso: animazione](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/partlycloudy.webp) |
| **Nuvoloso** | ombre di nuvole alla deriva, foto smorzata | ![Nuvoloso: animazione](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/cloudy.webp) |
| **Piovoso** | strisce sottili su tre profondità; le gocce sul vetro scivolano, si uniscono e rifrangono la foto | ![Piovoso: animazione](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/rainy.webp) |
| **Acquazzone** | pioggia più fitta a cortine, gocce più numerose e grandi | ![Acquazzone: animazione](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/pouring.webp) |
| **Temporale** | fulmine ramificato che illumina la scena, pioggia | ![Temporale: animazione](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/lightning-rainy.webp) |
| **Neve** | fiocchi su tre profondità, cristalli che si sciolgono sul vetro, brina negli angoli | ![Neve: animazione](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/snowy.webp) |
| **Grandine** | chicchi che rimbalzano sul vetro | ![Grandine: animazione](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/hail.webp) |
| **Nebbia** | vetro appannato, rivoli che lasciano tracce pulite | ![Nebbia: animazione](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/fog.webp) |
| **Ventoso** | raffiche che crescono e calano, brandelli di nuvole, polvere su tre profondità | ![Ventoso: animazione](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/windy.webp) |
| **Notte serena** | stelle che brillano solo nelle zone scure della foto, stelle cadenti | ![Notte serena: animazione](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/clear-night.webp) |

Registrato nell'emulatore (profilo Shelly Wall Display XL) con le foto HA-Panel. I dispositivi Android 8 (X2) disegnano metà delle particelle a 20 fps. **Salvaschermo › Anteprima › Vedi salvaschermo** (dall’app 3.3.8) fa costruire al display il salvaschermo in modo invisibile con le sue impostazioni e inviare un’immagine; contenuto, fonte foto, meteo e ora del giorno si possono cambiare solo per l’anteprima, non viene salvato nulla. Se il salvaschermo è attivo, resta invariato; l’anteprima viene costruita invisibile accanto, quindi le scelte valgono anche allora (dall’app 3.3.8). **Foto › Anteprima** mostra, per display e con le sue impostazioni, le foto tra cui sceglie il salvaschermo, ognuna con i suoi tag colorati per motivo (meteo, momento, stagione, regione, soggetto), più l'animazione del meteo scelto; le foto Pixabay non adatte si possono scartare subito. Il display non deve essere attivo. **Provare › Prova momento della giornata** mostra qualsiasi momento per 2 minuti mentre il salvaschermo è attivo. Le foto del repository che mostrano già gocce su un vetro vengono saltate mentre l'animazione è attiva.

</details>

<details>
<summary>Cambio foto e transizione</summary>

| Impostazione | Opzioni |
|---|---|
| Cambio immagine | attivatori combinabili: dopo un tempo, al cambio del momento della giornata (Meteo, Tema, Proprie: le foto seguono mattina, giorno, sera o notte), al cambio del meteo (Meteo); nessuno = resta la prima immagine. Entità immagine: *Cambia dopo* più intervallo di aggiornamento |
| Transizione | dissolvenza, dissolvenza con zoom lento (Ken Burns), taglio |
| Durata transizione | 200–5000 ms (non con *taglio*) |

</details>
