# Beta-Kanal

Neue Versionen erscheinen zuerst als **Beta**. Je Display wählst du, ob es Betas bekommt; die Integration hat einen eigenen Schalter.

![Beta und Stabil](../images/wiki/beta-flow.de.svg)

## Einrichten

1. **App:** Seitenleiste **HA Panel** › Display › **System › Updates** › **Update-Kanal** = *Beta*.
2. **Integration:** Marketplace/HACS › *HA Panel* › ⋮ › Erneut herunterladen › **Beta-Versionen anzeigen**.
3. Neue Versionen erscheinen als Updates in Home Assistant (`update.<display>_app`, `update.ha_panel`). Dort installieren.

> [!TIP]
> Ein Display auf *Beta*, die anderen auf *Stabil*. Neue Displays bekommen den Kanal, den die meisten deiner Displays nutzen.

## Typische Fälle

| Wenn … | dann … |
|---|---|
| ein Display auf *Stabil* steht | bekommt es nur stabile Versionen |
| ein Display auf *Beta* steht | bekommt es auch Vorabversionen (z. B. `3.0b6`) |
| eine stabile Version neuer ist als die Beta | bekommt das Beta-Display die stabile Version |
| du zurück willst | stabile Version über die Update-Entität installieren, oder auf *Stabil* stellen und auf die nächste Version warten |

## Im Detail

<details>
<summary>Woher Betas kommen</summary>

- Quelle `https://github.com/chochb/HA-Panel/releases/latest/download`: Betas werden automatisch gefunden (neueste GitHub-Vorabversion).
- Andere Quelle: **Quelle für Beta-Versionen** unter Integration › Konfigurieren › Quelle für App-Updates setzen
  (Basis-URL mit `hapanel.json` und `hapanel.apk`). Leer = keine Betas.
- Der Update-Kanal kann auch eine Entität am Gerät sein (`select.<display>_update_channel`).

</details>

<details>
<summary>Versionsfolge und Ablauf (Maintainer)</summary>

Reihenfolge: `2.53` < `3.0b1` < `3.0b2` < `3.0`. Integrations-Betas heißen z. B. `3.0.0b1`.

1. Beta bauen und taggen: Integration `v3.0.0b1` (Manifest), App `v3.0b1` (`versionName`, `versionCode` +1).
   Versionen mit `aN`, `bN` oder `rcN` am Ende werden Vorabversionen.
2. Auf Displays mit Kanal *Beta* installieren, testen.
3. OK → stabile Version taggen. Alle bekommen sie. Der `versionCode` der App steigt mit jedem Build, auch bei Betas.

</details>
