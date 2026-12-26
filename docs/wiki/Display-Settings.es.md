# Ajustes de la pantalla, zoom y gestos

La mayoría de los ajustes están en Home Assistant; la pantalla tiene su propia página de ajustes para lo que quieras cambiar directamente en la pared.

## Configuración

1. En la pantalla, desliza a la derecha desde la primera vista o toca la **pestaña del engranaje** en la barra de título.
2. Elige una sección: *Pantalla*, *Apariencia*, *Termostato*, *Notificaciones*, *Gestos* o *Sistema*.
3. Los cambios van al momento a Home Assistant (o en el siguiente inicio de sesión, si estás sin conexión).

> [!TIP]
> La página de ajustes funciona sin Home Assistant y antes de la configuración, p. ej. para introducir la dirección de HA.

## Casos típicos

| Si … | entonces … |
|---|---|
| el texto es demasiado pequeño o grande | **Zoom** en pasos del 5 % (barra lateral *Panel y apariencia* › *Visualización*, o en la pantalla) |
| no quieres la barra de pestañas | desactiva la **Barra de título**; desliza para cambiar de vista |
| la pantalla debe volver a una vista | **Vista de inicio**: vuelve tras 10 s con la pantalla apagada |
| deslizar dos dedos hacia arriba debe apagar la luz | automatización sobre el evento *Deslizar* `up_2` (ejemplo abajo) |
| quieres un gesto secreto | página de ajustes › *Gestos* › grábalo y asígnalo |

<!-- help:view -->
<a id="view"></a>

## Vista y entidades

La página HA Panel configura cada pantalla por separado: elige la pantalla arriba y debajo la sección (Resumen, Panel y apariencia, Pantalla, Salvapantallas, Insignias en vivo, Asistente de voz, Gestos y botones, Termostato, Hardware, Presencia, Automatización de batería, Sistema). Los cambios se aplican al momento; solo el termostato se guarda en conjunto. Las tarjetas que aparecen dependen del dispositivo.

Sistema › Vista se aplica a este navegador: «Mostrar ayuda» muestra u oculta iconos de información, chips de ayuda y avisos. «Interruptores de entidad» muestra junto a cada ajuste el icono «también en el dispositivo».

También en el dispositivo: muchos ajustes existen al principio solo aquí, sin entidad. Un toque en el icono los crea como entidad (categoría configuración) en el dispositivo, p. ej. para automatizaciones y paneles; otro toque la elimina. El valor es siempre el mismo, lo cambies donde lo cambies.

«Mostrar todo en el dispositivo» los crea todos para esta pantalla. «Restablecer predeterminados» deja solo Pantalla y Salvapantallas como entidades; los valores no cambian.

<!-- /help:view -->

<!-- help:dashboard -->
<a id="dashboard"></a>

## Panel de control

![Panel de control](../images/wiki/help/style.es.svg)

El panel y la página de inicio definen lo que muestra la pantalla. El tema y el modo fijan los colores, como en HA.

**Ventanas emergentes** (Dashboard › Pop-ups): cómo HA Panel muestra una tarjeta como ventana (toque en el salvapantallas, tarjeta de una notificación). Posición centrada u hoja desde abajo, ancho y alto en % (0 = automático), esquinas, desenfoque del fondo (Android 12+), oscurecer, opacidad, color de la tarjeta (color de la tarjeta o de la entidad, luces en su color), del tema o fijo, cerrar al tocar fuera y cerrar solo tras unos segundos sin tocar (por defecto 60 s, 0 = nunca; también para Más información abierta desde el salvapantallas). Por tarjeta en su YAML: `hapanel_popup: {position: sheet, blur: 10, color: theme}`. Más información muestra siempre el contenido de Home Assistant; las insignias siguen el tema.

**Contenido web** (Panel › Contenido web): HA Panel dibuja todo de forma nativa; vistas web solo donde las permitas. *Tarjetas iframe*: Desactivado, Red local (Home Assistant, `/local/…`, direcciones de la red local, predeterminado) o Todas las direcciones. La vista web solo funciona mientras la tarjeta está visible (unos 60–120 MB). *Mostrar tarjetas no compatibles en la web*: las tarjetas que HA Panel no dibuja de forma nativa (`custom:…`) aparecen en el frontend real de Home Assistant en lugar del marcador „Tarjeta no compatible“. Cada una carga todo el frontend de HA (unos 150–250 MB, varios segundos, como máximo 3 a la vez), los cambios de página son notablemente más lentos. Solo en pantallas potentes (desde 1,5 GB de RAM, Android 8, WebView 100); en pantallas más débiles como la Shelly Wall Display X2 el interruptor está bloqueado. Las tarjetas web usan el tema y el modo claro/oscuro de la app; si una vista web se detiene (poca memoria), solo esa tarjeta muestra un aviso y la app sigue funcionando (desde la app 3.4.4).

**Área táctil** (Panel › Manejo › Área táctil más grande): si tocas justo al lado de un elemento pequeño (chip, insignia, botón en un mosaico, barra de navegación), HA Panel lo cuenta igualmente como toque en ese elemento y no en la tarjeta de detrás. *Normal* (predeterminado): área táctil de al menos 48 dp, hasta 12 dp alrededor del elemento. *Grande*: al menos 64 dp, hasta 20 dp. *Desactivado*: solo cuenta el área exacta. Un botón propio al lado siempre conserva su toque; deslizar y desplazar no cambian. Por pantalla, también en la página de ajustes de la propia pantalla (desde la app 3.4.6).

<!-- /help:dashboard -->

<!-- help:gestures -->
<a id="gestures"></a>

## Gestos y botones

Los gestos se hacen en la pantalla: tocar, mantener pulsado, deslizar, desde el borde, con 1 a 3 dedos. Los botones son los del marco y la entrada de interruptor (SW). La entrada no conmuta ningún relé por sí sola: asígnala aquí, p. ej. *Alternar entidad* con el relé 1. En HA aparece además como sensor *Entrada 1* y como evento *Pulsación de entrada 1*.

Cada asignación inicia una acción: función de la app, abrir vista o panel, abrir o conmutar entidad, script. «Solo evento a HA» informa el gesto a la entidad «Gesto» y decide una automatización. Los botones siempre informan su evento, aunque estén asignados.

El reinicio de emergencia (tocar 5 veces y deslizar hacia abajo) viene asignado y reinicia la app si se cuelga.

<!-- /help:gestures -->

## Acceso a los ajustes en la pantalla

*Página HA Panel › Sistema › Ajustes en la pantalla* decide cuándo se pueden abrir los ajustes en la propia pantalla (desde la integración 3.1.1b5 y la app 3.3.2b6):

| Opción | Conectada a HA | Sin conexión |
|---|---|---|
| Siempre (predeterminado) | abiertos | abiertos |
| Siempre, con PIN | tras el PIN | tras el PIN |
| Solo sin conexión | bloqueados | abiertos |
| Solo sin conexión, con PIN | bloqueados | tras el PIN |
| Nunca | bloqueados | bloqueados |

Se aplica a todas las vías de entrada: deslizar desde la primera vista, el engranaje de la barra de título, gestos y botones con *Ajustes* y, con ellos, los ajustes de Android. Deslizar entre vistas sigue funcionando. La opción se guarda en la pantalla, así que también vale tras un reinicio o un corte de luz sin Home Assistant. Unos ajustes abiertos se cierran, y se sale de los ajustes de Android, en cuanto la opción deja de permitirlos, por ejemplo cuando vuelve la conexión. La gestión desde la página de HA Panel siempre es posible. Mientras los ajustes están bloqueados, también lo están otras apps: si otra app pasa al primer plano (por ejemplo, la app de Sonoff mediante el botón flotante oculto del NSPanel Pro), HA Panel vuelve en aproximadamente un segundo; la otra app sigue en segundo plano (app 3.3.4).

El PIN (de 4 a 8 cifras) se define en la misma tarjeta. La pantalla solo guarda un hash con sal. Si eliges una opción *con PIN* antes de que exista un PIN, aparece el campo del PIN y la opción se aplica en cuanto se guarda. Al eliminar el PIN, «Siempre, con PIN» pasa a «Siempre» y «Solo sin conexión, con PIN» a «Solo sin conexión». «Siempre, con PIN» necesita la integración 3.1.2 y la app 3.3.3. En la pantalla, el PIN se introduce con el teclado numérico de la ventana del PIN; el teclado de Android no se abre (app 3.3.4).

## Reiniciar pantalla

*Ajustes › Sistema › Mantenimiento y avanzado › Reiniciar pantalla* reinicia todo el dispositivo (desde la app 3.2b6). También está disponible como acción *Reiniciar pantalla* para gestos y botones.

El reinicio se ejecuta en la propia pantalla mediante adb local, así que funciona también sin conexión con Home Assistant. Si adb está desactivado, la app lo activa brevemente y lo vuelve a desactivar tras el reinicio. Solo si eso falla recurre a la integración.

> **Primer uso:** Android pregunta en la pantalla **«¿Permitir depuración USB?»**. Marca una vez **«Permitir siempre desde este ordenador»** y toca **Permitir**; después cada reinicio se ejecuta sin preguntar.

*Reiniciar app* (misma página) solo reinicia HA Panel, no el dispositivo.

<details>
<summary>Secciones de la página de ajustes</summary>

| Sección | Contenido |
|---|---|
| Pantalla | brillo, brillo automático, apagado automático, tiempo hasta apagar, acercamiento, despertar al tocar, sonido al tocar, área táctil más grande, animaciones |
| Apariencia | modo claro/oscuro, tema, zoom, barra de título |
| Termostato | preajustes, programa, sensor, modo autónomo sin HA |
| Notificaciones | notificaciones abiertas, silencio, sonido, posición, direcciones de deslizamiento, barra luminosa, insignias en vivo |
| Gestos | grabar y asignar gestos |
| Sistema | conexión y dirección HA, actualización, reiniciar la app, vaciar caché, restablecer zoom/tema, adb, registro, idioma (inglés, alemán, francés, neerlandés, español, italiano, polaco, eslovaco) |

Los elementos poco usados están en subpáginas con flecha atrás.

</details>

<details>
<summary>Animaciones</summary>

Las tarjetas pueden moverse como en el navegador: `@keyframes` de card_mod con `animation` en `ha-card` (sombra, color del borde, fondo, opacidad, transform) y en iconos (`ha-tile-icon`, `ha-state-icon`, `ha-icon`, `mushroom-shape-icon`), `spin`/`rotate` de button-card e imágenes GIF/WebP animadas. Ver [Tarjetas](Cards.es.md) › card_mod.

El interruptor **Animaciones** (Panel y apariencia › Visualización, entidad `switch.…_animaciones`, activado por defecto) las desactiva por pantalla. También se pausan con el salvapantallas, la pantalla apagada, la app en segundo plano o la escala de animación de Android en 0. Desactivado ahorra recursos en pantallas débiles.

</details>

<details>
<summary>Botón atrás en subvistas</summary>

Sin encabezado, las subvistas y los paneles mostrados temporalmente tienen un botón atrás redondo arriba a la izquierda. Si tu panel tiene sus propios botones atrás (p. ej. Bubble Card, navegación M3), desactiva **Botón atrás en subvistas** (activado por defecto) por pantalla. Volver con gesto o tecla sigue funcionando. Con encabezado se mantiene su flecha atrás.

El interruptor es el valor predeterminado. **Subvistas › Elegir …** muestra las subvistas del panel de la pantalla (también paneles automáticos); marca o desmarca cada página, o usa *Todas activadas/desactivadas*. Solo se guardan las diferencias; las subvistas nuevas siguen el predeterminado y las eliminadas desaparecen. *Paneles mostrados temporalmente* se aplica a los que abre un gesto o una tecla. Con la barra de título, ambos aparecen en gris.

</details>

<details>
<summary>Zoom</summary>

El zoom es un factor sobre la densidad del sistema Android en **pasos del 5 %** (100 % = sistema). X2 y X2i llegan a
170 % (aprox. un diseño CSS de 240 px de ancho). Se ajusta con la entidad de selección *Zoom*, la barra lateral
(*Panel y apariencia* › *Visualización*) o la página de ajustes. El zoom cambia el número de columnas de las vistas de
secciones como una ventana de navegador más estrecha.

</details>

<details>
<summary>Deslizar entre vistas</summary>

La página sigue tu dedo; las vistas vecinas se preparan en segundo plano. Suelta tras el 18 % del ancho (o con un gesto
rápido) para cambiar de vista. Una muesca arriba muestra el icono y el título de la vista destino; el icono toma el color
principal cuando soltar cambiará de vista.

</details>

<details>
<summary>Eventos de gestos y un ejemplo</summary>

| Entidad de evento | Tipos de evento |
|---|---|
| *Deslizar* | `from_left`, `from_right`, `from_top`, `from_bottom` (un dedo desde el borde), `left_2` … `down_3` (2–3 dedos) |
| *Tocar* | `double_1`, `triple_1`, `long_1`, `tap_2` … `long_3` (2–3 dedos) |
| *Gesto* | tus gestos grabados, por nombre |
| *Botón n*, *Botón de encendido*, *Entrada n pulsación* | `short`, `double`, `triple`, `long` |

> **¿Qué deslizamientos se notifican?** Un deslizamiento con un dedo que empieza en el centro de la pantalla *no* se notifica: es el desplazamiento normal y el manejo de controles deslizantes. Se notifican los deslizamientos con un dedo que **empiezan en el borde de la pantalla** y los deslizamientos con **2 o 3 dedos** en cualquier lugar y dirección. Los paneles cuya pantalla táctil solo detecta un dedo (p. ej. Sonoff NSPanel Pro) solo tienen los deslizamientos desde el borde.

Tus gestos también pueden lanzar funciones del sistema: reiniciar la app, abrir ajustes, vista de inicio, reconectar.
Por defecto: **tocar 5 veces y deslizar hacia abajo = reiniciar la app**.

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
