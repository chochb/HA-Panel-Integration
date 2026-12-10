# Presenza

Un display può sapere se c’è qualcuno nella stanza e allora **mostrare attività live e badge solo quando c’è qualcuno**.

![Funzionamento della presenza](../images/wiki/presence-flow.svg)

## Configurazione

1. Apri **HA Panel** nella barra laterale, scegli il display, sezione **Sistema › Presenza**, e attivala.
2. In **Sensori** scegli sensori di presenza o movimento, persone, dispositivi o un’intera area.
3. Imposta **Assente dopo** (5 min predefiniti; i sensori di movimento spesso cadono per un attimo).
4. Facoltativo: in **Schermo › Presenza** scegli cosa fa lo schermo quando qualcuno arriva o se ne va.

> [!TIP]
> Le automazioni possono inviare attività live a **tutti** i display. Ogni display decide da sé se mostrarle.

## Casi tipici

| Se … | allora … |
|---|---|
| non c’è nessuno nella stanza | le attività live continuano in modo invisibile |
| qualcuno entra | compaiono subito (barra, badge, salvaschermo) |
| nessuno per *Assente dopo* | salvaschermo o schermo spento (*In assenza*) |
| c’è qualcuno | lo schermo resta acceso (*Presenza*: salvaschermo o plancia) |

<!-- help:sensors -->
<a id="sensors"></a>

## Presenza

![Presenza](../images/wiki/help/presence.it.svg)

Qualcuno è presente appena scatta uno dei sensori scelti: sensore di movimento, presenza o occupazione (attivo) o una persona (a casa). Aree, piani, dispositivi ed etichette contano con tutti i sensori adatti; singoli si possono escludere.

Nessuno presente significa: tutti i sensori spenti per più di «Assente dopo». I sensori di movimento spesso si spengono brevemente, da qui l'attesa.

Cosa succede allora si imposta in due punti: Funzioni › Badge live («solo con presenza») e Schermo › Con presenza.

<!-- /help:sensors -->

<details>
<summary>Tutte le impostazioni</summary>

| Dove (barra laterale *HA Panel* › display) | Impostazione | Significato |
|---|---|---|
| *Sistema* › **Presenza** | on/off | interruttore nell’intestazione della card |
| | Sensori | il selettore di obiettivi di Home Assistant: entità (`binary_sensor` di presenza/movimento/occupazione, `person`, `device_tracker`, `input_boolean`, `switch`, `zone`), dispositivi, aree, piani o etichette. Dispositivi, aree, piani ed etichette contano con i loro sensori di presenza, occupazione e movimento (e le persone lì; tracker di rete e aiutanti di un’area non contano). **Escludi obiettivo** toglie sensori. C’è qualcuno se uno di essi è `on` / `home` / `occupied` / `detected` / maggiore di 0 |
| | Assente dopo | per quanto non deve essere rilevato nessuno (5 min predefiniti) |
| *Funzionalità* › **Badge live** | Attività live e badge solo con presenza | attivo (predefinito): senza presenza le attività continuano invisibili e compaiono appena c’è qualcuno |
| *Schermo* › **Presenza** | In assenza | niente (predefinito) / salvaschermo / schermo spento (dopo *Assente dopo*) |
| | Presenza | niente (predefinito) / salvaschermo / plancia: sveglia lo schermo e lo tiene lì finché c’è qualcuno |

</details>

<details>
<summary>Regole</summary>

- Finché nessun sensore risponde, il display conta come *presente* (non si nasconde nulla).
- Accendere lo schermo a mano (tocco, HA) toglie il blocco di presenza finché lo schermo non si spegne.
- Le azioni sullo schermo usano il normale [controllo dello schermo](Screen.md); sui display senza controllo della retroilluminazione il salvaschermo viene chiuso direttamente.
- Dall’app 2.47 / integrazione 2.4.0.

</details>
