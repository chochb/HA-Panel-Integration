# Modos

Un modo es un **conjunto de ajustes** que se cambia con un toque, como Concentración en iOS: *No molestar* silencia notificaciones y sonido al tocar y pausa la voz, *Dormir* deja la pantalla oscura y en silencio. Un modo solo guarda lo que **difiere de Standard**; volver a Standard lo restablece todo.

![Modo y usuario en la pantalla](../images/wiki/a/a-modes.webp)

1. El círculo muestra el modo (anillo de color con un pequeño símbolo) y el usuario (imagen en el centro), aquí en el salvapantallas como casilla de la disposición.
2. Al tocarlo se abre *Modo y usuario*: elegir directamente un modo o un usuario.

## Configurar

![Área Usuarios y modos en HA Panel](../images/wiki/modes-setup.es.jpg)

1. **HA Panel** › pantalla › **Usuarios y modos** (en *Funciones*), tarjetas *Actual*, *Modos* y *Cambiar*. *Actual* también está en *Resumen*.
2. **Actual**: cambiar el modo activo al momento, opcionalmente *Volver a Standard* en 1, 3 u 8 horas (más formas abajo).
3. **Modos**: **Editar** en un modo, o **＋ Nuevo modo**. Su ventana muestra *General* (nombre, icono, color), *Activar automáticamente* (horario) y *Distinto de Standard*: todo lo que el modo ajusta distinto en esta pantalla (↺ = como Standard). Los ajustes se agrupan por área; cada grupo muestra *x de y distintos de Standard* y se despliega. Marcar un ajuste lo añade al modo, desmarcarlo lo quita.
4. Opcional: **Editar en las áreas** muestra todas las áreas con los valores de este modo; un valor cambiado vale **solo en este modo** (● marca una diferencia). **Listo** en la barra sale.

El **icono de cambio** en la cabecera (a la izquierda del libro del wiki) lleva allí desde cualquier área: elige un modo o usuario para ver y cambiar sus valores. No activa nada.

Nombre, icono, color y horario valen para todas las pantallas; lo que cambia un modo y la activación valen por pantalla. El botón copiar en la ventana del modo lo pasa a otras pantallas.

## Casos típicos

| Quiero … | Ajuste |
|---|---|
| oscuridad y silencio de noche | *Dormir* con horario, p. ej. 22:00–07:00 |
| sin avisos durante una película | *No molestar* durante 3 horas (*Resumen › Actual › Volver a Standard*) |
| la pantalla del dormitorio oscura al acostarme | automatización con `hapanel.set_mode` (ejemplo abajo) |
| que un temporizador no suene en *Dormir* | en *Dormir*: **Suena en** *En ningún sitio* (tarjeta *Temporizador · Sonido*) |
| ver el modo activo en el salvapantallas | *Salvapantallas* › *Contenido* › *Actividades en directo* › **Icono del modo** |

## En detalle

<details><summary>Cambiar de modo</summary>
<a id="switch"></a>

- **Usuarios y modos › Actual** (también *Resumen*): *Modo activo*, opcionalmente *Volver a Standard* en 1, 3 u 8 horas.
- **En la pantalla**: página de ajustes › Pantalla › Modo, o un botón/gesto con *Modo*.
- **Entidad**: selector *Modo* de la pantalla, p. ej. en un panel.
- **Horario**: un ayudante Horario en el modo; al empezar un bloque se activa el modo, al acabar vuelve a Standard.
- **Automatización**:

```yaml
action: hapanel.set_mode
data:
  area_id: dormitorio
  mode: Dormir          # nombre o id del modo, "Standard" vuelve al normal
  duration: "08:00:00" # opcional; o until: "2026-12-14 07:00:00"
```

</details>

<details><summary>Usuarios</summary>
<a id="users"></a>

Un **usuario** es, como un modo, una capa sobre el *Estándar*, pero para una persona: panel, tema, fotos del salvapantallas, reproducción, calendarios y listas de tareas en el salvapantallas, pipeline de voz y sonidos. **Prioridad: Estándar < Usuario < Modo**, así que un modo prevalece (p. ej. *Dormir* sigue oscuro). **Ningún usuario** es el estándar: se aplican los ajustes de la pantalla. Para un invitado, créalo como usuario propio.

![Tarjetas Usuario, En la pantalla y Cambiar](../images/wiki/users-setup.es.jpg)

1. **Usuarios y modos** › tarjeta **Usuario**: **Personas de Home Assistant** toma foto y nombre de las personas, **＋ Nuevo usuario** crea uno sin persona. **Editar** abre su ventana como en un modo. *General › Imagen*: por defecto la imagen de la persona en Home Assistant, si no **Propia** (subir) o solo **Icono**. *Terminar usuario*: *Nunca*, *Después del salvapantallas* (el salvapantallas aún muestra fotos y citas del usuario, al despertar ya no hay usuario activo) o *Cuando no hay nadie* (necesita presencia en *Hardware y presencia*).
2. **En la pantalla** (tarjeta): Pestañas **Panel de control**, **Salvapantallas** y **Salvapantallas de música**, cada una con *Mostrar*, *Mostrar como* **Círculo** (foto del usuario con anillo del color del modo y pequeño símbolo del modo) o **Insignia** (va primero en la fila de insignias como una insignia en directo, sin posición propia), *Muestra* (*Modo*, *Usuario* o *Ambos*; el símbolo solo aparece si hay un modo o un usuario elegido), *También sin modo ni usuario* (lo muestra siempre), *Posición* (cuadrícula de 9; en el salvapantallas de música sin el centro, que es para la carátula), *Colocación* (*Sobre el borde*/*En la imagen*), *Tamaño* y *Tocar* (*Selección*: lista de modos y usuarios, *Rotar*, *Nada*). En el salvapantallas, con *En la imagen* el círculo es una casilla de la disposición (no tapa nada); con *Sobre el borde* queda pegado al borde de la pantalla y la casilla queda libre. En el salvapantallas de música (vista *«Reproduciendo»*, desactivado de fábrica) el reloj, el tiempo, la carátula y las insignias en vivo dejan sitio al círculo. Con *Insignia* no se aplican *Posición*, *Colocación* ni *Tamaño*. En el área Salvapantallas, las filas *Contenido › Modo y usuario* y *Reproducción › Vista grande › Modo y usuario* solo muestran el estado; *Cambiar* abre aquí la pestaña correspondiente. **Aplicar a** copia los ajustes de la pestaña abierta a otra pestaña o a *Ambos*; si la posición copiada es el centro, el salvapantallas de música conserva la suya. Necesita la app 3.4.10b1 o más reciente (las apps anteriores usan en todas partes *Mostrar como*, *Muestra* y *También sin modo ni usuario* de la pestaña *Panel de control*).
3. **Cambiar** (tarjeta con todas las vías): tarjeta *Actual* › *Usuario* (también *Resumen › Actual › Usuario activo*), entidad *Usuario* de la pantalla, acción `hapanel.set_person` (`person`: nombre o ID, `none` = ningún usuario), en la pantalla con el símbolo o una tecla/gesto «Cambiar usuario».

Cambiar a un usuario con **más derechos** (acceso a ajustes) requiere el PIN de ajustes.

En un modo o usuario las áreas muestran todas las filas como siempre; lo que no puede cambiar está **bloqueado** (atenuado, con 🔒 tras el nombre; su información emergente dice *Se aplica en todos los modos, se cambia en Standard.* o *Se aplica a todos los usuarios, se cambia en Standard.*). La tarjeta *Más ajustes* nombra los valores que el modo o usuario cambia y que no tienen fila en la página. En la ventana de un modo solo hay una sección abierta a la vez. En el salvapantallas, *Reloj*, *Reproducción* y *Citas y tareas* se ven como en Estándar; *Editar* abre la misma ventana con el estilo de reloj, los reproductores, los calendarios y las listas del modo o usuario, el resto queda bloqueado. Si cambias en *Estándar* una fila que un modo o usuario establece, el cambio se aplica al instante y queda después como Estándar; una nota bajo la fila indica qué establece el modo o usuario activo.

</details>

<a id="more"></a>
<details>
<summary>Qué muestran las filas</summary>

![Ajustes del modo Dormir](../images/wiki/modes-layer.es.jpg)

1. **Barra**: estás editando este modo; **Listo** lo deja.
2. **●** y *Predeterminado: …*: el modo fija aquí su propio valor.
3. **🔒** en un área o fila: ningún modo lo cambia.

| La fila muestra | Significado |
|---|---|
| ● y *Estándar: …* | el modo fija su propio valor; debajo, el valor de Standard |
| nada bajo el nombre | ningún modo puede cambiarlo; un cambio vale en todas partes |

Los ajustes de modo sin fila propia en un área (p. ej. *Notificaciones silenciadas*, o los del salvapantallas mientras está desactivado en Standard) se ajustan en la ventana del modo, en *Distinto de Standard* (márcalo).

</details>

<details>
<summary>Qué puede cambiar un modo</summary>

| Área | Ajustes |
|---|---|
| Panel y apariencia | panel, barra de título, zoom, tema, claro/oscuro, botón atrás, área táctil mayor |
| Pantalla | salvapantallas tras, apagado, activación por toque/acercamiento/notificación, presencia, tras despertar, brillo fijo/automático, brillo, brillo en el salvapantallas |
| Salvapantallas | activado/desactivado, fondo, tiempo animado, fuente de fotos, rotación de imágenes, página del panel, reloj, reproductor |
| Temporizador | aviso/borde luminoso al final, suena en, tono, duración, volumen, sonar solo si hay alguien |
| Actividades en directo e insignias | directo activado/desactivado, mostrar como, solo si hay alguien, notificaciones silenciadas |
| Asistente de voz | en pausa, palabra de activación y segunda palabra, sensibilidad, tonos, aviso visual, salida al altavoz y volumen |
| Termostato | modo (horario, confort, eco …), temperatura de confort |
| Sistema | acceso a los ajustes |

Botones y gestos son iguales en todos los modos.

**Voz en pausa** en lugar de *asistente de voz apagado*: la pantalla no escucha, no suena ni brilla, pero el satélite y el dispositivo ESPHome siguen ahí, al reanudar no hace falta configurar nada. Anuncios y temporizadores siguen funcionando. *No molestar* y *Dormir* lo usan.

**Los temporizadores suenan en todos los modos**, como un despertador: un temporizador que termina suena y despierta la pantalla aunque las notificaciones estén silenciadas, según lo ajustado en *Suena en*. De fábrica, *No molestar* y *Dormir* no cambian eso. En la tarjeta *Temporizador · Sonido* un modo puede ajustar de otra forma **Suena en** (*En ningún sitio*: pantalla y altavoz en silencio, el aviso aparece igualmente; *Pantalla*: el altavoz queda en silencio; *Altavoz*; *Ambos*), **Tono**, **Duración del tono** y **Volumen del timbre**, p. ej. *Dormir*: más bajo y corto. En un modo estas filas se ven como en *Standard*, con ● y ↺. Al terminar el modo vuelve a valer *Standard*.

</details>
