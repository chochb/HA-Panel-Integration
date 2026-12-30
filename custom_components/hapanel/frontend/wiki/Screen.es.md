# Control de pantalla

La pantalla pasa sola de **Panel de control** a **Salvapantallas** y a **Apagada**, y se activa al tocar, al acercarse o con notificaciones.

![Estados de la pantalla](../images/wiki/screen-states.es.svg)

## Configurar

![Área Pantalla en HA Panel](../images/wiki/screen-setup.es.jpg)

1. **HA Panel** en la barra lateral de HA › elegir la pantalla › área **Pantalla**.
2. **Sin tocar**: *Salvapantallas tras* y, opcionalmente, *Pantalla apagada automáticamente*.
3. **Despertar y mantener despierta**: qué hacen el toque, el acercamiento, las notificaciones y la presencia, ver [Presencia](Presence.md).
4. **Brillo**: automático según el sensor de luz o fijo.

El salvapantallas tiene su propia área, ver [Salvapantallas](Screensaver.md). **Sistema › Historial** muestra qué encendió o apagó la pantalla y por qué.

## Casos típicos

| Quiero … | Ajuste |
|---|---|
| que la pantalla se oscurezca cuando nadie la usa | *Sin tocar* › **Pantalla apagada automáticamente** |
| el salvapantallas cuando alguien pasa | *Despertar y mantener despierta* › **Acercamiento** = Salvapantallas |
| el panel cuando suena el timbre | automatización: `light.turn_on` en `light.<pantalla>_screen` |
| la pantalla apagada cuando la habitación está vacía | *Despertar y mantener despierta* o automatización `light.turn_off` |
| de noche sin pantalla negra, solo el salvapantallas | *Pantalla apagada automáticamente* desactivado, salvapantallas activado |

## En detalle

<!-- help:timing -->
<details><summary>Sin tocar</summary>
<a id="timing"></a>

![Sin tocar](../images/wiki/help/timeline.es.svg)

Sin uso, la pantalla pasa del panel de control al salvapantallas y luego se apaga. La línea de tiempo arriba en la tarjeta muestra los tiempos configurados.

*Salvapantallas tras*: espera hasta el salvapantallas (solo si está activado). *Pantalla apagada automáticamente* apaga después; *Apagar tras* cuenta desde el inicio del salvapantallas, sin salvapantallas desde el último toque.

Las automatizaciones pueden intervenir en cualquier momento: luz *Pantalla* apagada = pantalla apagada, encendida = panel de control; interruptor *Salvapantallas* encendido = iniciar y mantener el salvapantallas.

</details>
<!-- /help:timing -->

<!-- help:wake -->
<details><summary>Despertar y mantener despierta</summary>
<a id="wake"></a>
<a id="presence"></a>

![Despertar y mantener despierta](../images/wiki/help/wake.es.svg)

![Despertar y mantener despierta](../images/wiki/help/presencescreen.es.svg)

Qué despierta una pantalla apagada o termina el salvapantallas. El toque que despierta no activa nada; deslizar funciona al instante.

*Acercamiento* y *Notificación*: **Salvapantallas** despierta una pantalla apagada al salvapantallas y deja uno activo, **Panel de control** también termina el salvapantallas. Las notificaciones importantes siempre muestran el panel, las poco importantes nunca despiertan.

Con presencia (área **Hardware y presencia**): *Mientras haya alguien* = nada, salvapantallas (la pantalla no se apaga) o panel de control (ni salvapantallas ni apagado). *Cuando no hay nadie* = nada, salvapantallas o pantalla apagada.

*Al despertar*: si la pantalla estuvo apagada más de 10 s, el panel muestra esta vista.

</details>
<!-- /help:wake -->

<!-- help:brightness -->
<details><summary>Brillo</summary>
<a id="brightness"></a>

![Brillo](../images/wiki/help/lux.es.svg)

*Brillo automático* sigue al sensor de luz: mínimo hasta *Mínimo por debajo de*, máximo desde *Máximo por encima de*, gradual entre ambos.

Sin automático se aplica el control *Brillo* (1–100 %); ajusta directamente la luz *Pantalla*.

*En el salvapantallas*: brillo propio mientras está activo; 0 = igual que el panel de control.

</details>
<!-- /help:brightness -->

<details>
<summary>Entidades para automatizaciones</summary>

| Entidad | Estado | Encender | Apagar |
|---|---|---|---|
| Luz *Pantalla* (`light.<pantalla>_screen`) | encendida = panel o salvapantallas visible; brillo = brillo del panel | desde apagada: panel; un salvapantallas en marcha sigue | pantalla apagada |
| Interruptor *Salvapantallas* (`switch.<pantalla>_screensaver`) | activado = salvapantallas visible | muestra el salvapantallas ya y lo **mantiene** | panel |

**Mantener**: mientras HA ha activado el salvapantallas, la pantalla no se apaga sola. Un toque muestra el panel; tras el *Salvapantallas tras* vuelve el salvapantallas. Se deja de mantener cuando HA apaga el interruptor o la luz.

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
| sin toques durante el *Salvapantallas tras* | panel → salvapantallas (si está activado) |
| sin toques durante el *Apagar tras* | → apagada (solo con *Pantalla apagada automáticamente*) |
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
