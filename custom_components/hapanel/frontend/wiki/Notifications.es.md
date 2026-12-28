# Notificaciones, actividades en directo e insignias en vivo

Envía mensajes, barras de progreso, cuentas atrás y tarjetas a una pantalla, como a la app Companion de Home Assistant.

![Una actividad en directo se desliza y sigue como insignia pulsante en la fila de insignias de la vista](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/live-badges.svg)

**En esta página:** [Inicio rápido](#quick-start) · [Blueprint](#blueprint) · [Tocar y mantener](#tap-and-hold) ·
[Actividades en directo](#live-activities) · [Insignias en vivo](#live-badges) · [Tarjetas](#cards) · [Todos los campos](#all-fields) ·
[En la pantalla](#on-the-display) · [Ajustes](#settings)

<a id="quick-start"></a>
## Inicio rápido

1. Cada pantalla tiene la acción `notify.hapanel_<display>` (formato Companion App). Para varias pantallas o áreas usa `hapanel.notify`.
2. Enviar un primer mensaje:
   ```yaml
   action: notify.hapanel_kitchen
   data:
     title: Puerta principal
     message: Han llamado al timbre
     data:
       tag: doorbell
       notification_icon: mdi:doorbell
   ```
3. Enviarla de nuevo con el mismo `tag` la actualiza; `message: clear_notification` (con el `tag`) la elimina.
4. Sin YAML: crea un script desde el [blueprint](#blueprint).

> [!TIP]
> Las automatizaciones para `notify.mobile_app_*` funcionan con pocos o ningún cambio.

### Casos típicos

| Si … | entonces … |
|---|---|
| la lavadora está en marcha | actividad en directo con `progress` de su sensor, `badge_text: auto` muestra el tiempo restante en la insignia |
| llaman al timbre | `popup: true` + `card` (cámara) abre un pop-up al instante |
| tocar debe mostrar un termostato en vez de Más información | `entity_id: climate.salon` + `card: thermostat` |
| la actividad no debe tapar el panel | `badge: true`: aparece como insignia en vivo |
| ha terminado | `end_when` la termina sola, o `message: clear_notification` con el mismo `tag` |
| no hay nadie en la sala | las actividades esperan invisibles ([Presencia](Presence.md)) |
| necesitas calma | mantener una notificación › silenciar (esta, todas o un rato) |

<a id="blueprint"></a>
## Blueprint: notificaciones sin YAML

La integración instala sola el blueprint de script **HA Panel – Mitteilung, Live-Aktivität oder Karte**
(*Ajustes › Automatizaciones y escenas › Blueprints*). Crea un script: ejecutarlo envía, volver a ejecutarlo actualiza,
con *Beenden* activado desaparece. Los campos de texto admiten plantillas, p. ej. `{{ states('sensor.lavadora_restante') }}`.

1. Abrir blueprints: [Abrir en Home Assistant](https://my.home-assistant.io/redirect/blueprints/)
2. Elige el blueprint y pulsa **Crear script**.

| Sección | Campos | Se convierte en |
|---|---|---|
| Ziel (destino) | pantallas o áreas, *Kennung* | destino, `tag` |
| Inhalt (contenido) | título, texto, icono, color, importancia, permanece, desaparece tras, imagen, sonido | `title`, `message`, `notification_icon`, `color`, `importance`, `sticky`, `timeout`, `image`, `sound` |
| Live-Aktivität | como actividad en directo, progreso desde entidad, cuenta atrás hasta, visualización (barra/insignia), termina sola en estado, texto de la insignia | `live_update`, `progress`, `chronometer`/`when`, `badge`, `end_when`, `badge_text` |
| Tippen und Halten (tocar y mantener) | entidad, tipo de tarjeta, tarjeta, tamaño, mostrar tarjeta al instante, acción al tocar, acción al mantener | `entity_id`, `card`, `card_size`, `popup`, `tap_action`, `hold_action` |

La sección *Tasten und Hervorhebung* (botones y resaltado) añade botones de temporizador para un nombre de temporizador, `actions` propias, el borde luminoso y un sonido repetido.

> [!TIP]
> ¿Falta el blueprint (p. ej. borrado)? Reinicia Home Assistant o [impórtalo aquí](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fraw.githubusercontent.com%2Fchochb%2FHA-Panel-Integration%2Fmain%2Fcustom_components%2Fhapanel%2Fblueprints%2Fscript%2Fnotify.yaml).

**Timbre y pregunta:** vienen dos blueprints de automatización (mismo sitio, *Crear automatización*):
**HA Panel – Türklingel auf den Displays** despierta las pantallas y muestra la cámara de la puerta con *Öffnen*
(ejecuta tu script) y *Fertig*; **HA Panel – Frage an die Displays** hace una pregunta con hasta tres respuestas, cada
una ejecuta su propio script. La primera respuesta en una pantalla la cierra en todas.

<a id="tap-and-hold"></a>
## Qué abren tocar y mantener

Una regla para banners, actividades en directo e insignias: **primero `tap_action` / `hold_action`, luego la `card`,
luego la `entity_id`** (Más información).

| Dónde | Tocar | Mantener |
|---|---|---|
| Banner | `tap_action`, si no `card`, si no la vista con `entity_id` | `hold_action`, si no el menú de silencio |
| Actividad en directo (grande) | `tap_action`, si no `card`, si no Más información de `entity_id` | `hold_action`, si no el menú de silencio |
| Insignia (*Tocar una insignia: actividad*, por defecto) | despliega la actividad | `card`, si no Más información de `entity_id` |
| Insignia (*Tocar una insignia: entidad*) | `card`, si no Más información de `entity_id` | despliega la actividad |
| Insignia en el salvapantallas | como la insignia; *Tocar en el salvapantallas* decide si se queda | – |

Una tarjeta sin `entity_id` también funciona (app 3.4.5+); antes, mantener una insignia solo abría Más información.
Reproductores y entidades de tiempo: ver *Tocar en reproducción/tiempo* en [Insignias en vivo](#live-badges).

<a id="live-activities"></a>
## Actividades en directo

```yaml
action: notify.hapanel_kitchen
data:
  title: Lavadora
  message: quedan 40 min
  data:
    tag: washer
    live_update: true
    progress: 60
    progress_max: 100
    notification_icon: mdi:washing-machine
    entity_id: switch.washing_machine
    end_when: {entity_id: sensor.washer_state, state: [off, idle]}
```

- **Progreso:** `progress` / `progress_max`. **Cuenta atrás:** `chronometer: true` + `when` (marca de tiempo, o segundos con `when_relative: true`).
- **Actualizar:** enviar de nuevo con el mismo `tag`. **Terminar:** `end_when` la termina sola en cuanto la entidad alcanza
  uno de los estados o deja de existir – también tras reiniciar Home Assistant (integración 3.1.4+); si no,
  `message: clear_notification`. Sin `timeout` ni `end_when`, una actividad termina 8 horas después de la última actualización.
- **Barra o insignia:** `badge: true` la muestra al instante como insignia (sin barra), `badge: false` siempre como barra;
  sin él = ajuste de la pantalla *Mostrar actividad en directo*.
- A todas las pantallas: `hapanel.notify` con todas las pantallas o áreas; cada pantalla decide cómo mostrarla
  (modo insignia, salvapantallas, [presencia](Presence.md)).

<a id="voice-timers"></a>

### Temporizadores por voz y de automatizaciones

- Los **temporizadores por voz** (*«Pon un temporizador de pizza de 5 minutos»*, app 3.4.6+) aparecen solos como actividad en vivo en la pantalla a la que hablaste, sin automatización. Pausar, añadir tiempo y cancelar llegan directamente. Siguen los mismos ajustes (barra o insignia, salvapantallas, presencia).
- **Cuando termina un temporizador por voz**, la integración envía una notificación en vivo a la pantalla donde se puso – solo información, sin botones: un temporizador terminado ha terminado (se alarga mientras está en marcha). Tocarla o deslizarla la confirma; desaparece entonces en todas las pantallas y `mobile_app_notification_cleared` se dispara una vez con `tag: timer_<últimos 8 caracteres del ID>` – p. ej. para parar un script que suena en HomePods o la TV. Ajustes: *Temporizadores y actividades en vivo › Temporizador › Notificación al terminar el temporizador* (activada), *Sonido al terminar el temporizador*, *Timbre* y *Borde luminoso al terminar* (desactivado). Si tu propia automatización también avisa de temporizadores terminados, excluye ahí la pantalla del temporizador, o aparecerá dos veces.
- **Cambiar un temporizador por voz en marcha** (app 3.4.6+, integración 3.2.7+): toca su actividad en vivo (barra, insignia desplegada o salvapantallas) para *+5 min*, *Tiempo restante …* (control deslizante, fija el tiempo restante), *Pausa*/*Reanudar* y *Detener*. Estos botones cambian el propio temporizador; el evento `mobile_app_notification_action` se dispara como siempre con `tag: voice_timer:<id>`. *Pausa*/*Reanudar* desde la app 3.4.7, integración 3.2.8 (también para temporizadores reflejados de otras pantallas).
- **Sonido al terminar:** *Temporizadores y actividades en vivo › Temporizador › Sonido al terminar el temporizador* – *Apagado*, *Sonido del sistema*, *Alarma* o uno de los tonos de la palabra de activación – tres veces o hasta confirmar. Con el icono del ojo también como entidad de selección del dispositivo, p. ej. para apagarlo por automatización cuando no hay nadie. Los temporizadores también suenan con las notificaciones silenciadas (*Do not disturb*, *Sleep*); para silenciarlos en un modo, pon el sonido en *Apagado* dentro de ese modo (integración 3.2.8, app 3.4.7, ver [Modos](Modes.es.md)).
- Los **temporizadores** (`timer.*`) que inician automatizaciones o scripts no aparecen solos. Para ellos envía una actividad en vivo con tu propio `tag` (cuenta atrás con `chronometer: true` + `when`), a una o varias pantallas.
- No envíes además una actividad en vivo para un temporizador por voz: aparecería dos veces.
- Un temporizador por voz puesto en otro satélite (p. ej. un altavoz en otra habitación) no aparece en el panel.

<a id="timers"></a>

### Temporizadores sin voz, en otras pantallas y desde automatizaciones

Integración 3.2.7+, app 3.4.6+. Todos los ajustes de temporizador están en el área *Temporizadores y actividades en vivo*, tarjeta *Temporizador* (antes: *Voz › Pantalla*).

- **Una lista de temporizadores por pantalla (integración 3.2.8b3+, app 3.4.7b5+, Home Assistant 2026.12+):** cada pantalla tiene una lista de temporizadores (`timer_list.<pantalla>_temporizadores`; en modo ESPHome la del dispositivo ESPHome). Es el lugar central para todos los temporizadores: voz, automatizaciones y scripts (`timer_list.create_timer` con la lista de la pantalla, o `hapanel.start_timer`), gesto, botón y página de ajustes crean ahí sus temporizadores, y HA Panel los muestra según los ajustes de esta tarjeta. Así los temporizadores de la pantalla también aparecen en tarjetas de temporizador y en el móvil. Como los de ESPHome, están en la memoria de Home Assistant (se pierden al reiniciar). Solo sin lista o sin conexión la app inicia un temporizador local.
- **Tocar el temporizador** (por pantalla): *Mostrar botones* (por defecto: *+5 min*, *Tiempo restante …*, *Pausa*/*Reanudar*, *Parar*), *Tarjeta emergente* (`timer-list`, `custom:m3-timer-card` u otra tarjeta del panel con una lista de temporizadores – ajustes de la primera tarjeta de este tipo), *Abrir página* o *Más información* (la lista de temporizadores).
- **Iniciar sin voz:** función de gesto o tecla *Iniciar temporizador* (*Gestos y teclas*), o *Iniciar temporizador* en la página de ajustes de la pantalla. Un deslizador elige la duración.
- **Los temporizadores locales funcionan en la app:** también sin conexión con Home Assistant, sobreviven a un reinicio de la app y se ven igual que los temporizadores de voz: actividad en vivo con *+5 min*, *Tiempo restante …*, *Pausa*/*Reanudar* y *Parar*. El aviso de fin sigue los ajustes de temporizador de la pantalla (aviso, sonido, timbre, borde luminoso).
- **Mostrar temporizadores de otras pantallas:** con esta opción una pantalla también muestra los temporizadores de otras pantallas: misma actividad en vivo, mismos botones y el nombre de la pantalla debajo. Los botones cambian el temporizador donde funciona. Al terminar, cada pantalla muestra el aviso con sus propios ajustes; confirmarlo en una pantalla lo quita en todas.
- **Desde automatizaciones y scripts:** la acción `hapanel.start_timer` (*Iniciar temporizador*) con pantallas o áreas, `duration` y `name` opcional inicia el mismo temporizador local. Desde la integración 3.2.8b3 va a la lista de temporizadores de la pantalla (ver arriba).
- **Evento `hapanel_timer_finished`:** se dispara cuando termina un temporizador de pantalla (local o de voz) con `device_id`, `display`, `timer_name`, `duration` (s), `source` (`local` o `voice`), `timer_id` y `tag` (etiqueta del aviso de fin, para `clear_notification`).
- **Blueprint *HA Panel – Timer*:** ambas partes son opcionales. *Iniciar temporizador*: cualquier disparador (pulsador, mando Zigbee, hora) inicia un temporizador en las pantallas elegidas. *Temporizador terminado*: tus propias acciones (p. ej. sonido en altavoces), opcionalmente solo para ciertas pantallas o tipos de temporizador, y después quitar el aviso de fin tras unos segundos.

<!-- help:live-badges -->
<a id="live-badges"></a>

## Insignias en vivo

![Insignias en vivo](../images/wiki/help/badges.es.svg)

Las actividades en vivo, como la colada o la reproducción, aparecen como barras luminosas en el borde. Al deslizarlas para descartarlas, se convierten en insignias en la fila de insignias de la vista.

La ubicación determina dónde aparecen las insignias en vivo entre las existentes: antes, centradas o después. Elige todas las vistas o vistas seleccionadas. Si se activa, se crea una fila de insignias en las vistas que no tienen una y se oculta cuando no hay actividad en vivo.

<!-- /help:live-badges -->

- **Deslizar arriba, a la derecha o del todo a la izquierda** convierte una actividad en insignia (medio deslizamiento a la
  izquierda sigue mostrando *silenciar* y *borrar*). Si la vista no tiene insignias, aparece una fila solo para ellas.
- El borde late suavemente en el `color` de la notificación. Las actualizaciones con el mismo `tag` cambian la insignia;
  `clear_notification` la quita.
- **Texto de la insignia** (`badge_text`, app 3.4.5+):

  | `badge_text` | La insignia muestra | Ejemplo |
  |---|---|---|
  | sin definir | icono, título y progreso | icono, «Lavadora · 60 %» |
  | `auto` | solo el valor: tiempo restante, si no progreso, si no solo el icono | icono, «42 min» / «1:05 h» / «60 %» |
  | `""` (vacío) | solo el icono | icono |
  | cualquier texto | ese texto | icono, «180 °C» |

- **Reproducción y tiempo:** si `entity_id` es un reproductor o una entidad de tiempo, `card` (con `popup`) o `clickAction`
  deciden qué abre tocar; sin ellos Más información. *Tocar en reproducción* y *Tocar en tiempo*
  (*Salvapantallas* › *Reproducción* / *Tiempo*: tarjeta como pop-up, página o Más información) solo valen en el salvapantallas.

Por pantalla en Home Assistant (barra lateral *HA Panel* › pantalla › **Insignias en vivo**):

| Ajuste | Opciones |
|---|---|
| Mostrar actividad en directo | **como barra** (por defecto: grande arriba, deslizar la convierte en insignia) / **como insignia** (al instante, desaparece al terminar) |
| En el salvapantallas | activado (por defecto) / desactivado – las actividades en curso aparecen como insignias arriba |
| Tocar en el salvapantallas | **el salvapantallas se queda** (detalles encima) / **cerrar salvapantallas** (luego detalles en el panel) |
| Una fila (salvapantallas) | desactivado (por defecto) / activado – todas las insignias en una fila; si no caben con texto, solo iconos (app 3.4.5+) |
| Icono del modo | icono del modo activo (p. ej. No molestar) a la izquierda en la fila de insignias del salvapantallas |
| Fila de insignias | vistas, fila en vistas sin insignias, posición (izquierda / centro / derecha) |
| Tocar una insignia | **actividad** (por defecto: tocar despliega, mantener abre tarjeta/entidad) / **entidad** (al revés) |

En *Salvapantallas › Reproducción › Vista «Reproduciendo»* eliges dónde van las insignias mientras suena música:
**borde superior** (por defecto), **borde inferior** o **bajo reloj y tiempo**; reloj, tiempo y carátula dejan sitio (app 3.4.5+).
Con [presencia](Presence.md) una pantalla puede ocultar actividades e insignias mientras no hay nadie.

<a id="cards"></a>
## Tarjetas en notificaciones

`card` admite una tarjeta como en el panel, una lista de tarjetas (en pila) o – app 3.4.5+ – **solo el tipo de
tarjeta**. Una tarjeta sin `entity` recibe la `entity_id` de la notificación; así la entidad se abre como tarjeta de
termostato en vez de Más información:

```yaml
data:
  tag: heating
  entity_id: climate.living_room
  card: thermostat          # o custom:mushroom-climate-card, tile, …
```

Tarjeta completa con cámara que se abre al instante:

```yaml
action: notify.hapanel_living_room_wall_display_xl
data:
  title: Puerta principal
  message: Hay alguien en la puerta
  data:
    tag: door
    importance: high
    popup: true             # se abre al llegar; con timeout se cierra junto con la notificación
    card_size: wide         # normal (por defecto), wide, fullscreen
    card:
      type: picture-entity
      entity: camera.front_door
```

<a id="all-fields"></a>
<details>
<summary>Todos los campos <code>data</code></summary>

| Campo | Efecto |
|---|---|
| `tag` | reemplaza una notificación con el mismo tag; necesario para `clear_notification` y actualizaciones |
| `notification_icon`, `color` | icono y color del banner |
| `image` | imagen en el banner (ruta HA o URL) |
| `actions` | botones (`action`, `title`, `uri`); pulsar lanza `mobile_app_notification_action` como la Companion App |
| `actions` → `behavior: duration` | el botón abre primero una pequeña tarjeta con un control deslizante de duración; el evento incluye además `duration` (segundos) (app 3.4.6+) |
| `actions` → `HAPANEL_TIMER_ADD` / `HAPANEL_TIMER_DONE` | botones de temporizador: nuevo temporizador llamado `timer_name` en el `timer_list` de la pantalla (duración del `duration` del botón o del control deslizante) / solo confirmar; la notificación desaparece en todas las pantallas con el mismo `tag`, el evento llega como siempre. `timer_entity` opcional elige el `timer_list` (integración 3.2.7+) |
| `actions_visible` | `true` muestra los botones enseguida en lugar de al mantener pulsado |
| `edge_glow` | `true` o un color: el borde de la pantalla parpadea mientras la notificación está abierta (no plegada) |
| `sound_repeat` | reproduce el sonido _n_ veces (cada 3 s) mientras la notificación está abierta |
| `sticky`, `timeout` | permanece hasta deslizar / desaparece tras _n_ segundos |
| `importance` / `priority` | `high` suena aunque el sonido esté en *solo importantes* |
| `sound` | `true` / `false` por notificación |
| `sound` | también un nombre: `alarm` (alarma, unos 3 s) o `blip` / `chime` / `computer` / `robot` / `click` (tonos de la palabra de activación; app 3.4.6+) |
| `live_update`, `progress`, `progress_max` | actividad en directo con barra de progreso |
| `chronometer`, `when`, `when_relative` | actividad en directo con cuenta atrás |
| `badge` | `true` = al instante como insignia, `false` = siempre como barra; sin él = ajuste de la pantalla |
| `badge_text` | texto de la insignia: `auto` = solo el valor (tiempo restante, si no %), `""` = solo icono, si no este texto; sin él = título y progreso (app 3.4.5+) |
| `end_when` | `{entity_id: sensor.lavadora, state: [off, idle]}` termina la actividad en uno de estos estados o si la entidad desaparece, también tras reiniciar (integración 3.1.4+) |
| `tap_action`, `hold_action` | como en el panel: `navigate`, `more-info`, `toggle`, `perform-action`, `url`; o `clickAction` / `longClickAction` como texto (ruta, `entityId:<id>`, `#pop-up`) |
| `entity_id` (o `clickAction: entityId:<id>`) | entidad para tocar/mantener: Más información, o insertada en la `card` |
| `card` | tarjeta, lista de tarjetas o solo el tipo de tarjeta (app 3.4.5+); ver [Tarjetas](#cards) |
| `card_size` | tamaño del pop-up: `normal` (por defecto), `wide`, `fullscreen` |
| `popup` | `true` abre el pop-up de tarjeta al llegar la notificación – con `timeout` se cierra junto con ella (app 3.3.2b2+) |

Mensajes especiales: `clear_notification` (con `data.tag`), `command_screen_on`, `command_screen_off`.
Deslizar una notificación lanza `mobile_app_notification_cleared`.
Mientras una pantalla está desconectada, HA guarda las notificaciones y las entrega al reconectar.

`hapanel.notify` admite pantallas (`device_id`) o áreas (`area_id`) y los mismos `message`, `title` y `data` que
`notify.hapanel_*`.

</details>

<a id="on-the-display"></a>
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

<a id="settings"></a>
<details>
<summary>Ajustes</summary>

En la pantalla: página de ajustes › **Notificaciones** (posición arriba/centro/abajo, distancia al borde, direcciones de
deslizamiento, sonido apagado/importantes/siempre, al llegar una notificación (nada/salvapantallas/panel, las importantes
siempre despiertan), tiempo en pantalla, estilo de la barra luminosa, sonido de prueba, insignias en vivo sí/no, todas
las vistas o vista de inicio, posición).
En HA: interruptor *Silenciar notificaciones*, sensor *Notificaciones* (número de notificaciones abiertas).

</details>
