# Ajustes de la pantalla, zoom y gestos

Lo que muestra la pantalla y cómo reacciona al tacto: panel, tema, zoom, ventanas emergentes, gestos y botones. Todo se ajusta en Home Assistant; la pantalla tiene además su propia página de ajustes para cambios directamente en la pared.

![Panel en la pantalla](../images/wiki/a/a-dash.webp)

1. **Insignias** arriba, como en HA; las actividades en directo se colocan aquí.
2. Las **tarjetas** las dibuja HA Panel: tocar alterna, una pulsación larga abre los detalles.
3. Las **tarjetas grandes** de HACS (aquí multimedia) también funcionan de forma nativa.
4. **Deslizar** a izquierda o derecha cambia de vista.

## Configurar

![Área Panel y apariencia en HA Panel](../images/wiki/dash-setup.es.jpg)

1. **HA Panel** › pantalla › área **Panel y apariencia**.
2. **Panel de control**: panel, barra de título, botón atrás (por subvista si hace falta), zoom y páginas precargadas.
3. **Apariencia**: tema, claro/oscuro (en *Automático* según el sol o la hora) y animaciones.

Debajo siguen las tarjetas **Ventanas emergentes**, **Manejo** y **Contenido web**: aspecto y cierre de las ventanas, sonido al tocar y área táctil, tarjetas iframe y web. La vista de inicio al despertar está en **Pantalla** › *Despertar y mantener despierta*; los gestos y botones del marco, en el área **Gestos y botones**.

En la pantalla: desde la primera vista, deslizar a la derecha o tocar el **engranaje** de la barra de título. Esa página funciona también sin Home Assistant, p. ej. para introducir la dirección de HA.

## Casos típicos

| Quiero … | Ajuste |
|---|---|
| texto más grande o más pequeño | **Zoom** en pasos de 5 % |
| sin barra de pestañas | **Barra de título** desactivada; cambiar de vista deslizando |
| volver a una vista tras apagarse | **Al despertar** (Pantalla › *Despertar y mantener despierta*) |
| apagar la luz deslizando hacia arriba con dos dedos | automatización con el evento *Deslizar* `up_2` (ejemplo abajo) |
| un gesto secreto | página de ajustes de la pantalla › *Gestos* › grabar y asignar |
| acertar más fácil los botones pequeños | **Área táctil más grande** *Normal* o *Grande* |
| que nadie cambie ajustes en la pared | *Sistema* › *Acceso y entidades* › **Ajustes en la pantalla** (ver abajo) |

## En detalle

<!-- help:view -->
<details><summary>Vista y entidades</summary>
<a id="view"></a>

Cada pantalla se ajusta por separado: arriba se elige la pantalla, luego el área. Los cambios se aplican enseguida; solo el termostato se guarda en bloque. Las áreas visibles dependen del dispositivo.

**Sistema › Página de HA Panel** se aplica a este navegador: *Mostrar ayuda* muestra u oculta iconos de información y fichas de ayuda. *Controles de entidad* muestra un icono junto a cada ajuste: tocarlo lo convierte en entidad del dispositivo (para automatizaciones y paneles), tocarlo otra vez la quita. El valor es el mismo donde se cambie. *Ofrecer aplicar en otras* pregunta tras un cambio si debe ir también a las pantallas que tenían el mismo valor. *Idioma* fija el idioma de esta página (por defecto: como Home Assistant). La *Clave API de Pixabay* vale para todas las pantallas y trae las fotos del salvapantallas desde Pixabay. *Apoyar HA Panel* enlaza a GitHub Sponsors y Buy Me a Coffee (opcional).

</details>
<!-- /help:view -->

<!-- help:dashboard -->
<details><summary>Panel de control</summary>
<a id="dashboard"></a>

![Panel de control](../images/wiki/help/style.es.svg)

El panel y la vista de inicio definen lo que muestra la pantalla; el tema y claro/oscuro definen los colores, como en HA.

| Ajuste | Efecto |
|---|---|
| **Ventanas emergentes** | cómo se abren las tarjetas como ventana: centrada u hoja desde abajo, tamaño, esquinas, desenfoque, oscurecido, color (tarjeta, tema o fijo), *Detrás* oscurecido y desenfocado, *Cerrar* al tocar fuera y tras un tiempo (60 s por defecto). Por tarjeta en YAML: `hapanel_popup: {position: sheet, blur: 10, color: theme}` |
| **Páginas precargadas** | cuántas vistas se preparan en segundo plano (*Automático* se adapta a la memoria del dispositivo) |
| **Sonido al tocar** | clic en cada toque |
| **Área táctil más grande** | un toque justo al lado de un elemento pequeño (ficha, insignia, botón) lo alcanza igualmente: *Normal* 48 dp, *Grande* 64 dp, *Apagado* |
| **Tarjetas iframe** | *Apagado*, *Red local* (por defecto) o *Todas las direcciones*; una vista web solo corre mientras la tarjeta es visible |
| **Mostrar tarjetas no compatibles en la web** | las tarjetas `custom:` que HA Panel no sabe dibujar aparecen en el frontend real de HA; cuesta memoria y tiempo, solo en pantallas potentes |

</details>
<!-- /help:dashboard -->

<!-- help:gestures -->
<details><summary>Gestos y botones</summary>
<a id="gestures"></a>

![Área Gestos y botones](../images/wiki/gestures-setup.es.jpg)

Los gestos se hacen en la pantalla: tocar, pulsación larga, deslizar, desde el borde, con 1 a 3 dedos. Los botones son los del marco y la entrada de conmutación (SW). La entrada no conmuta ningún relé por sí sola: asígnala aquí, p. ej. *Alternar entidad* con el relé 1.

**Una lista para el panel y el salvapantallas:** cada gesto tiene *Se aplica en* Panel, Salvapantallas o Ambos y puede lanzar las mismas acciones en todas partes. En el panel un dedo es el uso normal; allí los gestos necesitan 2 o 3 dedos, el borde o una secuencia. En el salvapantallas un toque simple lo termina; allí los gestos son un deslizamiento simple (1 a 3 dedos) y el doble toque, además de las acciones *Foto siguiente/anterior*, *Pausar/reanudar la presentación* y *Al panel*. El interruptor *Gestos en el salvapantallas* los desactiva todos. Botones: una fila por botón, **Editar** asigna pulsación corta, doble, triple y larga. Los gestos del salvapantallas necesitan la app 3.4.8 o posterior.

Cada asignación inicia una acción: función de la app (salvapantallas, pantalla apagada, modo, usuario, iniciar temporizador, ajustes …), abrir vista o panel, abrir o alternar entidad, script. *Solo evento a HA (automatización)* solo avisa y decide una automatización. Los botones siempre envían su evento, aunque estén asignados.

El reinicio de emergencia (tocar 5×, luego deslizar hacia abajo) viene preasignado y reinicia la app si se cuelga.

</details>
<!-- /help:gestures -->

<a id="local-settings-access"></a>
<details>
<summary>Ajustes en la pantalla (bloqueo, PIN)</summary>

*Sistema › Acceso y entidades › Ajustes en la pantalla* decide cuándo se pueden abrir los ajustes en la pared:

| Opción | Conectada a HA | Sin conexión |
|---|---|---|
| Siempre (por defecto) | abierto | abierto |
| Siempre, con PIN | tras el PIN | tras el PIN |
| Solo sin conexión | bloqueado | abierto |
| Solo sin conexión, con PIN | bloqueado | tras el PIN |
| Nunca | bloqueado | bloqueado |

Vale para cualquier acceso (deslizar, engranaje, gestos, botones) y para los ajustes de Android. La opción se guarda en la pantalla y vale también sin Home Assistant. Mientras está bloqueado, otras apps que pasan al frente se vuelven a cerrar. El PIN (4 a 8 cifras) se pone en la misma tarjeta; la pantalla solo guarda un hash con sal.

</details>

<details>
<summary>Reiniciar la pantalla</summary>

Página de ajustes de la pantalla › *Sistema › Mantenimiento y avanzado › Reiniciar pantalla*, o la acción de gesto/botón *Reiniciar pantalla*. Funciona por adb local en la pantalla, así que también sin conexión con Home Assistant. **La primera vez:** Android pregunta *«¿Permitir depuración USB?»*: marca *Permitir siempre desde este ordenador* y toca *Permitir* una vez. *Reiniciar app* solo reinicia HA Panel.

</details>

<details>
<summary>Zoom, deslizar, botón atrás, animaciones</summary>

- **Zoom** es un factor sobre la densidad del sistema Android (100 % = sistema). Cambia el número de columnas de las vistas por secciones como una ventana de navegador más estrecha. X2 y X2i llegan al 170 %.
- **Deslizar entre vistas**: la página sigue al dedo; soltar tras el 18 % del ancho o con un gesto rápido. Una muesca arriba muestra la vista destino.
- **Botón atrás en subvistas**: sin barra de título, las subvistas tienen un botón atrás redondo. Desactívalo si el panel tiene los suyos (Bubble Card, navegación M3); **Por subvista › Editar** lo ajusta por página.
- **Animaciones**: `@keyframes` de card_mod, `spin` de button-card, GIF/WebP animados. Desactivadas ahorran energía en pantallas débiles; con el salvapantallas o la pantalla apagada se pausan de todos modos.

</details>

<details>
<summary>Secciones de la página de ajustes de la pantalla</summary>

| Sección | Contenido |
|---|---|
| Controles locales (arriba) | vista propia: termostato, conmutar relés, temporizadores locales – funciona sin HA |
| Panel y apariencia | *Apariencia*: claro/oscuro, tema, modo noche, zoom, barra de título · *Manejo*: sonido táctil, volumen, área táctil, animaciones, botón atrás |
| Pantalla | *Sin tocar*: apagado automático, apagar tras · *Despertar y mantener activo*: toque, proximidad · *Brillo* |
| Salvapantallas | mostrar el salvapantallas ahora |
| Usuarios y modos | elegir modo y usuario (si está configurado) |
| Actividades en vivo y badges | notificaciones abiertas, silencio, sonido, posición, direcciones de deslizamiento, barra luminosa, insignias en vivo |
| Gestos y botones | grabar y asignar gestos, asignación de botones |
| Sistema | conexión e info, actualización, idioma, mantenimiento (reconectar, reinicios, caché), avanzado (Android, adb, registro) |

Mismas secciones y nombres que HA Panel en Home Assistant. Las pantallas anchas muestran la lista a la izquierda y la sección a la derecha; las pequeñas, primero la lista.

</details>

<a id="local-controls"></a>
<details>
<summary>Controles locales (termostato, relés, temporizadores)</summary>

Vista propia para todo lo que funciona en la pantalla sin Home Assistant: **termostato** (si está activado en HA), **relés** libres para conmutar (nombre e icono del interruptor en HA; ocultar en *Hardware y presencia › Relés y entradas › En controles locales*; el relé del termostato aparece como *Calefacción*) y **temporizadores** locales (+1 min, Parar, inicio rápido 1–30 min). Se abre desde la primera fila de los ajustes, con la acción de gesto/botón *Abrir controles locales*, con la ruta `/<dashboard>/__local` o sola tras unos 2 minutos sin HA si *Hardware y presencia › Controles locales › Si HA no responde* está en *Mostrar controles locales* (con o sin termostato; *Encender la pantalla para ello*, desactivado por defecto, la enciende enseguida). También es un paso del asistente *Ajustes básicos de la pantalla*. El engranaje y *Horario* siguen el bloqueo de *Ajustes en la pantalla*.

</details>

<a id="camera-live-view-webrtc"></a>
<details>
<summary>Imagen en vivo de cámara (WebRTC)</summary>

Por defecto las cámaras usan HLS: funciona en cualquier pantalla y red, pero la imagen va 2–3 segundos retrasada. Con **WebRTC** es prácticamente en vivo (app 3.4.12b3 o posterior).

- Se activa por pantalla en *Hardware y presencia › Imagen en vivo de cámara (WebRTC)*, en la app en *Ajustes › Hardware*, con la entidad interruptor *Imagen en vivo de cámara (WebRTC)* o en el asistente *Ajustes básicos de la pantalla* (paso *Cámaras*). Desactivado por defecto.
- Al activarlo, la pantalla descarga una vez un módulo verificado de la versión de GitHub (7–12 MB, comprobado con la suma de control de la app). *Descargar ahora* lo trae al momento; si no, llega la primera vez que se necesita.
- Después abre una cámara a pantalla completa, toca la píldora de conexión arriba a la izquierda y elige *WebRTC* (o *modo de compatibilidad WebRTC* si la imagen sale distorsionada). La elección se guarda por cámara y pantalla. HLS sigue siendo el predeterminado y, si WebRTC falla, vuelve a HLS.
- Desactivarlo elimina el módulo; *Eliminar* libera el espacio sin desactivar WebRTC (se vuelve a descargar cuando haga falta). Ambos tienen efecto completo tras el próximo reinicio de la app.
- Las cámaras que solo ofrecen WebRTC (p. ej. algunos timbres) lo necesitan activado. Usa unos 50–100 MB más de memoria mientras se ve una imagen WebRTC; sin intercomunicador.

</details>

<details>
<summary>Eventos de gesto y un ejemplo</summary>

| Entidad de evento | Tipos de evento |
|---|---|
| *Deslizar* | `from_left`, `from_right`, `from_top`, `from_bottom` (un dedo desde el borde), `left_2` … `down_3` (2–3 dedos) |
| *Tocar* | `double_1`, `triple_1`, `long_1`, `tap_2` … `long_3` (2–3 dedos) |
| *Gesto* | gestos propios grabados, por nombre |
| *Botón n*, *Botón de encendido*, *Entrada n pulsación* | `short`, `double`, `triple`, `long` |

Un deslizamiento con un dedo desde el centro de la pantalla es desplazamiento normal y no se notifica. Los paneles cuya pantalla táctil solo detecta un dedo (p. ej. NSPanel Pro) solo tienen los deslizamientos desde el borde.

```yaml
triggers:
  - trigger: state
    entity_id: event.kitchen_shelly_wall_display_x2_swipe
    attribute: event_type
    to: up_2
actions:
  - action: light.turn_off
    target:
      area_id: kitchen
```

</details>
