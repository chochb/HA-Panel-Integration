# Modos

Un modo es un **conjunto de ajustes** que cambias con un toque, como Concentración en el iPhone: *Do not disturb* silencia notificaciones y sonido táctil y pausa la voz, *Sleep* deja la pantalla oscura y en silencio. Un modo solo guarda lo que **difiere de Estándar**; volver a Estándar lo restablece todo.

Predefinidos: **Do not disturb**, **Focus** y **Sleep** (nombres editables). Puedes cambiarlos, borrarlos y crear los tuyos. Nombre, icono, color y horario valen para todas las pantallas; **lo que cambia un modo y el cambio de modo son por pantalla**.

## Editar un modo

![Título de la página con la píldora de modo](../images/wiki/modes-pills.png)

1. Abre **HA Panel** en la barra lateral y elige una pantalla.
2. Abre la sección **Modos** y toca un modo de la lista, o **＋ Nuevo modo**. La **píldora del modo** junto al título de la página (icono y nombre, al principio *Estándar*) hace lo mismo desde cualquier sección.
3. Todas las áreas muestran ahora **los ajustes de ese modo**. Un aviso arriba indica el modo.
4. Cambia un valor: vale **solo en este modo** (● marca una diferencia, ↺ vuelve a Estándar).
5. **Listo** en el aviso (o elegir *Estándar*) sale del modo.

Elegir un modo en la píldora **no** lo activa; solo muestra sus ajustes.

![Ajustes del modo Sleep](../images/wiki/modes-layer.jpg)

| La fila muestra | Significado |
|---|---|
| ● y ↺ | el modo pone su propio valor |
| *como Estándar* | el modo no toca este ajuste |
| *todos los modos* | ningún modo puede cambiarlo; un cambio vale en todas partes |

**Resumen** contiene nombre, icono, color, horario, *Eliminar modo* y la lista de diferencias. Cada diferencia vale solo para la pantalla elegida. Para pasar un modo a otras pantallas usa el botón de copiar del aviso (un modo) o de la tarjeta *Modos* (varios modos). Las pantallas nuevas empiezan con los valores predefinidos del modo.

<a id="more"></a>

Los ajustes de modo sin fila propia en esa área (p. ej. *Notificaciones silenciadas*, o el salvapantallas mientras está apagado en Estándar) están en la tarjeta **Más ajustes del modo**.

## Qué puede cambiar un modo

| Área | Ajustes |
|---|---|
| Pantalla | brillo, brillo automático, apagado automático y tiempo, despertar al tocar/acercarse, página de inicio |
| Salvapantallas | sí/no, contenido, tiempo, brillo, cambio de foto, efectos del tiempo |
| Notificaciones | acción, silencio, insignias en vivo, insignias en el salvapantallas |
| Sonido y voz | sonido táctil, asistente de voz, palabra de activación, tono de la palabra, voz en pausa, sonido al terminar el temporizador |
| Apariencia | claro/oscuro, tema, barra de título, panel |
| Presencia | qué hace la pantalla cuando alguien llega o se va |

> [!NOTE]
> **Voz en pausa** en lugar de *asistente de voz apagado*: la pantalla no escucha la palabra de activación, no suena ni muestra el borde luminoso. Satélite, asistentes y dispositivo ESPHome se mantienen, así que al reanudar no se inicia ninguna configuración. Avisos y temporizadores siguen funcionando. *Do not disturb* y *Sleep* lo usan automáticamente desde la integración 3.2.4 (app 3.4.4).

> [!NOTE]
> **Los temporizadores suenan en todos los modos**, como un despertador: desde la integración 3.2.8 (app 3.4.7) un temporizador que termina suena, despierta la pantalla y muestra su aviso aunque las notificaciones estén silenciadas (*Do not disturb*, *Sleep*), siempre que la pantalla tenga un *Sonido al terminar el temporizador*. Para que un modo siga en silencio, pon **Sonido al terminar el temporizador** en *Apagado* dentro de ese modo (área *Temporizadores y actividades en vivo*, tarjeta *Temporizador*). Si el sonido está apagado para la pantalla, nada cambia: una pantalla silenciada sigue en silencio.

Botones y gestos son iguales en todos los modos.

## Cambiar de modo

- **Resumen › Actual**: selección *Modo*, opcionalmente *Durante un tiempo* (1, 3 u 8 horas, luego vuelve a Estándar).
- **En la pantalla**: Ajustes › Pantalla › Modo, o un botón/gesto con *Modo*.
- **Entidad**: selección *Modo* de la pantalla, p. ej. en un panel.
- **Automatización**: acción `hapanel.set_mode` (pantallas o áreas, duración o fin opcional).
- **Horario**: da al modo un ayudante Horario (Ajustes › Dispositivos y servicios › Ayudantes › Horario) y elige las pantallas. Al empezar un bloque se activa el modo, al acabar vuelve a Estándar.

```yaml
action: hapanel.set_mode
data:
  area_id: dormitorio
  mode: Sleep          # nombre o id del modo, "Standard" vuelve atrás
  duration: "08:00:00" # opcional; o until: "2026-12-14 07:00:00"
```

> [!TIP]
> En **Insignias en vivo › En el salvapantallas** puede verse el icono del modo activo a la izquierda de la barra de insignias del salvapantallas (*Icono del modo*, desactivado por defecto).
