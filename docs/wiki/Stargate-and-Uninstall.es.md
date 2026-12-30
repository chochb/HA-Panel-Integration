# App original y desinstalación

Puedes volver en cualquier momento a la app original del dispositivo, desinstalar HA Panel o restablecer una pantalla Shelly.

![App original o HA Panel](../images/wiki/switch-back.es.svg)

## Volver

![Área Sistema en HA Panel](../images/wiki/stargate-setup.es.jpg)

1. Abre **HA Panel** en la barra lateral, elige la pantalla, sección **Sistema**.
2. Tarjeta *Dejar el dispositivo*, fila *Cambiar a …* (p. ej. *Cambiar a Shelly Stargate*, *Cambiar a eWeLink*): pulsa **Cambiar**. La app original pasa a ser la pantalla de inicio; HA Panel sigue instalado y en reposo. Para volver: **Cambiar a HA Panel**.
3. Quitar HA Panel: tarjeta *Dejar el dispositivo*, **Desinstalar** o, solo Shelly, **Restablecer valores de fábrica** (ver abajo).

> [!NOTE]
> Siempre hay exactamente una app como pantalla de inicio. HA Panel y la app original nunca funcionan a la vez en primer plano.

## Casos típicos

| Si … | entonces … |
|---|---|
| quieres probar otra vez la app original | **Cambiar a …**: reversible, los ajustes se quedan |
| ya no quieres HA Panel en este dispositivo | **Desinstalar** (tarjeta *Dejar el dispositivo*): los ajustes se guardan para más adelante |
| una pantalla Shelly debe quedar como nueva | **Restablecer valores de fábrica**: desinstalar + reset de Shelly, se pierde el Wi-Fi |
| hay automatizaciones con entidades de HA Panel mientras funciona Shelly | la reparación *«&lt;pantalla&gt; usa Shelly Stargate»* las lista |

## En detalle

<!-- help:remote-maintenance -->
<details><summary>Mantenimiento remoto</summary>
<a id="remote-maintenance"></a>

adb es el acceso de mantenimiento por red. HA Panel lo activa brevemente para la instalación y las actualizaciones y luego lo desactiva.

HA Panel sigue instalado y en reposo. Puedes volver aquí en cualquier momento; adb sigue activo para ello. Desinstalar elimina la app por completo (Dejar el dispositivo).

</details>
<!-- /help:remote-maintenance -->

<details>
<summary>App original por dispositivo</summary>

| Dispositivo | App original | Valores de fábrica |
|---|---|---|
| Shelly Wall Display | app Shelly (Stargate) | ✅ mediante Shelly |
| Sonoff NSPanel Pro | eWeLink (sigue en segundo plano para Zigbee/Matter) | – |
| Tabletas Android y otros paneles | HA Companion App si está instalada, si no la pantalla de inicio anterior | – |

</details>

<details>
<summary>Qué hace el cambio en detalle</summary>

- HA Panel no inicia nada y mantiene adb activo para poder volver, también tras reiniciar.
- Solo Shelly: el dispositivo HA Panel se desactiva en HA, la entrada Shelly se activa, los ID de entidad adoptados en
  la instalación vuelven a las entidades Shelly, y una reparación lista automatizaciones etc. que usan entidades de
  HA Panel sin equivalente Shelly.
- **Cambiar a HA Panel** lo deshace todo.

</details>

<details>
<summary>Desinstalación y valores de fábrica</summary>

- **Desinstalar:** como volver, y además: la app se quita del dispositivo y el dispositivo de HA Panel. Los ajustes
  (termostato, asistente de voz, funciones, pantalla) se conservan y vuelven con una nueva instalación. También puedes
  borrar el dispositivo en su página de HA. En el NSPanel Pro primero se devuelve el derecho de bloqueo (administrador
  del dispositivo).
- **Valores de fábrica (solo Shelly):** desinstalar y luego `Shelly.FactoryReset` mediante Stargate. La pantalla pierde
  el Wi-Fi y todos los ajustes y hay que configurarla de nuevo en la app Shelly.

</details>
