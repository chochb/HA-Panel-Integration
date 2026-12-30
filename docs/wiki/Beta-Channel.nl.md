# Bètakanaal

Nieuwe versies verschijnen eerst als **bèta**. Per display kies je of het bèta’s krijgt; de integratie heeft een eigen schakelaar.

![Bèta en stabiel](../images/wiki/beta-flow.nl.svg)

## Instellen

1. **App:** zijbalk **HA Panel** › display › **Systeem › Updates** › **Updatekanaal** = *Bèta*.
2. **Integratie:** Marketplace/HACS › *HA Panel* › ⋮ › Opnieuw downloaden › **Bètaversies tonen**.
3. Nieuwe versies verschijnen als updates in Home Assistant (`update.<display>_app`, `update.ha_panel`). Installeer ze daar.

> [!TIP]
> Zet één display op *Bèta* en laat de andere op *Stabiel*. Nieuwe displays krijgen het kanaal dat de meeste van je displays gebruiken.

## Typische situaties

| Als … | dan … |
|---|---|
| een display op *Stabiel* staat | krijgt het alleen stabiele versies |
| een display op *Bèta* staat | krijgt het ook voorversies (bijv. `3.0b6`) |
| een stabiele versie nieuwer is dan de bèta | krijgt het bètadisplay de stabiele versie |
| je terug wilt | installeer de stabiele versie via de update-entiteit, of zet het op *Stabiel* en wacht op de volgende versie |

## In detail

<details>
<summary>Waar bèta’s vandaan komen</summary>

- Bron `https://github.com/chochb/HA-Panel/releases/latest/download`: bèta’s worden automatisch gevonden (nieuwste GitHub-voorversie).
- Andere bron: stel **Bron voor bètaversies** in onder Integratie › Configureren › Bron voor app-updates
  (basis-URL met `hapanel.json` en `hapanel.apk`). Leeg = geen bèta’s.
- Het updatekanaal kan ook een entiteit op het apparaat zijn (`select.<display>_update_channel`).

</details>

<details>
<summary>Versievolgorde en release (beheerder)</summary>

Volgorde: `2.53` < `3.0b1` < `3.0b2` < `3.0`. Integratiebèta’s heten bijv. `3.0.0b1`.

1. Bèta bouwen en taggen: integratie `v3.0.0b1` (manifest), app `v3.0b1` (`versionName`, `versionCode` +1).
   Versies eindigend op `aN`, `bN` of `rcN` worden voorversies.
2. Installeren op displays met kanaal *Bèta*, testen.
3. OK → stabiele versie taggen. Iedereen krijgt hem. De `versionCode` van de app stijgt bij elke build, ook bij bèta’s.

</details>
