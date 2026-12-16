# Plance automatiche

Le plance che si costruiscono da sole (la **Panoramica** di HA, Aree, simon42, Grafit e altre strategie) funzionano anche sul display, senza browser.

![Come nascono le plance automatiche](../images/wiki/strategy-flow.svg)

## Configurazione

1. Installa la plancia a strategia come al solito in Home Assistant (es. simon42 da HACS).
2. Apri **HA Panel** › display › **Dashboard e aspetto** › card **Plancia** e sceglila. La **Panoramica** è nell’elenco.
3. Fatto. L’integrazione calcola le viste e le invia al display.

> [!TIP]
> Le sottopagine collegate alla vista attuale vengono preparate in anticipo e si aprono subito. Regolazione in *Dashboard e aspetto › Prestazioni*.

## Casi tipici

| Se … | allora … |
|---|---|
| aggiungi un dispositivo, un’area o un’entità | la plancia viene ricalcolata in background |
| nulla è cambiato davvero | il display non ricarica |
| tocchi un riquadro di area o di riepilogo | la pagina si apre temporaneamente; scorri a destra o tocca indietro |
| una strategia non può essere eseguita | il suo errore compare sul display e nel registro HA (`custom_components.hapanel.strategy`) |
| una card di strategia ha opzioni che l’app non disegna | compare come problema, senza riparazione (le plance automatiche non si modificano) |

<details>
<summary>Compatibilità</summary>

| Plancia | Strategia | Stato | Note |
|---|---|---|---|
| Panoramica (pagina iniziale HA 2026.x) | `home` | ✅ | anche la plancia `lovelace` predefinita senza configurazione propria |
| Aree | `areas` | ✅ | |
| Mappa | `map` | ✅ | |
| Entità inutilizzate / stati originali | `original-states` | ✅ | |
| [simon42 Dashboard Strategy](https://github.com/TheRealSimon42/simon42-dashboard-strategy) | `custom:simon42-dashboard` | ✅ | card riepilogo, luci, tapparelle e clima native |
| [Grafit](https://github.com/dnlbbrg/grafit-cards) | `custom:grafit` | ✅ | card stanza, glance, casa, colonne, media e tasti native con aggiornamenti live; ordinare i tasti, fogli e modalità parete non disponibili |
| Sezioni automatiche | `common-controls`, `device`, `entities` | ✅ | strategie di sezione e di vista in plance normali |
| Altre strategie personalizzate | `custom:…` | 🟡 di solito | funziona se caricata come risorsa script classica; i moduli ES non ancora |

[Segnala](https://github.com/chochb/HA-Panel-Integration/issues/new) le strategie che non funzionano.

</details>

<details>
<summary>Come funziona</summary>

- L’integrazione esegue il **codice della strategia** della plancia in un motore JavaScript integrato
  ([QuickJS](https://pypi.org/project/quickjs-ng/), o V8 tramite [mini-racer](https://pypi.org/project/mini-racer/) su
  sistemi glibc) con i permessi dell’utente HA del display. Nulla viene ricostruito o indovinato: il risultato è lo
  stesso del browser.
- Il risultato viene messo in cache e ricalcolato dopo modifiche a registri o plance e ogni 15 minuti.
- Le card personalizzate di una strategia vengono disegnate in modo nativo se HA Panel le conosce; entità, riquadri,
  titoli e testi vengono dal codice della card, l’app applica gli stati live.
- Le card Grafit inserite a mano in una dashboard normale (stanza, home, glance, media, tasto, telecamere) vengono
  calcolate allo stesso modo (integrazione 3.1.3b2 e app 3.3.4b3 o successive); il resto della dashboard resta come salvato.
- Pagine precaricate: *Automatico* (2, 4 o 6 secondo la memoria) o 0–16. Una pagina costa circa 5 MB; il precaricamento
  si ferma al 60 % della memoria dell’app.

</details>

<details>
<summary>Requisiti</summary>

- Integrazione 2.0 / app 2.35 o successive.
- `quickjs-ng` e `mini-racer` sono requisiti dell’integrazione; Home Assistant li installa (x86-64, ARM64). Nulla viene
  scaricato durante l’esecuzione. Il primo calcolo di una plancia grande richiede qualche secondo, i successivi vengono dalla cache.

</details>
