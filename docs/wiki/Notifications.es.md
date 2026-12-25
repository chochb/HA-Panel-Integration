# Notificaciones, actividades en directo e insignias en vivo

Envía mensajes, barras de progreso, cuentas atrás y tarjetas a una pantalla, como a la app Companion de Home Assistant.

![Una actividad en directo se desliza y sigue como insignia pulsante en la fila de insignias de la vista](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/live-badges.svg)

## Configuración

1. Cada pantalla tiene la acción `notify.hapanel_<display>` (formato de la app Companion). Para varias pantallas o áreas usa `hapanel.notify`.
2. Envía un primer mensaje:
   ```yaml
   action: notify.hapanel_kitchen
   data:
     title: Puerta de entrada
     message: Han llamado al timbre
     data:
       tag: doorbell
       notification_icon: mdi:doorbell
   ```
3. Para una **actividad en directo** añade `live_update: true` y `progress` (o una cuenta atrás); reenvía con el mismo `tag` para actualizarla.
4. ¿Sin YAML? Crea un script desde el blueprint **HA Panel – Mitteilung, Live-Aktivität oder Karte** ([Blueprint](Notifications.md#blueprint)).

> [!TIP]
> Las automatizaciones escritas para `notify.mobile_app_*` funcionan con pocos o ningún cambio.

<a id="blueprint"></a>
## Blueprint: notificaciones sin YAML

La integración instala por sí misma el blueprint de script **HA Panel – Mitteilung, Live-Aktivität oder Karte**. Está en *Ajustes › Automatizaciones y escenas › Blueprints*.

1. Abrir los blueprints: [Abrir en Home Assistant](https://my.home-assistant.io/redirect/blueprints/)
2. Elige el blueprint y pulsa **Crear script**.
3. Selecciona pantallas o áreas y rellena título, texto, icono y color. Opcional: actividad en directo (progreso de un sensor en % o cuenta atrás hasta una marca de tiempo), una entidad o una tarjeta como ventana emergente.
4. Guarda y ejecuta el script. Ejecutarlo de nuevo actualiza la notificación; con *Beenden* activado desaparece.

Usa el script en automatizaciones como cualquier otra acción. Los campos de texto admiten plantillas, p. ej. `{{ states('sensor.lavadora_restante') }}`.

> [!TIP]
> ¿Falta el blueprint (p. ej. borrado)? Reinicia Home Assistant o [impórtalo aquí](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fraw.githubusercontent.com%2Fchochb%2FHA-Panel-Integration%2Fmain%2Fcustom_components%2Fhapanel%2Fblueprints%2Fscript%2Fnotify.yaml).

## Blueprints: timbre y pregunta a las pantallas

Desde la integración 3.2.0 se incluyen dos blueprints de automatización (mismo lugar, *Crear automatización*):

- **HA Panel – Türklingel auf den Displays** (timbre): al sonar, las pantallas elegidas se encienden, suenan y muestran la cámara de la puerta como ventana con **Öffnen** (abrir, ejecuta un script) y **Fertig** (listo). Una respuesta en una pantalla lo cierra en todas.
- **HA Panel – Frage an die Displays** (pregunta): con cualquier disparador, una pregunta con hasta tres respuestas; cada respuesta ejecuta su script. La primera respuesta la cierra en todas las pantallas.

## Casos típicos

| Si … | entonces … |
|---|---|
| la lavadora está en marcha | actividad en directo con `progress` desde su sensor, `entity_id` para tocar |
| suena el timbre | `popup: true` + `card` (cámara) abre un pop-up al instante |
| la actividad no debe tapar el panel | `badge: true`: aparece como insignia en vivo |
| ha terminado | `message: clear_notification` con el mismo `tag` |
| no hay nadie en la habitación | las actividades esperan invisibles ([Presencia](Presence.md)) |
| deslizas una actividad en directo | sigue como insignia; toca la insignia para verla otra vez |
| quieres tranquilidad | mantén pulsada una notificación › silenciar (esta, todas o un rato) |

<!-- help:live-badges -->
<a id="live-badges"></a>

## Insignias en vivo

![Insignias en vivo](../images/wiki/help/badges.es.svg)

Las actividades en vivo, como la colada o la reproducción, aparecen como barras luminosas en el borde. Al deslizarlas para descartarlas, se convierten en insignias en la fila de insignias de la vista.

La ubicación determina dónde aparecen las insignias en vivo entre las existentes: antes, centradas o después. Elige todas las vistas o vistas seleccionadas. Si se activa, se crea una fila de insignias en las vistas que no tienen una y se oculta cuando no hay actividad en vivo.

<!-- /help:live-badges -->

<details>
<summary>Todos los campos <code>data</code></summary>

| Campo | Efecto |
|---|---|
| `tag` | sustituye una notificación con el mismo tag; necesario para `clear_notification` y actualizaciones en directo |
| `notification_icon`, `color` | icono y color del banner |
| `image` | imagen en el banner (ruta de HA o URL) |
| `actions` | botones (`action`, `title`, `uri`); pulsar lanza `mobile_app_notification_action` como la app Companion |
| `sticky`, `timeout` | se queda hasta descartarla / desaparece tras _n_ segundos |
| `importance` / `priority` | las notificaciones `high` suenan aunque el sonido esté en *solo importantes* |
| `sound` | `true` / `false` por notificación |
| `live_update`, `progress`, `progress_max` | actividad en directo con barra de progreso |
| `chronometer`, `when`, `when_relative` | actividad en directo con cuenta atrás |
| `badge_text` | texto de la insignia en vivo junto al icono: `auto` = solo el valor (tiempo restante de la cuenta atrás, p. ej. `42 min` / `1:05 h`, si no progreso en %), vacío (`""`) = solo icono, cualquier otro texto tal cual (p. ej. `180 °C`); sin él = título y progreso (app 3.4.5+) |
| `end_when` | `{entity_id: sensor.lavadora, state: [off, idle]}` termina la actividad en directo por sí sola en cuanto la entidad alcanza uno de estos estados o deja de existir – también tras reiniciar Home Assistant, si la automatización que iba a enviar `clear_notification` se interrumpió (integración 3.1.4+). Sin `timeout` ni `end_when`, una actividad en directo termina 8 horas después de su última actualización |
| `tap_action`, `hold_action` | como en el panel: `navigate`, `more-info`, `toggle`, `perform-action`, `url`; o `clickAction` / `longClickAction` como texto (ruta, `entityId:<id>`, `#pop-up`) |
| `entity_id` (o `clickAction: entityId:<id>`) | tocar abre la vista con la entidad y su diálogo de más información |
| `card` | una configuración de tarjeta como en el panel, o una lista: tocar la notificación la muestra como pop-up |
| `card_size` | tamaño de ese pop-up: `normal` (por defecto), `wide`, `fullscreen` |
| `popup` | `true` abre el pop-up de tarjeta en cuanto llega la notificación – con `timeout` se cierra junto con la notificación (app 3.3.2b2+) |

Mensajes especiales: `clear_notification` (con `data.tag`), `command_screen_on`, `command_screen_off`.
Deslizar una notificación lanza `mobile_app_notification_cleared`.

Si una pantalla está sin conexión, las notificaciones quedan en HA y se entregan al reconectar.

</details>

<details>
<summary>Ejemplos de actividad en directo</summary>

```yaml
action: notify.hapanel_kitchen
data:
  title: Washing machine
  message: 40 min left
  data:
    tag: washer
    live_update: true
    progress: 60
    progress_max: 100
    notification_icon: mdi:washing-machine
```

Reenviar con el mismo `tag` la actualiza; `message: clear_notification` la termina.

Añade `entity_id` (p. ej. `switch.washing_machine`) para que tocar la insignia en vivo abra esa entidad.

Actividad en directo que aparece **directamente como insignia** (sin barra), sea cual sea el ajuste de la pantalla:

```yaml
action: notify.hapanel_kitchen
data:
  title: Washing machine
  message: 40 min left
  data:
    tag: washer
    live_update: true
    badge: true          # true = badge right away, false = always as bar; omit = display setting
    progress: 60
    progress_max: 100
    notification_icon: mdi:washing-machine
    entity_id: switch.washing_machine
```

Para todas las pantallas: `hapanel.notify` con todas las pantallas o áreas; cada pantalla decide cómo mostrarla (modo
insignia, salvapantallas, [presencia](Presence.md)).

</details>

<details>
<summary>Ejemplo de pop-up de tarjeta</summary>

```yaml
action: notify.hapanel_living_room_wall_display_xl
data:
  title: Front door
  message: Someone is at the door
  data:
    tag: door
    importance: high
    popup: true
    card:
      type: picture-entity
      entity: camera.front_door
```

</details>

<details>
<summary>Acción <code>hapanel.notify</code> y blueprint</summary>

`hapanel.notify` acepta pantallas (`device_id`) o áreas (`area_id`) como destino y los mismos `message`, `title` y `data`
que `notify.hapanel_*`: práctico para varias pantallas a la vez.

La integración también coloca el blueprint de script **HA Panel – Mitteilung, Live-Aktivität oder Karte** en *Ajustes ›
Automatizaciones y escenas › Blueprints*. Crea un script a partir de él, elige las pantallas y rellena título, texto,
icono, color, actividad en directo (progreso desde un sensor en %, cuenta atrás hasta un sensor de marca de tiempo),
entidad y tarjeta. Ejecutar el script de nuevo actualiza la notificación; con el campo *Beenden* se elimina. Los campos
de texto aceptan plantillas.

</details>

<details>
<summary>Insignias en vivo</summary>

Una actividad en directo que deslizas no desaparece: sigue como **insignia en vivo** en la fila de insignias arriba en la
vista, junto a tus insignias normales:

- **Desliza hacia arriba, a la derecha o del todo a la izquierda** para convertirla en insignia. (Medio deslizamiento a la
  izquierda sigue mostrando *silenciar* y *eliminar*.)
- La insignia muestra icono, título y progreso en %; su borde late suavemente en el `color` de la notificación. Con `data.badge_text` muestra solo el valor (`auto`), solo el icono (`""`) o tu propio texto. Si la notificación trae `data.card`, mantener pulsada la insignia (o tocar, con *tocar = entidad*) abre esa tarjeta en lugar de Más información.
- Si la vista no tiene insignias, la fila se muestra solo para las insignias en vivo y se oculta al terminar.
- **Tocar:** muestra de nuevo la actividad. **Mantener**, o tocar la propia actividad, abre el diálogo de más información
  de `data.entity_id` como pop-up. En HA (*Insignias en vivo* › *Tocar una insignia*) puedes invertirlo: tocar = entidad,
  mantener = actividad.
- **Reproducción y tiempo** (app 3.3.6 / integración 3.1.5): si `data.entity_id` es un reproductor o una entidad meteorológica, `data.card` (con `popup`) o `clickAction` en la notificación deciden qué abre el toque; sin ellos se abre Más información. *Tocar reproducción* y *Tocar el tiempo* (*Salvapantallas* › *Reproducción* / *Tiempo*: tarjeta emergente, página o Más información) solo valen en el salvapantallas.
- Las actualizaciones con el mismo `tag` actualizan la insignia; `clear_notification` la quita.

En la pantalla (página de ajustes › *Notificaciones*):

| Ajuste | Opciones |
|---|---|
| Insignias en vivo | activadas (por defecto) / desactivadas – desactivadas: las actividades ocultas las muestra la barra luminosa como antes |
| Mostrar en | todas las vistas (por defecto) / solo vista de inicio |
| Posición | centro (por defecto) / a la izquierda de la primera insignia / a la derecha de la última |

Por pantalla en Home Assistant (barra lateral *HA Panel* › pantalla › **Insignias en vivo**):

| Ajuste | Opciones |
|---|---|
| Mostrar actividad en directo | **Como barra** (por defecto: aparece grande arriba, deslizar la convierte en insignia) / **Como insignia** (aparece directamente como insignia y desaparece al terminar; tocar la abre en grande) |
| En el salvapantallas | desactivado (por defecto) / activado – las actividades en curso aparecen como insignias arriba en el salvapantallas |
| Tocar en salvapantallas | **Sigue activo** (detalles sobre el salvapantallas) / **Salir** (como cualquier toque, luego detalles en el panel) |

`data.badge` en una notificación sustituye *Mostrar actividad en directo* para esa actividad. Con la
[presencia](Presence.md), una pantalla puede ocultar actividades e insignias mientras no hay nadie.

</details>

<details>
<summary>En la pantalla: pila, deslizar, silenciar</summary>

- Los banners aparecen arriba con tu tema. Varios abiertos **se apilan como en iOS**; toca la pila para desplegarla
  (número, *menos*, *borrar todo*).
- Las actividades ocultas se convierten en insignias en vivo. Con ellas desactivadas, se enciende una **barra luminosa**
  en el borde superior (pulso, brillo, línea o nada); tócala o desliza hacia abajo para verlas de nuevo.
- **Medio deslizamiento a la izquierda** para *silenciar* y *eliminar*. Notificaciones normales: del todo a la izquierda
  elimina, arriba/abajo/derecha solo oculta. Actividades en directo: arriba, derecha o del todo a la izquierda las
  reduce a insignia.
- **Mantén pulsada** una notificación (sin `hold_action`) para silenciar: esta, todas las activas, o todas durante 15 min,
  1 h, 4 h o hasta las 7. Silenciado = sin banner, sin sonido, sin despertar.

</details>

<details>
<summary>Ajustes</summary>

En la pantalla: página de ajustes › **Notificaciones** (posición arriba/centro/abajo, distancia al borde, direcciones de
deslizamiento, sonido apagado/importantes/siempre, al llegar una notificación (nada/salvapantallas/panel, las importantes
siempre despiertan), tiempo en pantalla, estilo de la barra luminosa, sonido de prueba, insignias en vivo sí/no, todas
las vistas o vista de inicio, posición).
En HA: interruptor *Silenciar notificaciones*, sensor *Notificaciones* (número de notificaciones abiertas).

</details>
