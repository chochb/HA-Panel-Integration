# Notificaciones, temporizadores y actividades en vivo

Enviar mensajes, barras de progreso, cuentas atrás y tarjetas a una pantalla, como a la app Companion de Home Assistant. Los temporizadores por voz, gesto o automatización aparecen igual.

![Una actividad en vivo se desliza y sigue como insignia pulsante](../images/wiki/live-badges.es.svg)

<a id="quick-start"></a>
## Configurar

![Área Temporizadores y actividades en vivo en HA Panel](../images/wiki/badges-setup.es.jpg)

1. **HA Panel** › pantalla › área **Temporizadores y actividades en vivo**.
2. Tarjeta **Temporizador**: qué hace tocar un temporizador, sonido y mensaje al terminar.
3. Tarjeta **Insignias en vivo**: actividades en vivo como barra o insignia, solo con presencia.
4. Enviar un primer mensaje con la acción `notify.hapanel_<pantalla>` (varias pantallas o áreas: `hapanel.notify`):
   ```yaml
   action: notify.hapanel_cocina
   data:
     title: Puerta principal
     message: Han llamado al timbre
     data:
       tag: timbre
       notification_icon: mdi:doorbell
   ```
5. Volver a enviar con el mismo `tag` = actualizar; `message: clear_notification` (con el `tag`) la quita.
6. ¿Sin YAML? Crear un script a partir del [blueprint](#blueprint).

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
| tranquilidad un rato | mantener una notificación › silenciar, o un [modo](Modes.md) |

<a id="blueprint"></a>
## Blueprints: sin YAML

La integración instala estos blueprints por sí misma (*Ajustes › Automatizaciones y escenas › Blueprints*, [abrir](https://my.home-assistant.io/redirect/blueprints/)):

| Blueprint | Crea | Hace |
|---|---|---|
| **HA Panel – Mitteilung, Live-Aktivität oder Karte** | script | mensaje, actividad en vivo o tarjeta; ejecutar de nuevo = actualizar, con *Beenden* = quitar |
| **HA Panel – Türklingel auf den Displays** | automatización | despierta las pantallas, muestra la cámara de la puerta con *Öffnen* y *Fertig* |
| **HA Panel – Frage an die Displays** | automatización | pregunta con hasta tres respuestas, cada una ejecuta un script |
| **HA Panel – Timer** | automatización | inicia temporizadores (botón, mando, hora) y/o reacciona a temporizadores terminados |

En **HA Panel** cada blueprint aparece también donde se necesita: área **Temporizadores y actividades en vivo**, tarjeta **Blueprints** (notificación, timbre, pregunta) y tarjeta **Temporizador** (fila *Blueprint*). La fila indica si ya se usa; *Abrir* lleva a los blueprints en Home Assistant, *Mostrar* lista las automatizaciones o scripts que ya lo usan.

Los campos de texto admiten plantillas, p. ej. `{{ states('sensor.lavadora_restante') }}`. ¿Falta el blueprint? Reiniciar Home Assistant o [importarlo](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fraw.githubusercontent.com%2Fchochb%2FHA-Panel-Integration%2Fmain%2Fcustom_components%2Fhapanel%2Fblueprints%2Fscript%2Fnotify.yaml).

<a id="live-activities"></a>
## Actividades en vivo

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

<a id="voice-timers"></a>
<a id="timers"></a>
## Temporizadores

Cada pantalla tiene una lista de temporizadores (`timer_list.<pantalla>_timers`, Home Assistant 2026.12+). Todos los temporizadores llegan ahí: voz (*«Pon un temporizador de pizza de 5 minutos»*), gesto o botón *Iniciar temporizador*, la página de ajustes de la pantalla, `timer_list.create_timer` y `hapanel.start_timer`. También aparecen en tarjetas de temporizador y en los móviles. Sin lista ni conexión, la app ejecuta un temporizador local.

Tarjetas **Temporizador · Pantalla**, **Temporizador · Sonido** y **Temporizador · Iniciar** en *Temporizadores y actividades en vivo*:

| Ajuste | Efecto |
|---|---|
| Tocar el temporizador | *Mostrar botones* (+5 min, tiempo restante, pausa/reanudar, parar), *Tarjeta como ventana*, *Abrir página* o *Más información* |
| Mostrar temporizadores de otras pantallas | la misma actividad en vivo con el nombre de la pantalla; los botones actúan donde corre el temporizador |
| Temporizadores de otros servicios | temporizadores que no vienen de HA Panel, p. ej. ayudantes de temporizador, temporizadores de Google Home o Alexa, fin de programa de aparatos; ver [abajo](#timers-of-other-services) |
| Sonar solo con presencia | para temporizadores de otras pantallas: suena aquí (y en el altavoz de esta pantalla) solo si la presencia de la pantalla detecta a alguien; si no, el aviso llega en silencio y empieza a sonar si alguien entra mientras aún suena. Sin presencia: como esté configurado. La pantalla donde corría el temporizador siempre suena |
| Temporizadores propios: sonar aquí solo con presencia | para temporizadores iniciados en esta pantalla: si la presencia no detecta a nadie aquí, la pantalla y su altavoz se quedan en silencio, pero solo si al menos otra pantalla suena porque allí hay alguien; si no, suena aquí como siempre (respaldo). Si alguien llega mientras aún suena, suena también aquí. Los temporizadores que la app inicia sin Home Assistant siempre suenan aquí. Desactivado de fábrica |
| Anunciar la habitación | para temporizadores de otras pantallas: el altavoz de esta pantalla dice además dónde estaba («El temporizador Pizza de la habitación Cocina ha terminado»); habitación = área de la pantalla; si no, su nombre |
| Notificación al terminar el temporizador | aviso de fin en la pantalla; confirmarlo lo quita en todas partes |
| Suena en | *En ningún sitio* (solo el mensaje, p. ej. si una automatización se encarga del sonido), *Pantalla*, *Altavoz* (la pantalla queda en silencio; si el altavoz no está disponible, suena la pantalla) o *Ambos*. Con *Altavoz* y *Ambos* sigue debajo el **altavoz** (propuesto desde el salvapantallas de música). Se puede ajustar por [modo](Modes.md) (*Los temporizadores suenan en*, p. ej. *Dormir*: *En ningún sitio*); de fábrica suenan en todos los modos |
| Tono | un sonido para pantalla y altavoz: sonido del sistema, alarma, los sonidos del asistente de voz, los tonos **Oxygen … Argon** (Android) y **Voice PE** o un **archivo propio** (`/local/…`, `/media/…`). Los tonos suenan igual en todas partes; con los demás, el altavoz reproduce un gong. *Escuchar* lo reproduce |
| Duración del tono | corto (3×), 30 s, 1, 2 o 5 min, o hasta confirmar (máx. 10 min); pantalla y altavoz |
| Borde luminoso al terminar el temporizador | el borde de la pantalla late |
| Anunciar el nombre del temporizador | el altavoz suena y además dice «El temporizador … ha terminado»; el sonido baja durante el anuncio. Sin gong de Music Assistant antes del sonido |
| Volumen del timbre | volumen del altavoz mientras suena (20–100 %). Después, HA Panel restablece el volumen anterior, también tras detenerlo en la pantalla, por voz o con Siri; la música que sonaba continúa con el volumen anterior. Predeterminado: como el reproductor |
| Iniciar sin voz | iniciar un temporizador aquí mismo |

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
| Hora de fin o tiempo restante | sensores de marca de tiempo (fin de programa lavavajillas, horno), sensores de duración, entidades con `end_time`, `finishes_at`, `start_time` + `duration`, `remaining` | ninguno; acción de parada propia opcional. Solo con *Tomar de las tarjetas del panel* |

**Tomar de las tarjetas del panel** recoge estas entidades de tus paneles, con los ajustes de la [timer-bar-card](https://github.com/rianadon/timer-bar-card) (`active_state`, `pause_state`, `start_time`, `end_time`, `duration`, `remain_time`). Un temporizador ha terminado cuando desaparece a su hora de fin o el servicio indica que suena; si desaparece antes, se canceló. Las listas de las pantallas HA Panel no se ofrecen aquí; llegan por *Mostrar temporizadores de otras pantallas*.

<!-- help:live-badges -->
<a id="live-badges"></a>

## Insignias en vivo

![Insignias en vivo](../images/wiki/help/badges.es.svg)

Las actividades en vivo, como la colada o la reproducción, aparecen como barras luminosas en el borde. Al deslizarlas se convierten en insignias en la fila de insignias de la vista.

*Ubicación* decide dónde van las insignias en vivo entre las existentes: antes, en el centro o después. Todas las vistas o algunas. En vistas sin insignias se crea una fila que desaparece sin actividad en vivo.

<!-- /help:live-badges -->

| Ajuste | Opciones |
|---|---|
| Mostrar actividad en directo | **Como barra** (grande arriba, deslizar la convierte en insignia) o **Como insignia** |
| Solo con presencia | ocultar mientras no hay nadie en la habitación ([Presencia](Presence.md)) |
| En el salvapantallas | actividades en vivo como insignias en el salvapantallas; *Icono del modo* muestra el modo activo |
| Barra de insignias | vistas, mostrar la fila, ubicación |
| Tocar una insignia | **Abrir actividad** (mantener abre tarjeta/entidad) o **Abrir entidad** (al revés) |

<a id="tap-and-hold"></a>
<a id="cards"></a>
## Tocar, mantener y tarjetas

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

## En detalle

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
