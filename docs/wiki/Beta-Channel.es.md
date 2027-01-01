# Canal beta

Las versiones nuevas salen primero como **beta**. Eliges por pantalla si recibe betas; la integración tiene su propio interruptor.

![Beta y estable](../images/wiki/beta-flow.es.svg)

## Configuración

1. **App:** barra lateral **HA Panel** › pantalla › **Sistema › Actualizaciones** › **Canal de actualizaciones** = *Beta*.
2. **Integración:** Marketplace/HACS › *HA Panel* › ⋮ › Volver a descargar › **Mostrar versiones beta**.
3. Las nuevas versiones aparecen como actualizaciones en Home Assistant (`update.<display>_app`, `update.ha_panel`). Instálalas allí.

> [!TIP]
> Pon una pantalla en *Beta* y deja las demás en *Estable*. Las pantallas nuevas reciben el canal que usa la mayoría de tus pantallas.

## Casos típicos

| Si … | entonces … |
|---|---|
| una pantalla está en *Estable* | solo recibe versiones estables |
| una pantalla está en *Beta* | recibe también versiones preliminares (p. ej. `3.0b6`) |
| una versión estable es más nueva que la beta | la pantalla beta recibe la estable |
| quieres volver atrás | instala la versión estable desde la entidad de actualización, o vuelve a *Estable* y espera a la siguiente |

## En detalle

<details>
<summary>De dónde vienen las betas</summary>

- Origen `https://github.com/chochb/HA-Panel/releases/latest/download`: las betas se encuentran solas (versión preliminar más reciente de GitHub).
- Otro origen: ajusta **Origen de versiones beta** en Integración › Configurar › Origen de actualizaciones de la app
  (URL base con `hapanel.json` y `hapanel.apk`). Vacío = sin betas.
- El canal también puede ser una entidad del dispositivo (`select.<display>_update_channel`).

</details>

<details>
<summary>Orden de versiones y publicación (mantenedor)</summary>

Orden: `2.53` < `3.0b1` < `3.0b2` < `3.0`. Las betas de la integración son como `3.0.0b1`.

1. Compilar y etiquetar una beta: integración `v3.0.0b1` (manifiesto), app `v3.0b1` (`versionName`, `versionCode` +1).
   Las versiones que terminan en `aN`, `bN` o `rcN` son preliminares.
2. Instalar en pantallas con canal *Beta*, probar.
3. OK → etiquetar la versión estable. Todos la reciben. El `versionCode` de la app sube con cada compilación, betas incluidas.

</details>
