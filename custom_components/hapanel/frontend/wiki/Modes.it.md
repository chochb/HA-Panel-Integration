# Modalità

Una modalità è un **insieme di impostazioni** che si cambia con un tocco, come Full immersion su iOS: *Non disturbare* silenzia notifiche e suono al tocco e mette in pausa la voce, *Sonno* rende il display scuro e silenzioso. Una modalità salva solo ciò che **differisce da Standard**; tornare a Standard ripristina tutto.

![Titolo di pagina con la pillola della modalità](../images/wiki/modes-pills.it.jpg)

## Configurazione

![Area Modalità in HA Panel](../images/wiki/modes-setup.it.jpg)

1. **HA Panel** › display › area **Modalità**.
2. **Modalità attiva**: attivare subito una modalità (altri modi sotto).
3. **Modalità**: toccare una modalità o **＋ Nuova modalità** per modificarla. Tutte le aree mostrano allora le impostazioni di quella modalità; un valore cambiato vale **solo in questa modalità** (● indica una differenza, ↺ torna a Standard). **Fatto** nel banner esce.
4. Facoltativo: dare alla modalità un **programma** (la sua panoramica), così si attiva da sola.

La **pillola della modalità** accanto al titolo apre le impostazioni di una modalità da qualsiasi area; non la attiva.

Nome, icona, colore e programma valgono per tutti i display; cosa cambia una modalità e l’attivazione valgono per display. Il pulsante copia nel banner trasferisce una modalità ad altri display.

## Casi tipici

| Voglio … | Impostazione |
|---|---|
| buio e silenzio di notte | *Sonno* con programma, p. es. 22:00–07:00 |
| niente banner durante un film | *Non disturbare* per 3 ore (*Panoramica › Attuale › Per un periodo*) |
| il display della camera scuro quando vado a letto | automazione con `hapanel.set_mode` (esempio sotto) |
| che un timer resti silenzioso in *Sonno* | in *Sonno*: **Suona su** *Da nessuna parte* (scheda *Timer · Suoneria*) |
| vedere la modalità attiva sul salvaschermo | *Timer e attività live* › *Nello screensaver* › **Icona della modalità** |

## Cambiare modalità

- **Panoramica › Attuale**: *Modalità*, a scelta *Per un periodo* (1, 3 o 8 ore, poi torna a Standard).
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

## Nel dettaglio

<a id="more"></a>
<details>
<summary>Cosa mostrano le righe, «Altre impostazioni della modalità»</summary>

![Impostazioni della modalità Sonno](../images/wiki/modes-layer.it.jpg)

| La riga mostra | Significato |
|---|---|
| ● e ↺ | la modalità imposta un valore proprio |
| *Standard: …* senza ● | la modalità può cambiare questa impostazione, ma usa il valore Standard indicato |
| niente sotto il nome | nessuna modalità può cambiarla; una modifica vale ovunque |

La **panoramica** della modalità contiene nome, icona, colore, programma, *Elimina modalità* e l’elenco di tutte le differenze. Le impostazioni di modalità senza riga propria in un’area (p. es. *Notifiche silenziate*, o quelle del salvaschermo finché è disattivo in Standard) sono nella scheda **Altre impostazioni della modalità**.

</details>

<details>
<summary>Cosa può cambiare una modalità</summary>

| Area | Impostazioni |
|---|---|
| Schermo | luminosità, luminosità automatica, spegnimento automatico e tempo, riattivazione al tocco/avvicinamento, vista iniziale |
| Salvaschermo | acceso/spento, contenuto, tempo, luminosità, cambio immagine, effetti meteo |
| Notifiche | azione, silenzia, badge live, badge live sul salvaschermo |
| Suono e voce | suono al tocco, assistente vocale, parola di attivazione, suono di attivazione, suono dopo aver parlato, voce in pausa, suona su, suoneria, durata della suoneria, volume della suoneria (timer) |
| Aspetto | chiaro/scuro, tema, barra del titolo, plancia |
| Presenza | cosa fa lo schermo quando qualcuno arriva o se ne va |

Tasti e gesti sono uguali in tutte le modalità.

**Voce in pausa** invece di *assistente vocale spento*: il display non ascolta, non suona e non si illumina, ma satellite e dispositivo ESPHome restano, riprendere non richiede configurazione. Annunci e timer continuano a funzionare. *Non disturbare* e *Sonno* la usano.

**I timer suonano in ogni modalità**, come una sveglia: un timer scaduto suona e riattiva il display anche con le notifiche silenziate, come impostato in *Suona su*. Di serie *Non disturbare* e *Sonno* non cambiano nulla. Nella scheda *Timer · Suoneria* una modalità può impostare diversamente **Suona su** (*Da nessuna parte*: display e altoparlante muti, la notifica compare comunque; *Display*: l’altoparlante resta muto; *Altoparlante*; *Entrambi*), **Suoneria**, **Durata della suoneria** e **Volume della suoneria**, ad es. *Sonno*: più basso e breve. In una modalità queste righe appaiono come in *Standard*, con ● e ↺. Alla fine della modalità torna a valere *Standard*.

</details>
