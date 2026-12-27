# Modalità

Una modalità è un **insieme di impostazioni** che cambi con un tocco, come Full immersion su iPhone: *Do not disturb* silenzia notifiche e suono al tocco e mette in pausa la voce, *Sleep* rende il display scuro e silenzioso. Una modalità salva solo ciò che **differisce da Standard**; tornare a Standard ripristina tutto.

Predefinite: **Do not disturb**, **Focus** e **Sleep** (nomi modificabili). Puoi cambiarle, eliminarle e crearne di tue. Nome, icona, colore e programma valgono per tutti i display; **ciò che una modalità cambia e il cambio di modalità sono per display**.

## Modificare una modalità

![Titolo della pagina con la pillola della modalità](../images/wiki/modes-pills.png)

1. Apri **HA Panel** nella barra laterale e scegli un display.
2. Apri la sezione **Modalità** e tocca una modalità nell’elenco, oppure **＋ Nuova modalità**. La **pillola della modalità** accanto al titolo della pagina (icona e nome, all’inizio *Standard*) fa lo stesso da qualsiasi sezione.
3. Tutte le aree mostrano ora **le impostazioni di quella modalità**. Un banner in alto indica la modalità.
4. Cambia un valore: vale **solo in questa modalità** (● segna una differenza, ↺ torna a Standard).
5. **Fatto** nel banner (o scegliere *Standard*) esce dalla modalità.

Scegliere una modalità nella pillola **non** la attiva; ne mostra solo le impostazioni.

![Impostazioni della modalità Sleep](../images/wiki/modes-layer.jpg)

| La riga mostra | Significato |
|---|---|
| ● e ↺ | la modalità imposta un proprio valore |
| *come Standard* | la modalità non tocca questa impostazione |
| *tutte le modalità* | nessuna modalità può cambiarla; una modifica vale ovunque |

**Panoramica** contiene nome, icona, colore, programma, *Elimina modalità* e l’elenco delle differenze. Ogni differenza vale solo per il display scelto. Per trasferire una modalità ad altri display usa il pulsante copia nel banner (una modalità) o nella scheda *Modalità* (più modalità). I nuovi display partono con i valori predefiniti della modalità.

<a id="more"></a>

Le impostazioni di modalità senza una propria riga in quell’area (ad es. *Notifiche silenziate*, o lo screensaver finché è spento in Standard) sono nella scheda **Altre impostazioni della modalità**.

## Cosa può cambiare una modalità

| Area | Impostazioni |
|---|---|
| Schermo | luminosità, luminosità automatica, spegnimento automatico e tempo, risveglio al tocco/avvicinamento, pagina iniziale |
| Screensaver | acceso/spento, contenuto, tempo, luminosità, cambio foto, effetti meteo |
| Notifiche | azione, silenzioso, badge live, badge nello screensaver |
| Suono e voce | suono al tocco, assistente vocale, parola di attivazione, suono della parola, voce in pausa, suono a fine timer |
| Aspetto | chiaro/scuro, tema, barra del titolo, dashboard |
| Presenza | cosa fa lo schermo quando qualcuno arriva o se ne va |

> [!NOTE]
> **Voce in pausa** invece di *assistente vocale spento*: il display non ascolta la parola di attivazione, non suona e non mostra il bordo luminoso. Satellite, assistenti e dispositivo ESPHome restano, alla ripresa non parte nessuna configurazione. Annunci e timer continuano. *Do not disturb* e *Sleep* lo usano automaticamente dall’integrazione 3.2.4 (app 3.4.4).

> [!NOTE]
> **I timer suonano in ogni modalità**, come una sveglia: dall’integrazione 3.2.8 (app 3.4.7) un timer scaduto suona, sveglia il display e mostra il suo messaggio anche con le notifiche silenziate (*Do not disturb*, *Sleep*), purché il display abbia un *Suono a fine timer*. Perché una modalità resti silenziosa, imposta **Suono a fine timer** su *Spento* in quella modalità (area *Timer e attività live*, scheda *Timer*). Se il suono è spento per il display non cambia nulla: un display silenziato resta muto.

Tasti e gesti sono uguali in ogni modalità.

## Cambiare modalità

- **Panoramica › Attuale**: selezione *Modalità*, facoltativo *Per un periodo* (1, 3 o 8 ore, poi torna a Standard).
- **Sul display**: Impostazioni › Schermo › Modalità, o un tasto/gesto impostato su *Modalità*.
- **Entità**: selezione *Modalità* del display, ad es. in una dashboard.
- **Automazione**: azione `hapanel.set_mode` (display o aree, durata o fine facoltativa).
- **Programma**: assegna alla modalità un aiutante Programma (Impostazioni › Dispositivi e servizi › Aiutanti › Programma) e scegli i display. All’inizio di un blocco la modalità si attiva, alla fine torna a Standard.

```yaml
action: hapanel.set_mode
data:
  area_id: camera
  mode: Sleep          # nome o id della modalità, "Standard" torna indietro
  duration: "08:00:00" # facoltativo; oppure until: "2026-12-14 07:00:00"
```

> [!TIP]
> In **Badge live › Nello screensaver** l’icona della modalità attiva può comparire a sinistra nella barra dei badge dello screensaver (*Icona della modalità*, spenta di default).
