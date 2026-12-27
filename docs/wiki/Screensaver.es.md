# Salvapantallas

Cuando nadie toca la pantalla, muestra en su lugar un reloj, fotos, el tiempo animado o una vista del panel.

![Estados de la pantalla](../images/wiki/screen-states.svg)

## Configuración

1. Abre **HA Panel** en la barra lateral, elige la pantalla, sección **Pantalla**, y activa el **Salvapantallas**.
2. Ajusta **Tiempo hasta el salvapantallas** (segundos sin tocar).
3. Elige el contenido: **Reloj**, **Fotos** o **Vista del panel de control**.
4. Con *Fotos*: elige la fuente (*Tiempo*, *Tema*, *Propias*, *Entidades de imagen*) y cada cuánto cambian.

> [!TIP]
> En el salvapantallas: desliza a izquierda/derecha para la foto siguiente/anterior, hacia arriba para cerrar, hacia abajo para apagar la pantalla, doble toque para pausar.

## Casos típicos

| Si … | entonces … |
|---|---|
| quieres ver el tiempo de fuera como imagen | *Fotos* › fuente **Tiempo**, **Tiempo animado** activado |
| quieres ver próximas citas y tareas en el salvapantallas | tarjeta *Salvapantallas* › **Citas y tareas**: calendarios, listas de tareas, tiempo de visualización |
| tienes tu propia estación meteorológica | tarjeta *Salvapantallas* › Tiempo › **Estación meteorológica**: temperatura, humedad, sensor de lluvia |
| te gustan las fotos de naturaleza o ciudad | fuente **Tema** (clave gratuita de Pixabay) |
| tienes tus fotos en HA, Immich o Google Fotos | fuente **Propias** › carpetas multimedia |
| quieres ver cámaras en reposo | fuente **Entidades de imagen** (hasta 8, rotando o en cuadrícula) |
| las fotos deben ir con la hora del día | cambio **Al cambiar la hora del día** (fotos propias: carpetas como `Sunset`, `Night`) |
| una automatización debe mostrar el salvapantallas | `switch.<display>_screensaver` encendido (retenido, sin apagado auto; ver [Control de pantalla](Screen.md)) |
| el texto se lee mal sobre una foto clara | el fondo tras el reloj y la información se adapta solo (*Fotos › Legibilidad*) |

<!-- help:screensaver -->
<a id="screensaver"></a>

## Salvapantallas

![Salvapantallas](../images/wiki/help/timeline.es.svg)

Tras el tiempo de inactividad, el salvapantallas sustituye el panel de control por un reloj, fotos o una vista del panel de control. Al tocar se vuelve al panel de control.

Pantalla › Tiempos controla cuándo se inicia el salvapantallas y cuándo se apaga la pantalla. Las entidades de información muestran elementos como la próxima cita, tareas pendientes o lecturas de sensores; los reproductores multimedia solo aparecen durante la reproducción. Con ↑/↓ junto a una entidad cambias el orden en que aparecen.

**Animaciones de ocasiones** (app 3.4.7+, integración 3.2.8+): de vez en cuando, una animación corta y divertida sobre el reloj o las fotos: un muñeco de nieve en invierno, fuegos artificiales en Nochevieja, el conejo de Pascua, calabazas y murciélagos en Halloween, Papá Noel en Adviento y Navidad, confeti en Carnaval, tarta y confeti en los cumpleaños con «¡Feliz cumpleaños, Ana!». Los cumpleaños salen de los calendarios elegidos: eventos con «Cumpleaños» o «Birthday» en el título. Prioridad: cumpleaños, luego festivo, luego estación. *Intervalo* fija los minutos entre dos animaciones; descansan de noche (salvo los fuegos de Nochevieja) y en los modos *No molestar* y *Dormir*. *Probar animación* reproduce una al momento mientras funciona el salvapantallas. Las animaciones proceden de LottieFiles (Lottie Simple License) y las entrega la integración, no la app. *También sobre el panel* las reproduce de vez en cuando también sobre la página del panel cuando el salvapantallas está apagado (intervalo propio, 60 minutos por defecto): solo figuras en una esquina o cruzando la pantalla, sin efectos a pantalla completa, y los toques llegan al panel. Mientras el salvapantallas muestra una animación del tiempo, tampoco hay efectos a pantalla completa.

<!-- /help:screensaver -->

<!-- help:photos -->
<a id="photos"></a>

## Fotos

![Fotos](../images/wiki/help/phases.es.svg)

![Fotos](../images/wiki/help/glass.es.svg)

Las fotos vienen de una fuente: fotos del tiempo libres (HA Panel o Pixabay), tus carpetas de medios de HA o entidades de imagen y cámara.

El tiempo animado (fuente Tiempo) compone la imagen en cuatro capas: la foto al fondo, delante el tiempo en profundidad, luego un cristal transparente con gotas, regueros o polvo, y delante el reloj y la información. La foto se tiñe según el tiempo. Vista previa: Fotos › Vista previa › Ver fotos; *Ver en la pantalla* hace que la pantalla lo dibuje con el tiempo elegido.

Cambio de foto por tiempo, al cambiar la hora del día y el tiempo, combinables. La hora del día sigue al sol en 6 etapas. Asigna tus fotos por subcarpeta o nombre de archivo: morgendaemmerung, sonnenaufgang (o morgen), tag, sonnenuntergang (o abend), abenddaemmerung, nacht. Si falta una etapa, se usa la más general, luego fotos sin esa palabra.

**Ambiente** (app 3.4.6+, integración 3.2.6+): vídeos tranquilos en bucle al estilo de un salvapantallas de TV – nubes, mar, bosque, montañas, vistas aéreas, cascadas, cielo estrellado, espacio – y/o imágenes fijas de los mismos temas (*Contenido*: mixto, vídeos, imágenes fijas). Con *Seguir el tiempo* primero elige escenas según el tiempo y la hora del día. Requiere una clave gratuita de la API de Pixabay; HA descarga los archivos una vez, guarda hasta 1,5 GB y los sirve él mismo, la pantalla también los almacena. *Calidad de vídeo* Automático = 720p en pantallas débiles (Shelly X2, NSPanel, Android 8), si no 1080p; *Solo imágenes fijas* no reproduce vídeos. El tiempo animado también funciona sobre vídeos, sin refracción.

<!-- /help:photos -->

<details>
<summary>Contenidos</summary>

| Modo | Muestra |
|---|---|
| Reloj | reloj digital o analógico con fecha, tiempo y entidades de información (calendario, tareas, valores de sensores, reproduciendo); como la tarjeta de reloj: fecha en el reloj, todos los estilos de esfera, *Fondo* = disco tras la esfera |
| Fotos | fotos con reloj de **una fuente** |
| Vista del panel de control | una vista del panel asignado |

**El primer toque actúa** (solo vista del panel, desactivado de fábrica): la vista sigue visible, solo atenuada; por eso un toque en una tarjeta actúa al instante y a la vez termina el salvapantallas. Desactivado: el primer toque solo termina el salvapantallas. Una pantalla apagada siempre solo se despierta. Requiere la app 3.4.6 o posterior.

**Tiempo en el cristal** (solo vista del panel, desactivado de fábrica): el tiempo animado tras el cristal del salvapantallas de fotos (gotas, nieve, niebla, granizo, rayos, sol, estrellas) se superpone a la vista atenuada y sigue la entidad meteorológica del salvapantallas y la hora del día. Los toques siguen llegando a la vista. Consume algo de rendimiento en pantallas débiles. Requiere la app 3.4.6 o posterior.

Tocar el tiempo o el bloque multimedia abre el diálogo de más información correspondiente. Las actividades en directo e
insignias pueden aparecer en el salvapantallas ([Notificaciones](Notifications.md)).

**Reproduciendo** (Multimedia › Apariencia): mientras suena un reproductor elegido, el salvapantallas muestra una

*Posición de las insignias*: borde superior (por defecto), borde inferior o bajo reloj y tiempo; reloj, tiempo y carátula dejan sitio. *Radio, lista, álbum* (en *Contenido*, solo con «Reproduciendo») muestra la emisora, la lista o el álbum en la carátula – como insignia (icono + nombre) o minicarátula (imagen de la emisora o de la lista, solo si difiere de la carátula de la pista; álbumes siempre como insignia, app 3.4.5+), en una de seis posiciones, dentro o centrada sobre el borde. Al tocar se abre «Explorar multimedia» justo ahí: emisoras, la lista en reproducción con sus pistas o el álbum. Music Assistant no pasa el origen de una pista a HA; con HOMEii Flow Engine, HA Panel lo lee de la cola, sin él, al tocar se abre la lista de todas las listas (app 3.4.5+).

**Protección contra quemado** (*Disposición*): desplaza el contenido unos píxeles cada minuto contra el quemado OLED. Desactivada por defecto, porque en pantallas LCD reloj y tiempo solo saltan (app 3.4.5+).
carátula grande, título, artista, progreso y botones anterior/reproducir/siguiente;
reloj y tiempo arriba. *Fondo*: *Color de la portada* (degradado suave) o *Foto del salvapantallas* (foto y animación del tiempo tras un cristal, *Oscurecer cristal* 0–90 %). *Degradado de la portada* (con *Foto del salvapantallas*) pone además el degradado de la portada sobre la foto, 0–100 % (0 = desactivado). Tocar la portada o el título/artista/álbum abre el reproductor como *Tocar reproducción*; tocar fuera cierra el salvapantallas; una portada nueva y el degradado se funden suavemente. *Solo con apps*: «Reproduciendo» solo mientras en el reproductor se ejecuta una de las apps elegidas (p. ej. Apple TV: Música, Spotify). Con *Color de la portada*, *Sin portada: foto del salvapantallas* muestra la foto y el tiempo tras el cristal si la reproducción no tiene portada. *Posición del reloj* y *Posición del tiempo*: arriba o abajo, a la izquierda, en el centro o a la derecha (misma posición = uno debajo del otro). Opcionalmente se activa solo al empezar la reproducción (pantalla encendida y sin
tocar 10 s); desactivado de fábrica. Con varios reproductores, *Activado por* elige cuáles lo muestran (los demás siguen en pequeño). El contenido (título, artista, álbum, app) y *Mostrar carátula* también se aplican aquí. *Fecha* desactivada oculta cualquier fecha, también en el reloj.

**Estilos de reloj** (Reloj › Contenido › Tipo): digital, analógico, reloj de paletas, reloj de pared, reloj de palabras (rejilla alemana o inglesa, minutos como puntos en las esquinas), reloj M3, Clock-Weather (símbolo y estado del tiempo junto a la hora, requiere una entidad de tiempo), grande en negrita con degradado de la foto, mínimo apilado. En Apariencia: fuente y color (automático o fijo).

</details>

<details>
<summary>Estación meteorológica local</summary>

Junto a la entidad del tiempo puedes elegir, por pantalla, sensores de tu propia estación meteorológica: tarjeta *Salvapantallas* › Tiempo › **Estación meteorológica**.

| Sensor | Efecto |
|---|---|
| Temperatura | se muestra en lugar de la temperatura del servicio meteorológico |
| Humedad | aparece junto a la temperatura (solo con sensor) |
| Lluvia | corrige el estado: indica seco pero el servicio dice lluvia → nubes en vez de lluvia (la tormenta sigue siendo tormenta, el aguanieve pasa a nieve); indica lluvia pero el servicio dice seco → lluvia. Vale para la foto, el tiempo animado y el icono |

El estado, la previsión y las fotos del tiempo siguen viniendo de la entidad del tiempo. Un sensor de lluvia puede ser un sensor binario (encendido = lluvia) o un sensor con intensidad de lluvia, p. ej. mm/h (por encima de 0 = lluvia); un total diario no sirve. Mientras un sensor no está disponible, vale el valor de la entidad del tiempo. Requiere la app 3.3.5 o posterior.

</details>

<details>
<summary>Citas y tareas</summary>

La tarjeta *Salvapantallas* › **Citas y tareas** muestra citas de calendarios y tareas abiertas de listas directamente en el salvapantallas, cada una con símbolo, título y hora. Hasta 8 calendarios y 8 listas de tareas por pantalla. Posición y tamaño como en los demás contenidos (*Disposición*).

**Cuándo aparece una entrada** (*Tiempo de visualización*):

| Ajuste | Efecto |
|---|---|
| Mostrar antes | la entrada aparece este tiempo antes del inicio (cita) o del vencimiento (tarea), p. ej. 1 día; por defecto 1 h |
| Mostrar después | sigue este tiempo tras el final; desactivado por defecto |
| Mostrar hasta | *Final*: hasta el final de la cita más *Mostrar después*; *Inicio*: desde el inicio solo *Mostrar después* |
| Mantener vencidas | las tareas vencidas siguen visibles (marcadas) hasta completarlas; activado por defecto |
| Tareas sin fecha | desactivado por defecto; entonces solo con `[show always]` |

**Por entrada**, una línea en la descripción sustituye los tiempos: `[show -1d +2h]` (1 día antes, 2 horas después), `[show always]`. Unidades: `d`, `h`, `m` (también `HH:MM`). Una tarea con solo fecha cuenta todo el día.

**Por calendario / lista** (desde 3.2.4, app desde 3.4.4): cada calendario y lista de tareas usa los valores de *Tiempo de visualización*, pero puede fijar los suyos: *Mostrar antes* (también **Todos los próximos**), *Mostrar después*, en calendarios *Mostrar hasta* y *Días de antelación*, en listas *Mantener vencidas* y *Tareas sin fecha*. Ejemplo: lista «Rutinas» con *Todos los próximos*, las demás fuentes 1 h antes. *Todos los próximos* también existe como valor general; los eventos llegan entonces hasta *Días de antelación*. La línea `[show …]` de una entrada sigue teniendo prioridad.

*Apariencia*: *Como máximo* 1–10 entradas (vencidas primero, luego por hora), *Días de antelación* = hasta dónde se cargan las citas. Sin entradas visibles, el bloque desaparece. El salvapantallas solo redibuja cuando una entrada aparece o desaparece (y a medianoche), no cada minuto. Requiere la app 3.4.3 o posterior.

*Aspecto* (app 3.4.4 o posterior): **Lista por días** (predeterminado; encabezado del día, hora a la izquierda, color del calendario como barra), **Mosaicos** (un mosaico de cristal por entrada con borde de color, hora grande, lugar debajo) o **Línea de tiempo** (línea con puntos del color del calendario y marca *ahora*).

*Al tocar*: **Detalles** (predeterminado) abre una ventana con hora, calendario, lugar y descripción; las tareas tienen **Hecho** para marcarlas. **Tarjeta** abre la tarjeta de calendario o de lista de tareas como ventana. **Nada** solo cierra el salvapantallas. Como todas las ventanas sobre el salvapantallas, se cierran tras el tiempo ajustado (60 s por defecto).

</details>

<details>
<summary>Fuentes de fotos y hora del día</summary>

La tarjeta **Fotos** empieza por la fuente; solo se muestran sus opciones.

| Fuente | Muestra | Opciones |
|---|---|---|
| Tiempo | fotos según el tiempo actual (requiere una entidad de tiempo, tarjeta *Salvapantallas* › Tiempo) | fuente HA-Panel o Pixabay (+ motivo), **Tiempo animado** (ver abajo) |
| Tema | fotos de Pixabay sobre uno o varios temas, sin depender del tiempo: naturaleza, paisaje, montañas, mar, bosque, flores, ciudad, cielo | temas (selección múltiple); requiere clave API gratuita de Pixabay |
| Propias | carpetas multimedia de HA (también Immich o Google Fotos vía HA); URL de imagen en *Más fuentes* | carpetas |
| Entidades de imagen | hasta 8 entidades `image.` / `camera.` | rotación o cuadrícula, intervalo de actualización (nueva imagen de cámara), rellenar o mostrar entera |

Las imágenes del tiempo siguen la **hora del día** según la altura del sol (amanecer, día, atardecer, noche): fotos para
amanecer, atardecer y noche, fotos de día teñidas en el crepúsculo. Las fotos de HA-Panel son CC0 / dominio público y
vienen del [repositorio de la app](https://github.com/chochb/HA-Panel/tree/main/weather)
([créditos](https://github.com/chochb/HA-Panel/blob/main/weather/CREDITS.md)). Home Assistant busca y sirve las fotos de
Pixabay (la clave nunca sale de HA); **No encaja** oculta para siempre la foto de Pixabay actual. **Estación y región** (activado por defecto) adapta las fotos de Pixabay a la estación actual y a la zona climática de la ubicación de HA: sin nieve en verano ni palmeras en Europa central; en el hemisferio sur las estaciones se invierten.

**Hora del día en 6 pasos** según la altura del sol: noche (bajo −6°), alba (−6…0°, subiendo), salida del sol (0…8°),
día, puesta de sol (8…0°, bajando), anochecer (0…−6°).

**Fotos propias por hora del día:** con el disparador *Al cambiar la hora del día*, el salvapantallas solo muestra fotos
cuya subcarpeta o nombre contenga una palabra de hora del día, p. ej. una carpeta `Screensaver` con subcarpetas `Dawn`,
`Sunrise`, `Day`, `Sunset`, `Dusk`, `Night` (las palabras en los demás idiomas del panel también valen; *Morning* cuenta
como salida del sol, *Evening* como puesta), o nombres como `lago_sunset.jpg`. Si un paso no tiene fotos se usa el paso
más amplio (mañana/tarde), luego fotos sin esa palabra y luego fotos de día. Solo se lee un nivel de subcarpetas.
**Probar hora del día** (Tiempo, Tema, Propias) muestra durante 2 minutos las imágenes de la hora elegida mientras el
salvapantallas está activo.

</details>

<details>
<summary>El tiempo tras el cristal (animaciones)</summary>

Con la fuente *Tiempo* y **Tiempo animado** activado, el salvapantallas construye la imagen en cuatro capas, inspiradas en Apple Tiempo:

1. **Foto** – teñida según el tiempo (lluvia más oscura y desaturada, noche más azul).
2. **Tiempo en profundidad** – lluvia, nieve, granizo, rayos, niebla, viento, sol y estrellas entre la foto y el cristal.
3. **Cristal transparente** – gotas, cristales, vaho o polvo *sobre* el cristal que refractan la foto.
4. **Reloj e información** delante.

| Tiempo | Qué se mueve | |
|---|---|---|
| **Soleado** | rayos de sol, destello de lente, polvo en la luz | ![Soleado: animación](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/sunny.webp) |
| **Parcialmente nublado** | rayos más suaves, sombras de nubes, polvo | ![Parcialmente nublado: animación](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/partlycloudy.webp) |
| **Nublado** | sombras de nubes a la deriva, foto apagada | ![Nublado: animación](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/cloudy.webp) |
| **Lluvioso** | finas estelas en tres profundidades; las gotas del cristal resbalan, se unen y refractan la foto | ![Lluvioso: animación](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/rainy.webp) |
| **Aguacero** | lluvia más densa con cortinas, más gotas y más grandes | ![Aguacero: animación](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/pouring.webp) |
| **Tormenta** | rayo ramificado que ilumina la escena, lluvia | ![Tormenta: animación](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/lightning-rainy.webp) |
| **Nieve** | copos en tres profundidades, cristales que se funden en el cristal, escarcha en las esquinas | ![Nieve: animación](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/snowy.webp) |
| **Granizo** | granizo que rebota en el cristal | ![Granizo: animación](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/hail.webp) |
| **Niebla** | cristal empañado, regueros que dejan huellas limpias | ![Niebla: animación](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/fog.webp) |
| **Ventoso** | ráfagas que crecen y amainan, jirones de nubes, polvo en tres profundidades | ![Ventoso: animación](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/windy.webp) |
| **Noche despejada** | estrellas que titilan solo en zonas oscuras de la foto, estrellas fugaces | ![Noche despejada: animación](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/clear-night.webp) |

Grabado en el emulador (perfil Shelly Wall Display XL) con las fotos de HA-Panel. Los dispositivos Android 8 (X2) dibujan la mitad de partículas a 20 fps. **Salvapantallas › Vista previa › Ver salvapantallas** (desde la app 3.3.8) hace que la pantalla construya el salvapantallas de forma invisible con sus propios ajustes y envíe una imagen; contenido, fuente de fotos, tiempo y hora del día se pueden cambiar solo para la vista previa, no se guarda nada. Si el salvapantallas está activo, no cambia; la vista previa se crea invisible a su lado, así que la selección también se aplica (desde la app 3.3.8). **Fotos › Vista previa** muestra, por pantalla y con sus ajustes, las fotos entre las que elige el salvapantallas, cada una con sus etiquetas coloreadas según el motivo (tiempo, hora del día, estación, región, tema), y la animación del tiempo elegido; las fotos de Pixabay que no encajan se pueden descartar ahí mismo. La pantalla no tiene que estar activa. **Probar › Probar hora del día** muestra cualquier hora durante 2 minutos mientras el salvapantallas está activo. Las fotos del repositorio que ya muestran gotas en un cristal se omiten mientras la animación está activa.

</details>

<details>
<summary>Cambio de foto y transición</summary>

| Ajuste | Opciones |
|---|---|
| Cambio de foto | disparadores combinables: tras un tiempo, al cambiar la hora del día (Tiempo, Tema, Propias: las fotos encajan con mañana, día, tarde o noche), al cambiar el tiempo (Tiempo); ninguno = se queda la primera imagen. Entidades de imagen: *Cambiar tras* más intervalo de actualización |
| Transición | fundido, fundido con zoom lento (Ken Burns), corte |
| Duración de la transición | 200–5000 ms (no con *corte*) |

</details>
