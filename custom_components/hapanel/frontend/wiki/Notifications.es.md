# Notificaciones, temporizadores y actividades en vivo

Enviar mensajes, barras de progreso, cuentas atrás y tarjetas a una pantalla, como a la app Companion de Home Assistant. Los temporizadores por voz, gesto o automatización aparecen igual.

![Actividades en directo en la pantalla](../images/wiki/a/a-live.webp)

1. **Actividad en directo** con progreso, p. ej. la lavadora; el mismo `tag` la actualiza.
2. **Aviso** con hora; deslizar lo aparta.
3. **Borde luminoso** arriba, p. ej. cuando termina un temporizador.

![Una actividad en vivo se desliza y sigue como insignia pulsante](../images/wiki/live-badges.es.svg)

<a id="quick-start"></a>

## Configurar

![Área Actividades en directo e insignias en HA Panel](../images/wiki/badges-setup.es.jpg)

1. **HA Panel** › pantalla › área **Actividades en directo e insignias**.
2. **Actividades en directo**: barra o insignia, tocar, solo con presencia.
3. **Insignias en el panel**: en qué vistas y dónde en la fila.
4. **Avisos desde Home Assistant**: plantillas listas para aviso, timbre y pregunta, sin YAML ([blueprints](#blueprint)).

El primer mensaje en YAML usa la acción `notify.hapanel_<pantalla>` (varias pantallas o áreas: `hapanel.notify`):

```yaml
action: notify.hapanel_cocina
data:
  title: Puerta principal
  message: Han llamado al timbre
  data:
    tag: timbre
    notification_icon: mdi:doorbell
```

Volver a enviar con el mismo `tag` = actualizar; `message: clear_notification` (con el `tag`) la quita. Los temporizadores tienen su propia área, ver [Temporizadores](#timers).

Las automatizaciones para `notify.mobile_app_*` funcionan con pocos o ningún cambio.

## Casos típicos

| Quiero … | Cómo |
|---|---|
| el tiempo restante de la lavadora | actividad en vivo con `progress`, `badge_text: auto` |
| la cámara de la puerta en cuanto llaman | `popup: true` + `card` (cámara), o blueprint *Türklingel* |
| una tarjeta de termostato al tocar en lugar de Más información | `entity_id: climate.salon` + `card: thermostat` |
| que la actividad no tape el panel | `badge: true` (insignia en vivo) |
| que termine sola | `end_when` con los estados finales |
| un temporizador de cocina sin voz | gesto/botón *Iniciar temporizador*, o `hapanel.start_timer` |
| una vista o la cámara de la puerta al sonar el timbre | `hapanel.navigate` o `hapanel.show_camera`, ver [abajo](#navigate-camera) |
| tranquilidad un rato | mantener una notificación › silenciar, o un [modo](Modes.md) |

## En detalle

<details><summary>Mostrar una vista o una cámara desde una automatización</summary>
<a id="navigate-camera"></a>

Dos acciones (integración 3.2.9, app 3.4.8) para pantallas o áreas. Ambas encienden la pantalla.

```yaml
# abrir una vista, volver a donde estaba la pantalla tras 2 minutos
action: hapanel.navigate
data:
  device_id: <pantalla>
  path: /dashboard-home/seguridad   # o solo "seguridad" para una vista del panel de la pantalla
  return_after: "00:02:00"

# cámara en directo a pantalla completa sobre la vista actual
action: hapanel.show_camera
data:
  area_id: pasillo
  entity_id: camera.timbre
  duration: "00:02:00"   # opcional, sin él la imagen queda hasta tocarla
  tag: puerta              # opcional
```

`show_camera` deja el panel como está debajo. Tocar la imagen la cierra. Una nueva llamada sustituye la imagen; `notify` con el mensaje `clear_notification` y el mismo `tag` la cierra, p. ej. cuando se ha abierto la puerta. La imagen llega por HLS como en las tarjetas de cámara, así que unos segundos por detrás del directo.

</details>

<details><summary>Blueprints: sin YAML</summary>
<a id="blueprint"></a>

La integración instala estos blueprints por sí misma (*Ajustes › Automatizaciones y escenas › Blueprints*, [abrir](https://my.home-assistant.io/redirect/blueprints/)):

| Blueprint | Crea | Hace |
|---|---|---|
| **HA Panel – Mitteilung, Live-Aktivität oder Karte** | script | mensaje, actividad en vivo o tarjeta; ejecutar de nuevo = actualizar, con *Beenden* = quitar |
| **HA Panel – Türklingel auf den Displays** | automatización | despierta las pantallas, muestra la cámara de la puerta con *Öffnen* y *Fertig* |
| **HA Panel – Frage an die Displays** | automatización | pregunta con hasta tres respuestas, cada una ejecuta un script |
| **HA Panel – Timer** | automatización | inicia temporizadores (botón, mando, hora) y/o reacciona a temporizadores terminados |

En **HA Panel** cada plantilla aparece también donde se necesita: área **Actividades en directo e insignias**, tarjeta **Avisos desde Home Assistant** (notificación, timbre, pregunta), y área **Temporizador**, tarjeta *Iniciar temporizadores* (fila *Desde automatizaciones*). La fila indica si ya se usa; *Abrir* lleva a los blueprints en Home Assistant, *Mostrar* lista las automatizaciones o scripts que ya la usan.

Los campos de texto admiten plantillas, p. ej. `{{ states('sensor.lavadora_restante') }}`. ¿Falta el blueprint? Reiniciar Home Assistant o [importarlo](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fraw.githubusercontent.com%2Fchochb%2FHA-Panel-Integration%2Fmain%2Fcustom_components%2Fhapanel%2Fblueprints%2Fscript%2Fnotify.yaml).

</details>

<details><summary>Actividades en vivo</summary>
<a id="live-activities"></a>

```yaml
action: notify.hapanel_cocina
data:
  title: Lavadora
  message: quedan 40 min
  data:
    tag: lavadora
    live_update: true
    progress: 60
    progress_max: 100
    notification_icon: mdi:washing-machine
    entity_id: switch.lavadora
    end_when: {entity_id: sensor.lavadora_estado, state: [off, idle]}
```

| Campo | Efecto |
|---|---|
| `progress` / `progress_max` | barra de progreso |
| `chronometer: true` + `when` | cuenta atrás (marca de tiempo, o segundos con `when_relative: true`) |
| `end_when` | termina sola en uno de los estados o cuando la entidad desaparece, también tras un reinicio |
| `badge` | `true` = insignia en vivo enseguida, `false` = siempre barra, omitido = ajuste de la pantalla |
| `badge_text` | `auto` = solo el valor (tiempo restante, si no %), `""` = solo icono, si no el texto |

Sin `timeout` ni `end_when`, una actividad en vivo termina 8 horas después de su última actualización. Enviada a varias pantallas, cada una decide cómo mostrarla (insignia, salvapantallas, [presencia](Presence.md)).

</details>

<details><summary>Temporizadores</summary>
<a id="voice-timers"></a>
<a id="timers"></a>

Cada pantalla tiene una lista de temporizadores (`timer_list.<pantalla>_timers`, Home Assistant 2026.12+). Todos los temporizadores llegan ahí: voz (*«Pon un temporizador de pizza de 5 minutos»*), gesto o botón *Iniciar temporizador*, la página de ajustes de la pantalla, `timer_list.create_timer` y `hapanel.start_timer`. También aparecen en tarjetas de temporizador y en los móviles. Sin lista ni conexión, la app ejecuta un temporizador local.

![Área Temporizador en HA Panel](../images/wiki/timer-setup.es.jpg)

1. **HA Panel** › pantalla › área **Temporizador**.
2. **Iniciar temporizadores**: por voz, gesto, botón o desde automatizaciones.
3. **Qué temporizadores**: temporizadores de otras pantallas y servicios, cómo aparecen, tocar el temporizador.
4. **Al terminar**: mensaje y borde luminoso, tono, duración y volumen, sonar solo con presencia.

Los ajustes en detalle:

| Ajuste | Efecto |
|---|---|
| Tocar el temporizador | *Mostrar botones* (+5 min, tiempo restante, pausa/reanudar, parar), *Tarjeta como ventana*, *Abrir página* o *Más información* |
| Temporizadores de otras pantallas | la misma actividad en vivo con el nombre de la pantalla; los botones actúan donde corre el temporizador |
| Temporizadores de otros servicios | temporizadores que no vienen de HA Panel, p. ej. ayudantes de temporizador, temporizadores de Google Home o Alexa, fin de programa de aparatos; ver [abajo](#timers-of-other-services) |
| Aviso en la pantalla | aviso de fin en la pantalla; confirmarlo lo quita en todas partes; Borde luminoso: el borde de la pantalla late |
| Suena en | *En ningún sitio* (solo el mensaje, p. ej. si una automatización se encarga del sonido), *Pantalla*, *Altavoz* (la pantalla queda en silencio; si el altavoz no está disponible, suena la pantalla) o *Ambos*. Con *Altavoz* y *Ambos* sigue debajo el **altavoz** (propuesto desde el salvapantallas de música). Se puede ajustar por [modo](Modes.md) (p. ej. *Dormir*: *En ningún sitio*); de fábrica suenan en todos los modos |
| Tono | un sonido para pantalla y altavoz: sonido del sistema, alarma, los sonidos del asistente de voz, los tonos **Oxygen … Argon** (Android) y **Voice PE** o un **archivo propio** (`/local/…`, `/media/…`). Los tonos suenan igual en todas partes; con los demás, el altavoz reproduce un gong. *Escuchar* lo reproduce |
| Duración del tono | corto (3×), 30 s, 1, 2 o 5 min, o hasta confirmar (máx. 10 min); pantalla y altavoz |
| Anunciar | *Nombre*: el altavoz suena y además dice «El temporizador … ha terminado»; el sonido baja durante el anuncio. Sin gong de Music Assistant antes del sonido · *Nombre + estancia*: para temporizadores de otras pantallas: el altavoz de esta pantalla dice además dónde estaba («El temporizador Pizza de la habitación Cocina ha terminado»); habitación = área de la pantalla; si no, su nombre |
| Sonar solo si hay alguien | *Ajenos*: para temporizadores de otras pantallas: suena aquí (y en el altavoz de esta pantalla) solo si la presencia de la pantalla detecta a alguien; si no, el aviso llega en silencio y empieza a sonar si alguien entra mientras aún suena. Sin presencia: como esté configurado. La pantalla donde corría el temporizador siempre suena · *Todos*: para temporizadores iniciados en esta pantalla: si la presencia no detecta a nadie aquí, la pantalla y su altavoz se quedan en silencio, pero solo si al menos otra pantalla suena porque allí hay alguien; si no, suena aquí como siempre (respaldo). Si alguien llega mientras aún suena, suena también aquí. Los temporizadores que la app inicia sin Home Assistant siempre suenan aquí. Desactivado de fábrica |
| Volumen del timbre | volumen del altavoz mientras suena (20–100 %). Después, HA Panel restablece el volumen anterior, también tras detenerlo en la pantalla, por voz o con Siri; la música que sonaba continúa con el volumen anterior. Predeterminado: como el reproductor |

**Parar el tono:** toca o desliza el aviso final en cualquier pantalla, di la palabra de activación o **«Stop»** mientras suena (sin palabra de activación, como en el Voice PE), o para el altavoz – p. ej. *«Oye Siri, para»* en un HomePod. Así todo queda en silencio en cada pantalla y altavoz.

Para automatizaciones: eventos `hapanel_timer_finished` (`device_id`, `display`, `timer_name`, `duration`, `source`, `timer_id`, `tag`), `hapanel_timer_acknowledged` (`tag`, `device_id`, `display`, `source`: `display`, `voice` o `speaker`), acción `hapanel.start_timer` (pantallas o áreas, `duration`, `name`). No envíes otra actividad en vivo para un temporizador de voz, aparecería dos veces. Ayudantes de temporizador (`timer.*`) y temporizadores de otros servicios: ver abajo.

<a id="timers-of-other-services"></a>

### Temporizadores de otros servicios

En **Temporizadores de otros servicios** eliges entidades de temporizador por pantalla (ayudantes de temporizador, listas de temporizadores, sensores con lista de temporizadores). Sus temporizadores se ven y se comportan como los propios de HA Panel (actividad en vivo, insignia, aviso de fin, timbre según los ajustes de esta pantalla, *Sonar solo con presencia*, *Anunciar la habitación*). HA Panel reconoce solo el tipo de entidad:

| Entidad | Ejemplos | Botones |
|---|---|---|
| Ayudante `timer.*` | ayudantes, automatizaciones | pausa/reanudar, +5 min, tiempo restante, parar |
| Lista `timer_list.*` | Voice PE, satélites ESPHome, otras integraciones (HA 2026.12+) | lo que admita la lista |
| Lista en un atributo | Google Home `sensor.<habitacion>_timers` (`timers`), Alexa Media `sensor.<echo>_next_timer` (`sorted_active`), HOMEii (`timers`) | ninguno; Google: parar |
| Hora de fin o tiempo restante | sensores de marca de tiempo (fin de programa lavavajillas, horno), sensores de duración, entidades con `end_time`, `finishes_at`, `start_time` + `duration`, `remaining` | ninguno; acción de parada propia opcional. Solo con *Buscar temporizadores de aparatos* |

**Buscar temporizadores de aparatos** recoge estas entidades de tus paneles, con los ajustes de la [timer-bar-card](https://github.com/rianadon/timer-bar-card) (`active_state`, `pause_state`, `start_time`, `end_time`, `duration`, `remain_time`). Un temporizador ha terminado cuando desaparece a su hora de fin o el servicio indica que suena; si desaparece antes, se canceló. Las listas de las pantallas HA Panel no se ofrecen aquí; llegan por *Mostrar temporizadores de otras pantallas*.

</details>

<!-- help:live-badges -->
<details><summary>Insignias en vivo</summary>
<a id="live-badges"></a>

![Insignias en vivo](../images/wiki/help/badges.es.svg)

![Actividad en directo como insignia](../images/wiki/a/a-live-badges.webp)

1. **Como insignia**: la misma actividad se coloca en la fila de insignias (porcentaje o tiempo restante).
2. Las **insignias del panel** siguen al lado; *Insignias en el panel* fija dónde se colocan las insignias en directo.

Las actividades en vivo, como la colada o la reproducción, aparecen como barras luminosas en el borde. Al deslizarlas se convierten en insignias en la fila de insignias de la vista.

*Ubicación* decide dónde van las insignias en vivo entre las existentes: antes, en el centro o después. Todas las vistas o algunas. En vistas sin insignias se crea una fila que desaparece sin actividad en vivo.

| Ajuste | Opciones |
|---|---|
| Mostrar como | **Como barra** (grande arriba, deslizar la convierte en insignia) o **Como insignia** |
| Mostrar solo si hay alguien | ocultar mientras no hay nadie en la habitación ([Presencia](Presence.md)) |
| En el salvapantallas | actividades en vivo como insignias en el salvapantallas; *Icono del modo* muestra el modo activo |
| Insignias en el panel | vistas, mostrar la fila, ubicación |
| Tocar una insignia | **Abrir actividad** (mantener abre tarjeta/entidad) o **Abrir entidad** (al revés) |

</details>
<!-- /help:live-badges -->

<details><summary>Tocar, mantener y tarjetas</summary>
<a id="tap-and-hold"></a>
<a id="cards"></a>

Una regla para avisos, actividades e insignias en vivo: **primero `tap_action` / `hold_action`, luego `card`, luego `entity_id`** (Más información). Mantener un aviso sin `hold_action` abre el menú de silencio.

`card` admite una configuración de tarjeta, una lista de tarjetas (en pila) o solo el tipo; una tarjeta sin `entity` recibe el `entity_id` de la notificación:

```yaml
data:
  tag: puerta
  importance: high
  popup: true          # se abre al llegar; con timeout se cierra con la notificación
  card_size: wide      # normal, wide, fullscreen
  card:
    type: picture-entity
    entity: camera.puerta_principal
```

</details>

<a id="all-fields"></a>
<details>
<summary>Todos los campos <code>data</code></summary>

| Campo | Efecto |
|---|---|
| `tag` | sustituye una notificación con el mismo tag; necesario para `clear_notification` y actualizaciones en vivo |
| `notification_icon`, `color`, `image` | icono, color, imagen (ruta de HA o URL) |
| `actions` | botones (`action`, `title`, `uri`); disparan `mobile_app_notification_action` como la app Companion |
| `actions` → `behavior: duration` | el botón abre primero un control de duración; el evento lleva además `duration` (s) |
| `actions` → `HAPANEL_TIMER_ADD` / `HAPANEL_TIMER_DONE` | iniciar un temporizador `timer_name` (duración del botón o del control; `timer_entity` elige la lista) / solo confirmar |
| `actions_visible` | `true` muestra los botones enseguida en vez de al mantener |
| `edge_glow` | `true` o un color: el borde de la pantalla late mientras la notificación está abierta |
| `sound` | `true` / `false` o un nombre: `alarm`, `blip`, `chime`, `computer`, `robot`, `click` |
| `sound_repeat` | sonar _n_ veces (cada 3 s) mientras está abierta |
| `sticky`, `timeout` | se queda hasta deslizarla / desaparece tras _n_ segundos |
| `importance` / `priority` | `high` suena incluso con sonido en *solo importantes*, siempre despierta al panel |
| `live_update`, `progress`, `progress_max`, `chronometer`, `when`, `when_relative`, `badge`, `badge_text`, `end_when` | ver [Actividades en vivo](#live-activities) |
| `tap_action`, `hold_action` | como en el panel; o `clickAction` / `longClickAction` como texto (ruta, `entityId:<id>`, `#pop-up`) |
| `entity_id` | entidad para tocar/mantener: Más información, o insertada en `card` |
| `card`, `card_size`, `popup` | ver [Tarjetas](#cards) |

Mensajes especiales: `clear_notification` (con `data.tag`), `command_screen_on`, `command_screen_off`. Deslizar dispara `mobile_app_notification_cleared`. Si una pantalla está desconectada, las notificaciones esperan en HA. `hapanel.notify` admite pantallas (`device_id`) o áreas (`area_id`) y los mismos campos.

</details>

<a id="on-the-display"></a>
<details>
<summary>En la pantalla: pila, deslizar, silenciar</summary>

- Varios avisos abiertos **se apilan como en iOS**; tocar la pila la despliega.
- **Deslizar a medias a la izquierda** muestra *silenciar* y *borrar*. Actividades en vivo: arriba, derecha o del todo a la izquierda la convierte en insignia.
- **Mantener** silencia: esta, todas las activas, o todas durante 15 min, 1 h, 4 h o hasta las 7. Silenciado = sin aviso, sin sonido, sin despertar.
- Con las insignias en vivo desactivadas, una barra luminosa en el borde superior recupera las actividades ocultas.

</details>

<a id="settings"></a>
<details>
<summary>Ajustes en la pantalla y entidades</summary>

En la pantalla: página de ajustes › **Notificaciones** (posición, distancia al borde, direcciones de deslizamiento, sonido, tiempo visible, estilo de la barra luminosa). En HA: interruptor *Notificaciones silenciadas*, sensor *Notificaciones* (número de abiertas).

</details>
