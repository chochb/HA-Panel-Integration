# Canal bêta

Les nouvelles versions sortent d’abord en **bêta**. Vous choisissez par panneau s’il reçoit les bêtas ; l’intégration a son propre réglage.

![Bêta et stable](../images/wiki/beta-flow.fr.svg)

## Mise en place

1. **App :** barre latérale **HA Panel** › panneau › **Système › Mises à jour** › **Canal de mise à jour** = *Bêta*.
2. **Intégration :** Marketplace/HACS › *HA Panel* › ⋮ › Retélécharger › **Afficher les versions bêta**.
3. Les nouvelles versions apparaissent comme mises à jour dans Home Assistant (`update.<display>_app`, `update.ha_panel`). Installez-les là.

> [!TIP]
> Mettez un panneau en *Bêta* et gardez les autres en *Stable*. Les nouveaux panneaux reçoivent le canal utilisé par la plupart de vos panneaux.

## Cas typiques

| Si … | alors … |
|---|---|
| un panneau est en *Stable* | il ne reçoit que les versions stables |
| un panneau est en *Bêta* | il reçoit aussi les préversions (p. ex. `3.0b6`) |
| une version stable est plus récente que la bêta | le panneau bêta reçoit la version stable |
| vous voulez revenir en arrière | installez la version stable via l’entité de mise à jour, ou repassez en *Stable* et attendez la prochaine version |

## En détail

<details>
<summary>D’où viennent les bêtas</summary>

- Source `https://github.com/chochb/HA-Panel/releases/latest/download` : les bêtas sont trouvées automatiquement (préversion GitHub la plus récente).
- Autre source : réglez **Source des versions bêta** sous Intégration › Configurer › Source des mises à jour de l’app
  (URL de base avec `hapanel.json` et `hapanel.apk`). Vide = pas de bêta.
- Le canal peut aussi être une entité de l’appareil (`select.<display>_update_channel`).

</details>

<details>
<summary>Ordre des versions et publication (mainteneur)</summary>

Ordre : `2.53` < `3.0b1` < `3.0b2` < `3.0`. Les bêtas de l’intégration ressemblent à `3.0.0b1`.

1. Construire et étiqueter une bêta : intégration `v3.0.0b1` (manifeste), app `v3.0b1` (`versionName`, `versionCode` +1).
   Les versions finissant par `aN`, `bN` ou `rcN` deviennent des préversions.
2. Installer sur les panneaux en canal *Bêta*, tester.
3. OK → étiqueter la version stable. Tout le monde la reçoit. Le `versionCode` de l’app augmente à chaque build, bêtas comprises.

</details>
