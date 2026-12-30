# Canale beta

Le nuove versioni escono prima come **beta**. Per ogni display scegli se riceve le beta; l’integrazione ha un interruttore proprio.

![Beta e stabile](../images/wiki/beta-flow.it.svg)

## Configurazione

1. **App:** barra laterale **HA Panel** › display › **Sistema › Aggiornamenti** › **Canale di aggiornamento** = *Beta*.
2. **Integrazione:** Marketplace/HACS › *HA Panel* › ⋮ › Scarica di nuovo › **Mostra versioni beta**.
3. Le nuove versioni compaiono come aggiornamenti in Home Assistant (`update.<display>_app`, `update.ha_panel`). Installale lì.

> [!TIP]
> Metti un display su *Beta* e lascia gli altri su *Stabile*. I nuovi display ricevono il canale usato dalla maggior parte dei tuoi display.

## Casi tipici

| Se … | allora … |
|---|---|
| un display è su *Stabile* | riceve solo versioni stabili |
| un display è su *Beta* | riceve anche le anteprime (es. `3.0b6`) |
| una versione stabile è più recente della beta | il display beta riceve la stabile |
| vuoi tornare indietro | installa la versione stabile dall’entità di aggiornamento, o torna su *Stabile* e attendi la prossima |

## Nel dettaglio

<details>
<summary>Da dove arrivano le beta</summary>

- Sorgente `https://github.com/chochb/HA-Panel/releases/latest/download`: le beta vengono trovate da sole (anteprima GitHub più recente).
- Altra sorgente: imposta **Sorgente versioni beta** in Integrazione › Configura › Sorgente aggiornamenti app
  (URL di base con `hapanel.json` e `hapanel.apk`). Vuoto = nessuna beta.
- Il canale può essere anche un’entità del dispositivo (`select.<display>_update_channel`).

</details>

<details>
<summary>Ordine delle versioni e rilascio (manutentore)</summary>

Ordine: `2.53` < `3.0b1` < `3.0b2` < `3.0`. Le beta dell’integrazione sono tipo `3.0.0b1`.

1. Compilare e taggare una beta: integrazione `v3.0.0b1` (manifest), app `v3.0b1` (`versionName`, `versionCode` +1).
   Le versioni che terminano con `aN`, `bN` o `rcN` diventano anteprime.
2. Installare sui display con canale *Beta*, testare.
3. OK → taggare la versione stabile. Tutti la ricevono. Il `versionCode` dell’app sale a ogni build, beta incluse.

</details>
