# Presenza

Un display può sapere se c’è qualcuno nella stanza e allora **mostrare attività live e badge solo quando c’è qualcuno**.

![Funzionamento della presenza](../images/wiki/presence-flow.it.svg)

## Configurazione

![Area Presenza in HA Panel](../images/wiki/presence-setup.it.jpg)

1. **HA Panel** › display › area **Hardware e presenza**, card *Presenza*: attivala.
2. In **Sensori** scegli sensori di presenza o movimento, persone, dispositivi o un’intera area.
3. Imposta **Assente dopo** (5 min predefiniti; i sensori di movimento spesso cadono per un attimo).
4. Facoltativo: in **Schermo › Risvegliare e tenere acceso** scegli cosa fa lo schermo quando qualcuno arriva o se ne va.

> [!TIP]
> Le automazioni possono inviare attività live a **tutti** i display. Ogni display decide da sé se mostrarle.

## Casi tipici

| Se … | allora … |
|---|---|
| non c’è nessuno nella stanza | le attività live continuano in modo invisibile |
| qualcuno entra | compaiono subito (barra, badge, salvaschermo) |
| nessuno per *Assente dopo* | salvaschermo o schermo spento (*In assenza*) |
| c’è qualcuno | lo schermo resta acceso (*Finché c'è qualcuno*: salvaschermo o plancia) |

## Nel dettaglio

<!-- help:sensors -->
<details><summary>Presenza</summary>
<a id="sensors"></a>

![Presenza](../images/wiki/help/presence.it.svg)

Qualcuno è presente appena scatta uno dei sensori scelti: sensore di movimento, presenza o occupazione (attivo) o una persona (a casa). Aree, piani, dispositivi ed etichette contano con tutti i sensori adatti; singoli si possono escludere.

Nessuno presente significa: tutti i sensori spenti per più di «Assente dopo». I sensori di movimento spesso si spengono brevemente, da qui l'attesa.

Cosa succede allora è elencato in *Cosa controlla la presenza* nella stessa card: schermo, attività live e badge, annunci timer, salvaschermo. **Modifica** apre l’area in cui si imposta.

</details>
<!-- /help:sensors -->

<details>
<summary>Tutte le impostazioni</summary>

| Dove (barra laterale *HA Panel* › display) | Impostazione | Significato |
|---|---|---|
| **Presenza** | on/off | interruttore nell’intestazione della card |
| | Sensori | il selettore di obiettivi di Home Assistant: entità (`binary_sensor` di presenza/movimento/occupazione, `person`, `device_tracker`, `input_boolean`, `switch`, `zone`), dispositivi, aree, piani o etichette. Dispositivi, aree, piani ed etichette contano con i loro sensori di presenza, occupazione e movimento (e le persone lì; tracker di rete e aiutanti di un’area non contano). **Escludi obiettivo** toglie sensori. C’è qualcuno se uno di essi è `on` / `home` / `occupied` / `detected` / maggiore di 0 |
| | Assente dopo | per quanto non deve essere rilevato nessuno (5 min predefiniti) |
| **Attività live e badge** | Attività live e badge solo con presenza | attivo (predefinito): senza presenza le attività continuano invisibili e compaiono appena c’è qualcuno |
| *Schermo* › **Risvegliare e tenere acceso** | In assenza | niente (predefinito) / salvaschermo / schermo spento (dopo *Assente dopo*) |
| | Finché c'è qualcuno | niente (predefinito) / salvaschermo / plancia: sveglia lo schermo e lo tiene lì finché c’è qualcuno |

</details>

<details>
<summary>Regole</summary>

- Finché nessun sensore risponde, il display conta come *presente* (non si nasconde nulla).
- Accendere lo schermo a mano (tocco, HA) toglie il blocco di presenza finché lo schermo non si spegne.
- Le azioni sullo schermo usano il normale [controllo dello schermo](Screen.md); sui display senza controllo della retroilluminazione il salvaschermo viene chiuso direttamente.

</details>
