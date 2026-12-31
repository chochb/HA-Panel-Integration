# Modalità

Una modalità è un **insieme di impostazioni** che si cambia con un tocco, come Full immersion su iOS: *Non disturbare* silenzia notifiche e suono al tocco e mette in pausa la voce, *Sonno* rende il display scuro e silenzioso. Una modalità salva solo ciò che **differisce da Standard**; tornare a Standard ripristina tutto.

![Modalità e utente sul display](../images/wiki/a/a-modes.webp)

1. Il cerchio mostra la modalità (anello colorato con un piccolo simbolo) e l’utente (immagine al centro), qui nel salvaschermo come casella della disposizione.
2. Toccandolo si apre *Modalità e utente*: scegliere subito una modalità o un utente.

## Configurazione

![Area Utenti e modalità in HA Panel](../images/wiki/modes-setup.it.jpg)

1. **HA Panel** › display › **Utenti e modalità** (sotto *Funzionalità*), schede *Attuale*, *Modalità* e *Cambia*. *Attuale* è anche nella *Panoramica*.
2. **Attuale**: cambiare subito la modalità attiva, a scelta *Torna a Standard* tra 1, 3 o 8 ore (altri modi sotto).
3. **Modalità**: **Modifica** su una modalità, oppure **＋ Nuova modalità**. La sua finestra mostra *Generale* (nome, icona, colore), *Attiva automaticamente* (programma) e *Diverso da Standard*: tutto ciò che la modalità imposta diversamente su questo display (↺ = come Standard). Le impostazioni sono raggruppate per area; ogni gruppo mostra *x di y diversi da Standard* e si apre. Spuntare un’impostazione la aggiunge alla modalità, togliere la spunta la rimuove.
4. Facoltativo: **Modifica nelle aree** mostra tutte le aree con i valori di questa modalità; un valore cambiato vale **solo in questa modalità** (● indica una differenza). **Fatto** nella barra esce.

L’**icona di cambio** nell’intestazione (a sinistra del libro del wiki) porta lì da qualsiasi area: scegli una modalità o un utente per vederne e modificarne i valori. Non attiva nulla.

Nome, icona, colore e programma valgono per tutti i display; cosa cambia una modalità e l’attivazione valgono per display. Il pulsante copia nella finestra della modalità la trasferisce ad altri display.

## Casi tipici

| Voglio … | Impostazione |
|---|---|
| buio e silenzio di notte | *Sonno* con programma, p. es. 22:00–07:00 |
| niente banner durante un film | *Non disturbare* per 3 ore (*Panoramica › Attuale › Torna a Standard*) |
| il display della camera scuro quando vado a letto | automazione con `hapanel.set_mode` (esempio sotto) |
| che un timer resti silenzioso in *Sonno* | in *Sonno*: **Suona su** *Da nessuna parte* (scheda *Timer · Suoneria*) |
| vedere la modalità attiva sul salvaschermo | *Salvaschermo* › *Contenuti* › *Attività live* › **Icona della modalità** |

## Nel dettaglio

<details><summary>Cambiare modalità</summary>
<a id="switch"></a>

- **Utenti e modalità › Attuale** (anche *Panoramica*): *Modalità attiva*, a scelta *Torna a Standard* tra 1, 3 o 8 ore.
- **Sul display**: pagina impostazioni › Schermo › Modalità, o un tasto/gesto con *Modalità*.
- **Entità**: selezione *Modalità* del display, p. es. in una plancia.
- **Programma**: un aiutante Programma sulla modalità; all’inizio di un blocco la modalità si attiva, alla fine torna a Standard.
- **Automazione**:

```yaml
action: hapanel.set_mode
data:
  area_id: camera
  mode: Sonno          # nome o id della modalità, "Standard" torna alla normale
  duration: "08:00:00" # facoltativo; oppure until: "2026-12-14 07:00:00"
```

</details>

<details><summary>Utenti</summary>
<a id="users"></a>

Un **utente** è, come una modalità, un livello sopra lo *Standard*, ma per una persona: dashboard, tema, foto del salvaschermo, riproduzione, calendari e liste di cose da fare nel salvaschermo, pipeline vocale e suoni. **Precedenza: Standard < Utente < Modalità**, quindi una modalità prevale (ad es. *Notte* resta scura). **Nessun utente** è lo standard: valgono le impostazioni del display. Per un ospite, crealo come utente a sé.

![Schede Utente, Sul display e Cambia](../images/wiki/users-setup.it.jpg)

1. **Utenti e modalità** › scheda **Utente**: **Persone da Home Assistant** prende foto e nome delle persone, **＋ Nuovo utente** ne crea uno senza persona. **Modifica** apre la sua finestra come per una modalità. *Generale › Immagine*: per impostazione predefinita l'immagine della persona in Home Assistant, altrimenti **Propria** (caricare) o solo **Icona**. *Termina utente*: *Mai*, *Dopo il salvaschermo* (il salvaschermo mostra ancora foto e appuntamenti dell’utente, al risveglio nessun utente è più attivo) o *Quando non c'è nessuno* (richiede la presenza in *Hardware e presenza*).
2. **Sul display** (scheda): Schede **Plancia**, **Salvaschermo** e **Screensaver musicale**, ognuna con *Mostra*, *Mostra come* **Cerchio** (foto dell’utente con anello del colore della modalità e piccolo simbolo della modalità) o **Badge** (primo nella barra dei badge come un badge live, senza posizione propria), *Mostra* (*Modalità*, *Utente* o *Entrambi*; il simbolo compare solo se è scelta una modalità o un utente), *Anche senza modalità né utente* (lo mostra sempre), *Posizione* (griglia da 9; nello screensaver musicale senza il centro, che è della copertina), *Collocazione* (*Sul bordo*/*Nell'immagine*), *Dimensione* e *Tocco* (*Scelta*: elenco di modalità e utenti, *Scorri*, *Niente*). Nel salvaschermo, con *Nell'immagine* il cerchio è un campo della disposizione (non copre nulla), con *Sul bordo* sta vicino al bordo dello schermo e il campo resta libero. Nello screensaver musicale (vista *«In riproduzione»*, spento di fabbrica) orologio, meteo, copertina e badge live fanno spazio al cerchio. Con *Badge* non valgono *Posizione*, *Collocazione* e *Dimensione*. Nell'area Salvaschermo le righe *Contenuti › Modalità e utente* e *Riproduzione › Vista grande › Modalità e utente* mostrano solo lo stato; *Modifica* apre qui la scheda giusta. **Applica a** copia le impostazioni della scheda aperta su un’altra scheda o su *Entrambi*; se la posizione copiata è il centro, lo screensaver musicale mantiene la sua. Richiede l’app 3.4.10b1 o successiva (le app precedenti usano ovunque *Mostra come*, *Mostra* e *Anche senza modalità né utente* della scheda *Plancia*).
3. **Cambia** (scheda con tutte le vie): scheda *Attuale* › *Utente* (anche *Panoramica › Attuale › Utente attivo*), entità *Utente* del display, azione `hapanel.set_person` (`person`: nome o ID, `none` = nessun utente), sul display tramite il simbolo o un tasto/gesto «Cambia utente».

Passare a un utente con **più diritti** (accesso alle impostazioni) richiede il PIN delle impostazioni.

In una modalità o un utente le aree mostrano tutte le righe come sempre; ciò che non può cambiare è **bloccato** (sbiadito, con 🔒 dopo il nome; il suo tooltip dice *Vale in ogni modalità, modificabile in Standard.* o *Vale per tutti gli utenti, modificabile in Standard.*). La scheda *Altre impostazioni* elenca i valori che la modalità o l’utente cambia e che non hanno una riga nella pagina. Nella finestra di una modalità è aperta una sola sezione alla volta. Nel salvaschermo *Orologio*, *Riproduzione* e *Appuntamenti e attività* appaiono come in Standard; *Modifica* apre la stessa finestra con stile dell’orologio, player, calendari ed elenchi della modalità o dell’utente, il resto è bloccato. Se modifichi in *Standard* una riga che una modalità o un utente imposta, la modifica vale subito e resta poi come Standard; una nota sotto la riga dice cosa imposta la modalità o l’utente attivo.

</details>

<a id="more"></a>
<details>
<summary>Cosa mostrano le righe</summary>

![Impostazioni della modalità Sonno](../images/wiki/modes-layer.it.jpg)

1. **Barra**: stai modificando questa modalità; **Fatto** la lascia.
2. **●** e *Predefinito: …*: la modalità imposta qui un proprio valore.
3. **🔒** su un’area o riga: nessuna modalità lo cambia.

| La riga mostra | Significato |
|---|---|
| ● e *Standard: …* | la modalità imposta un valore proprio; sotto, il valore Standard |
| niente sotto il nome | nessuna modalità può cambiarla; una modifica vale ovunque |

Le impostazioni di modalità senza riga propria in un’area (p. es. *Notifiche silenziate*, o quelle del salvaschermo finché è disattivo in Standard) si impostano nella finestra della modalità sotto *Diverso da Standard* (spuntandola).

</details>

<details>
<summary>Cosa può cambiare una modalità</summary>

| Area | Impostazioni |
|---|---|
| Dashboard e aspetto | dashboard, barra del titolo, zoom, tema, chiaro/scuro, tasto indietro, area di tocco più grande |
| Schermo | salvaschermo dopo, spegnimento, riattivazione al tocco/avvicinamento/notifica, presenza, dopo il risveglio, luminosità fissa/automatica, luminosità, luminosità nel salvaschermo |
| Salvaschermo | acceso/spento, sfondo, meteo animato, fonte foto, cambio immagine, pagina dashboard, orologio, lettore |
| Timer | avviso/bordo luminoso alla fine, suona su, suoneria, durata, volume, suona solo se c’è qualcuno |
| Attività live e badge | live acceso/spento, mostra come, solo se c’è qualcuno, notifiche silenziate |
| Assistente vocale | in pausa, parola di attivazione e seconda parola, sensibilità, suoni, segnale visivo, uscita su altoparlante e volume |
| Termostato | funzionamento (programma, comfort, eco …), temperatura comfort |
| Sistema | accesso alle impostazioni |

Tasti e gesti sono uguali in tutte le modalità.

**Voce in pausa** invece di *assistente vocale spento*: il display non ascolta, non suona e non si illumina, ma satellite e dispositivo ESPHome restano, riprendere non richiede configurazione. Annunci e timer continuano a funzionare. *Non disturbare* e *Sonno* la usano.

**I timer suonano in ogni modalità**, come una sveglia: un timer scaduto suona e riattiva il display anche con le notifiche silenziate, come impostato in *Suona su*. Di serie *Non disturbare* e *Sonno* non cambiano nulla. Nella scheda *Timer · Suoneria* una modalità può impostare diversamente **Suona su** (*Da nessuna parte*: display e altoparlante muti, la notifica compare comunque; *Display*: l’altoparlante resta muto; *Altoparlante*; *Entrambi*), **Suoneria**, **Durata della suoneria** e **Volume della suoneria**, ad es. *Sonno*: più basso e breve. In una modalità queste righe appaiono come in *Standard*, con ● e ↺. Alla fine della modalità torna a valere *Standard*.

</details>
