# Control de pantalla

La pantalla pasa sola de **Panel** a **Salvapantallas** a **Apagada**, y se despierta al tocarla.

![Estados de la pantalla](../images/wiki/screen-states.svg)

## Configuración

![Página HA Panel, sección Pantalla](../images/wiki/screen-setup.jpg)

1. Abre **HA Panel** en la barra lateral, elige la pantalla y la sección **Pantalla**.
2. En **Temporización**, apaga la pantalla **automáticamente** al cabo de un rato (opcional).
3. En **Activación**, elige qué hacen el toque, el acercamiento y las notificaciones.
4. Abre la sección **Salvapantallas** y actívala con el interruptor junto al título de la página.
5. Ajusta **Tiempo hasta el salvapantallas**, p. ej. 60 s.

> [!TIP]
> En **Sistema › Historial** ves qué encendió o apagó la pantalla y por qué.


## Tabletas Android: apagar la pantalla de verdad

Desde la app 3.2.1b4. Las pantallas Shelly y el NSPanel Pro apagan la pantalla por sí mismas. En otras tabletas Android, HA Panel solo la oscurece hasta que lo permitas una vez en la tableta:

1. En la tableta: **Ajustes de HA Panel › Avanzado › Apagar la pantalla de verdad** → confirmar el diálogo de Android (permiso *Bloquear la pantalla*, sin adb ni root).
2. **Optimización de batería** en el mismo sitio → *Sin restricciones*, para que la conexión con Home Assistant siga con la pantalla apagada.

Despertar: botón de encendido, Home Assistant (luz *Pantalla*, notificaciones, automatizaciones) y el sensor de proximidad si lo hay. Sin PIN/patrón se omite el bloqueo. La detección de movimiento por cámara se pausa con la pantalla apagada (Android no permite la cámara).

## Casos típicos

| Si … | entonces … |
|---|---|
| nadie toca la pantalla | salvapantallas tras el tiempo ajustado |
| el salvapantallas lleva bastante tiempo | la pantalla se apaga (*Apagar automáticamente*) |
| alguien pasa cerca | salvapantallas o panel (*Activación › Acercamiento*) |
| suena el timbre | panel: automatización con `light.turn_on` |
| la habitación está vacía | pantalla apagada: automatización con `light.turn_off` |

<!-- help:timing -->
<a id="timing"></a>

## Temporización

![Temporización](../images/wiki/help/timeline.es.svg)

En inactividad, la pantalla pasa por estas fases. El toque, el acercamiento o las notificaciones reinician el temporizador según los ajustes de activación.

Salvapantallas: muestra un reloj, fotos o una página del panel. Apagado automático: apaga la pantalla después; con salvapantallas, el tiempo empieza a contar cuando comienza el salvapantallas.

Las automatizaciones pueden intervenir en cualquier momento: apaga la luz Pantalla para apagar la pantalla o enciéndela para mostrar el panel; activa el interruptor Salvapantallas para iniciar y mantener el salvapantallas.

<!-- /help:timing -->

<!-- help:wake -->
<a id="wake"></a>

## Activación

![Activación](../images/wiki/help/wake.es.svg)

Qué activa una pantalla apagada o sale del salvapantallas. Un toque para activar la pantalla no dispara ninguna acción; los deslizamientos funcionan de inmediato.

Acercamiento y notificaciones: Salvapantallas activa una pantalla oscura mostrando el salvapantallas y deja en marcha uno ya activo. Panel de control también cierra el salvapantallas. Las notificaciones importantes siempre muestran el panel de control; las de baja prioridad nunca activan la pantalla.

<!-- /help:wake -->

<!-- help:brightness -->
<a id="brightness"></a>

## Brillo

![Brillo](../images/wiki/help/lux.es.svg)

El brillo automático sigue al sensor de luz: brillo mínimo por debajo del umbral de oscuridad, brillo máximo por encima del umbral de claridad y ajuste gradual entre ambos.

Sin control automático, el brillo permanece fijo. Ajústalo con la luz Pantalla en Home Assistant o en la pantalla.

<!-- /help:brightness -->

<!-- help:presence -->
<a id="presence"></a>

## Presencia

![Presencia](../images/wiki/help/presencescreen.es.svg)

Añade la presencia a la secuencia (Presencia).

En ausencia: nada, salvapantallas o pantalla apagada. Mientras haya alguien: «Salvapantallas» = la pantalla no se apaga, «Panel» = ni salvapantallas ni apagado. El toque y las automatizaciones siguen funcionando.

<!-- /help:presence -->

<details>
<summary>Automatizaciones: entidades y un ejemplo</summary>

Cada pantalla tiene dos controles. En la barra lateral (**HA Panel** › pantalla) eliges para cada uno si también es una
**entidad** (icono de dispositivo a la derecha de la fila). Por defecto ambos son entidades.

| Entidad | Estado | Encender | Apagar |
|---|---|---|---|
| Luz *Pantalla* (`light.<display>_screen`) | encendida = se ve algo (panel **o** salvapantallas); brillo = brillo del panel | desde apagada: panel; un salvapantallas activo se mantiene | pantalla apagada |
| Interruptor *Salvapantallas* (`switch.<display>_screensaver`), solo si el salvapantallas está activado | encendido = salvapantallas visible | muestra el salvapantallas ahora y lo **retiene** | panel |

**Retener:** mientras HA tenga el salvapantallas encendido, la pantalla no se apaga sola. Un toque muestra el panel y tras
*Tiempo hasta el salvapantallas* vuelve el salvapantallas. Se deja de retener cuando HA apaga el interruptor o la luz. Un
salvapantallas iniciado por el temporizador local no se retiene.

Atributos: `bildschirmschoner` (luz: salvapantallas visible), `gehalten` (interruptor: retenido), `ausloeser` (ambos:
causa del último cambio: `touch`, `proximity`, `notification`, `ha`, `timer`, `app`).

```yaml
# Bathroom: screensaver while someone is there, off when the room is empty
triggers:
  - trigger: state
    entity_id: binary_sensor.bathroom_occupancy
actions:
  - if: "{{ trigger.to_state.state == 'on' }}"
    then:
      - action: switch.turn_on
        target: { entity_id: switch.bathroom_shelly_wall_display_x2i_screensaver }
    else:
      - action: light.turn_off
        target: { entity_id: light.bathroom_shelly_wall_display_x2i_screen }
```

Timbre → `light.turn_on` (panel). Ausente → `light.turn_off`.

</details>

<details>
<summary>Todos los ajustes</summary>

*Pantalla* y *Salvapantallas ahora* (los controles de arriba) están en *Resumen* › *Actual*.

| Ajuste | Significado |
|---|---|
| Tiempo hasta el salvapantallas | tarjeta *Salvapantallas* (columna derecha), con su interruptor en la cabecera |
| Apagar automáticamente | apaga la pantalla tras *Tiempo hasta apagar* sin tocar |
| Tiempo hasta apagar | espera; con salvapantallas contada desde su inicio |
| Despertar al tocar | un toque enciende la pantalla oscura |
| Acercamiento | nada / salvapantallas / panel |
| Notificación | nada / salvapantallas / panel; las importantes siempre panel |
| Brillo automático, Oscuro hasta, Claro desde | brillo según el sensor de luz (independiente de *Apagar automáticamente*) |

Tarjeta *Salvapantallas* en la sección *Pantalla* (interruptor en la cabecera; ajustes solo si está activada): contenido,
reloj, tiempo, fuentes de fotos, entidades de información y reproductores; subpáginas *Reloj*, *Tiempo*, *Entidades de información* y *Reproducción*; tarjetas *Gestos en el salvapantallas*, *Brillo del salvapantallas* (0 = como el panel) y *Diseño*. Con fotos como contenido: tarjetas *Rotación de imágenes*, *Legibilidad*, *Visualización del tiempo* y *Probar*.

</details>

<details>
<summary>Reglas en detalle</summary>

| Evento | Efecto |
|---|---|
| Sin toque durante *Tiempo hasta el salvapantallas* | panel → salvapantallas (si está activado) |
| Sin toque durante *Tiempo hasta apagar* | salvapantallas (o panel sin él) → apagada, solo con *Apagar automáticamente*. Con salvapantallas el tiempo cuenta desde su inicio |
| Toque | panel (desde apagada solo con *Despertar al tocar*). El toque que despierta no cuenta como pulsación; deslizar funciona al momento |
| Acercamiento / notificación | despierta al destino elegido: nada, salvapantallas o panel. Despertar solo sube el estado, nunca lo baja, y reinicia los temporizadores |
| Notificación importante (`importance`/`priority` high o max) | siempre al panel; low/min nunca despiertan |

</details>

<details>
<summary>Cambiado en 0.59.0</summary>

| Antes | Ahora |
|---|---|
| Selector *Estado de pantalla* (apagada/salvapantallas/encendida) | luz *Pantalla* + interruptor *Salvapantallas* |
| Botones *Despertar pantalla* / *Dormir pantalla* | `light.turn_on` / `light.turn_off` |
| Interruptor *Salvapantallas activado* (en realidad apagado auto) | ajuste *Apagar automáticamente* en la barra lateral |
| Interruptor *Despertar al acercarse* | selector *Acercamiento* |
| Acercamiento *Despertar* / *Despertar y cerrar salvapantallas* | *Salvapantallas* / *Panel* |
| Despertar por notificación *siempre/importante/nunca* (solo app) | *Notificación* nada/salvapantallas/panel (barra lateral y app) |

Las automatizaciones que usaban las entidades eliminadas deben adaptarse.

</details>
