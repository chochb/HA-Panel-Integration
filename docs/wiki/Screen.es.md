# Control de pantalla

La pantalla pasa sola de **Panel de control** a **Salvapantallas** y a **Apagada**, y se activa al tocar, al acercarse o con notificaciones.

![Estados de la pantalla](../images/wiki/screen-states.es.svg)

## Configurar

![Área Pantalla en HA Panel](../images/wiki/screen-setup.es.jpg)

1. **HA Panel** en la barra lateral de HA › elegir la pantalla › área **Pantalla**.
2. **Temporización**: **apagar automáticamente** la pantalla tras un tiempo (opcional).
3. **Activación**: elegir qué hacen el toque, el acercamiento y las notificaciones.
4. **Presencia** (opcional): reaccionar a las personas en la habitación, ver [Presencia](Presence.md).
5. **Brillo**: fijo o según el sensor de luz.

El salvapantallas tiene su propia área, ver [Salvapantallas](Screensaver.md). **Sistema › Historial** muestra qué encendió o apagó la pantalla y por qué.

## Casos típicos

| Quiero … | Ajuste |
|---|---|
| que la pantalla se oscurezca cuando nadie la usa | *Temporización* › **Apagar automáticamente** |
| el salvapantallas cuando alguien pasa | *Activación* › **Acercamiento** = Salvapantallas |
| el panel cuando suena el timbre | automatización: `light.turn_on` en `light.<pantalla>_screen` |
| la pantalla apagada cuando la habitación está vacía | *Presencia* o automatización `light.turn_off` |
| de noche sin pantalla negra, solo el salvapantallas | *Apagar automáticamente* desactivado, salvapantallas activado |

<!-- help:timing -->
<a id="timing"></a>

## Temporización

![Temporización](../images/wiki/help/timeline.es.svg)

En reposo, la pantalla pasa por estas fases. El toque, el acercamiento o las notificaciones reinician el tiempo según *Activación*.

*Apagar automáticamente* apaga la pantalla tras el *Tiempo hasta apagar la pantalla*; con salvapantallas, el tiempo cuenta desde que empieza. Las automatizaciones pueden intervenir siempre: luz *Pantalla* apagada = pantalla apagada, encendida = panel; interruptor *Salvapantallas* activado = iniciar y mantener el salvapantallas.

<!-- /help:timing -->

<!-- help:wake -->
<a id="wake"></a>

## Activación

![Activación](../images/wiki/help/wake.es.svg)

Lo que despierta una pantalla oscura o termina el salvapantallas. El toque que despierta no activa nada; los deslizamientos funcionan enseguida.

*Acercamiento* y *Notificación*: **Salvapantallas** despierta una pantalla oscura al salvapantallas y deja en paz uno que ya está en marcha, **Panel de control** también termina el salvapantallas. Las notificaciones importantes siempre muestran el panel, las de baja prioridad nunca despiertan la pantalla.

<!-- /help:wake -->

<!-- help:brightness -->
<a id="brightness"></a>

## Brillo

![Brillo](../images/wiki/help/lux.es.svg)

El brillo automático sigue al sensor de luz: mínimo por debajo del umbral oscuro, máximo por encima del umbral claro, gradual entre ambos. Sin él, el brillo queda fijo; se cambia con la luz *Pantalla* en Home Assistant o en la pantalla.

<!-- /help:brightness -->

<!-- help:presence -->
<a id="presence"></a>

## Presencia

![Presencia](../images/wiki/help/presencescreen.es.svg)

Cuando no hay nadie: nada, salvapantallas o pantalla apagada. Mientras hay alguien: *Salvapantallas* = la pantalla no se apaga, *Panel de control* = ni salvapantallas ni apagado. El toque y las automatizaciones siguen funcionando.

<!-- /help:presence -->

## En detalle

<details>
<summary>Entidades para automatizaciones</summary>

| Entidad | Estado | Encender | Apagar |
|---|---|---|---|
| Luz *Pantalla* (`light.<pantalla>_screen`) | encendida = panel o salvapantallas visible; brillo = brillo del panel | desde apagada: panel; un salvapantallas en marcha sigue | pantalla apagada |
| Interruptor *Salvapantallas* (`switch.<pantalla>_screensaver`) | activado = salvapantallas visible | muestra el salvapantallas ya y lo **mantiene** | panel |

**Mantener**: mientras HA ha activado el salvapantallas, la pantalla no se apaga sola. Un toque muestra el panel; tras el *Tiempo hasta el salvapantallas* vuelve el salvapantallas. Se deja de mantener cuando HA apaga el interruptor o la luz.

Atributos: `bildschirmschoner` (luz: salvapantallas visible), `gehalten` (interruptor: mantenido), `ausloeser` (causa del último cambio: `touch`, `proximity`, `notification`, `ha`, `timer`, `app`).

```yaml
# Baño: salvapantallas mientras hay alguien, apagada cuando la habitación está vacía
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

</details>

<details>
<summary>Reglas</summary>

| Evento | Efecto |
|---|---|
| sin toques durante el *Tiempo hasta el salvapantallas* | panel → salvapantallas (si está activado) |
| sin toques durante el *Tiempo hasta apagar la pantalla* | → apagada (solo con *Apagar automáticamente*) |
| toque | panel (desde apagada solo con *Toque* activado) |
| acercamiento / notificación | despierta al destino elegido; solo sube el estado, nunca lo baja |
| notificación importante (`importance`/`priority` high o max) | siempre el panel; low/min nunca despiertan |

</details>

<details>
<summary>Tabletas Android: apagar la pantalla de verdad</summary>

Las pantallas Shelly y el NSPanel Pro apagan la pantalla por sí mismas. Otras tabletas solo la oscurecen hasta que lo permites una vez en la tableta:

1. **Ajustes de HA Panel › Sistema › Mantenimiento y avanzado › Apagar la pantalla de verdad** → confirmar el diálogo de Android (*Bloquear la pantalla*, sin adb ni root).
2. **Optimización de batería** en el mismo sitio → *Sin restricciones*, para que la conexión siga con la pantalla apagada.

Después se activa con el botón de encendido, Home Assistant y el sensor de proximidad si lo hay. La detección de movimiento por cámara se pausa con la pantalla apagada.

</details>
