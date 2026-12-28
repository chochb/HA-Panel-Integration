# Salvapantallas

Cuando nadie toca la pantalla, muestra un reloj, fotos o una página del panel. Un toque devuelve el panel.

![Salvapantallas: reloj, fotos, tiempo tras el cristal](../images/screens/screensaver.jpg)

## Configurar

![Área Salvapantallas en HA Panel](../images/wiki/saver-setup.es.jpg)

1. **HA Panel** en la barra lateral de HA › elegir la pantalla › área **Salvapantallas**.
2. Activar el **Salvapantallas**.
3. Ajustar **Tiempo hasta el salvapantallas** y elegir el contenido: **Reloj e información**, **Fotos con reloj** o **Vista del panel de control**.
4. Tocar un mosaico para elegir lo que se muestra: **Reloj**, **Tiempo**, **Entidades de información**, **Reproducción**, **Citas y tareas**.

**Vista previa › Ver salvapantallas** hace que la pantalla monte el salvapantallas en segundo plano y envíe una imagen. No se guarda nada.

## Casos típicos

| Quiero … | Ajuste |
|---|---|
| el tiempo de fuera como imagen | *Fotos con reloj* › Fotos › **Tiempo**, *Tiempo animado* activado |
| bucles de vídeo tranquilos como un salvapantallas de TV | Fotos › **Ambiente** (clave gratuita de Pixabay) |
| fotos de naturaleza o ciudad | Fotos › **Motivo** (clave gratuita de Pixabay) |
| mis propias fotos (medios de HA, Immich, Google Photos) | Fotos › **Propias** › carpetas de medios |
| cámaras en reposo | Fotos › **Entidades de imagen** (hasta 8, alternando o en cuadrícula) |
| citas y tareas | mosaico **Citas y tareas** |
| portada grande y controles mientras suena música | mosaico **Reproducción** › *Vista «Reproduciendo»* |
| el salvapantallas desde una automatización | `switch.<pantalla>_screensaver` activado (mantenido, ver [Control de pantalla](Screen.md)) |

En el salvapantallas: deslizar a izquierda/derecha = foto siguiente/anterior, arriba = panel, abajo = pantalla apagada, doble toque = pausa. Se cambia en **Gestos en el salvapantallas**.

<!-- help:screensaver -->
<a id="screensaver"></a>

## Salvapantallas

![Salvapantallas](../images/wiki/help/timeline.es.svg)

Tras el *Tiempo hasta el salvapantallas* sin tocar, el salvapantallas sustituye al panel. Cuándo se apaga la pantalla se ajusta en **Pantalla › Temporización**. Las entidades de información muestran por ejemplo la próxima cita o valores de sensores; los reproductores solo aparecen mientras suenan. ↑/↓ junto a una entidad cambia el orden.

<!-- /help:screensaver -->

<!-- help:photos -->
<a id="photos"></a>

## Fotos

![Tarjeta Fotos](../images/wiki/saver-photos.es.jpg)

Las fotos vienen de **una** fuente:

| Fuente | Muestra |
|---|---|
| Tiempo | fotos acordes al tiempo actual (fotos de HA Panel o Pixabay), opcionalmente con tiempo animado |
| Motivo | fotos de Pixabay sobre los temas elegidos: naturaleza, paisaje, montañas, mar, bosque, flores, ciudad, cielo |
| Propias | carpetas de medios de HA (también Immich o Google Photos vía HA); URL de imagen en *Más fuentes* |
| Entidades de imagen | hasta 8 entidades `image.` / `camera.`, alternando o en cuadrícula |
| Ambiente | bucles de vídeo y/o imágenes fijas (nubes, mar, bosque, montañas, vistas aéreas, cielo estrellado, espacio, cascada) |

**Rotación de imágenes**: tras un tiempo, al cambiar la hora del día, al cambiar el tiempo, combinables libremente. Sin disparador se queda la primera foto. **Vista previa › Ver fotos** muestra las fotos entre las que elige la pantalla, con el motivo (tiempo, hora del día, estación, tema).

<!-- /help:photos -->

## En detalle

<details>
<summary>Tiempo animado tras el cristal</summary>

![Capas de atrás hacia delante](../images/wiki/help/glass.es.svg)

Con la fuente *Tiempo* (también *Ambiente*, sin refracción) la imagen se forma en cuatro capas: **foto** (teñida según el tiempo) › **tiempo en profundidad** (lluvia, nieve, rayos, niebla, sol, estrellas) › **cristal** con gotas, cristales de hielo o polvo › **reloj e información**.

| | | |
|---|---|---|
| ![Soleado](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/sunny.webp) Soleado | ![Parcialmente nublado](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/partlycloudy.webp) Parcialmente nublado | ![Nublado](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/cloudy.webp) Nublado |
| ![Lluvia](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/rainy.webp) Lluvia | ![Chaparrón](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/pouring.webp) Chaparrón | ![Tormenta](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/lightning-rainy.webp) Tormenta |
| ![Nieve](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/snowy.webp) Nieve | ![Granizo](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/hail.webp) Granizo | ![Niebla](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/fog.webp) Niebla |
| ![Ventoso](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/windy.webp) Ventoso | ![Noche despejada](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/clear-night.webp) Noche despejada |  |

Las pantallas débiles (Android 8, p. ej. Shelly X2) dibujan la mitad de partículas. Las fotos del repositorio que ya muestran gotas en un cristal se saltan mientras corre la animación.

</details>

<details>
<summary>Hora del día y fotos propias</summary>

![Fases del día](../images/wiki/help/phases.es.svg)

El día sigue al sol en 6 fases: noche, alba, salida del sol, día, puesta del sol, crepúsculo. Con *Al cambiar la hora del día* las fotos cambian con la fase.

**Fotos propias por hora del día**: ponerlas en subcarpetas (un nivel) o nombrar los archivos con una palabra de fase, p. ej. `Sunrise`, `Day`, `Sunset`, `Night` (también sirven las palabras en los demás idiomas del panel; *Morning* = salida, *Evening* = puesta). Las fases que faltan recurren a la más general y luego a las fotos sin palabra de fase.

**Estación y región** (Pixabay, activado por defecto): sin nieve en verano, sin palmeras en Europa central; invertido en el hemisferio sur. **La imagen actual no encaja** oculta una foto de Pixabay para siempre. Las fotos de HA Panel son CC0 ([créditos](https://github.com/chochb/HA-Panel/blob/main/weather/CREDITS.md)).

**Ambiente**: *Contenido* mixto, vídeos o imágenes fijas; *Seguir el tiempo* elige escenas según el tiempo y la hora; *Calidad de vídeo* Automática = 720p en pantallas débiles, si no 1080p. HA descarga los archivos una vez (hasta 1,5 GB) y los sirve él mismo.

</details>

<details>
<summary>Reloj</summary>

| Ajuste | Opciones |
|---|---|
| Estilo | digital, analógico, de paletas, de pared, reloj de palabras (alemán/inglés), reloj M3, clock-weather, grande y en negrita con el color de la foto, mínimo apilado |
| Apariencia | fuente (sistema, fina, serif, monoespaciada, estrecha, redondeada), color (automático o fijo), segundos, fecha |

</details>

<details>
<summary>Tiempo y estación meteorológica</summary>

Mosaico **Tiempo**: la entidad meteorológica para foto, animación y previsión. Opcionalmente, sensores de tu propia **estación meteorológica**:

| Sensor | Efecto |
|---|---|
| Temperatura | sustituye la temperatura del servicio |
| Humedad | se muestra al lado |
| Lluvia | corrige el estado: seco → nubes en vez de lluvia; lluvia → lluvia (sensor binario o intensidad como mm/h, no un total diario) |

Mientras un sensor no está disponible, se usa la entidad meteorológica.

</details>

<details>
<summary>Citas y tareas</summary>

Hasta 8 calendarios y 8 listas de tareas por pantalla, cada entrada con símbolo, título y hora.

| Ajuste | Efecto |
|---|---|
| Mostrar antes / después | cuánto antes del inicio y después del final se muestra una entrada (por defecto 1 h antes) |
| Mostrar hasta | *Final* o *Inicio* del evento |
| Mantener vencidas | las tareas vencidas se quedan hasta completarlas (activado por defecto) |
| Tareas sin fecha | desactivado por defecto |
| Por calendario / lista | valores propios, también **Todos los próximos** |
| Aspecto | lista por día, mosaicos o línea de tiempo |
| Al tocar | ventana de detalles (tareas con **Listo**), tarjeta o nada |

Una línea en la descripción cambia los tiempos de una entrada: `[show -1d +2h]`, `[show always]` (alemán: `[anzeige -2t]`, `[anzeige immer]`).

</details>

<details>
<summary>Vista «Reproduciendo»</summary>

Mientras suena un reproductor elegido, el salvapantallas muestra una portada grande, título, artista, progreso y botones.

| Ajuste | Efecto |
|---|---|
| Fondo | *Color de la portada* (degradado) o *Foto del salvapantallas* (foto y tiempo tras el cristal, *Oscurecer cristal*, *Degradado de la portada*) |
| Posición del reloj / tiempo | arriba o abajo, a la izquierda, en el centro o a la derecha |
| Activar automáticamente al reproducir | al empezar a reproducir (pantalla encendida y sin tocar 10 s), desactivado por defecto |
| Activado por / Solo con apps | qué reproductores o apps (p. ej. Spotify en Apple TV) la muestran |
| Radio, lista, álbum | emisora, lista o álbum en la portada como insignia o miniportada; tocar abre «Explorar medios» |

Tocar la portada abre el reproductor; tocar en otro sitio termina el salvapantallas.

</details>

<details>
<summary>Vista del panel como salvapantallas</summary>

La página elegida sigue visible, atenuada.

- **El primer toque actúa** (desactivado por defecto): un toque en una tarjeta actúa enseguida y termina el salvapantallas. Desactivado: el primer toque solo lo termina.
- **Tiempo en el cristal** (desactivado por defecto): el tiempo animado tras el cristal sobre la página atenuada. Cuesta algo de rendimiento en pantallas débiles.

</details>

<details>
<summary>Brillo, diseño, legibilidad</summary>

- **Brillo del salvapantallas**: 0 = igual que el panel.
- **Diseño**: posición y tamaño de cada contenido se ajustan en su mosaico (*Diseño*); la tarjeta **Diseño › Restablecer** vuelve al estado original. **Protección contra quemado** desplaza el contenido cada minuto (solo para OLED).
- **Legibilidad**: el fondo tras el reloj y la información se adapta a fotos claras.
- **Rotación de imágenes › Transición**: fundido, fundido con zoom lento, corte; 200–5000 ms.

</details>
