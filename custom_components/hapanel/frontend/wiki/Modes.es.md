# Modos

Un modo es un **conjunto de ajustes** que se cambia con un toque, como Concentración en iOS: *No molestar* silencia notificaciones y sonido al tocar y pausa la voz, *Dormir* deja la pantalla oscura y en silencio. Un modo solo guarda lo que **difiere de Standard**; volver a Standard lo restablece todo.

![Título de página con la píldora de modo](../images/wiki/modes-pills.es.jpg)

## Configurar

![Área Modos en HA Panel](../images/wiki/modes-setup.es.jpg)

1. **HA Panel** › pantalla › área **Modos**.
2. **Modo activo**: activar un modo ahora mismo (más formas abajo).
3. **Modos**: tocar un modo o **＋ Nuevo modo** para editarlo. Todas las áreas muestran entonces los ajustes de ese modo; un valor cambiado vale **solo en este modo** (● marca una diferencia, ↺ vuelve a Standard). **Listo** en el aviso superior sale.
4. Opcional: dar al modo un **horario** (su resumen) para que cambie solo.

La **píldora de modo** junto al título abre los ajustes de un modo desde cualquier área; no lo activa.

Nombre, icono, color y horario valen para todas las pantallas; lo que cambia un modo y la activación valen por pantalla. El botón copiar del aviso pasa un modo a otras pantallas.

## Casos típicos

| Quiero … | Ajuste |
|---|---|
| oscuridad y silencio de noche | *Dormir* con horario, p. ej. 22:00–07:00 |
| sin avisos durante una película | *No molestar* durante 3 horas (*Resumen › Actual › Durante un tiempo*) |
| la pantalla del dormitorio oscura al acostarme | automatización con `hapanel.set_mode` (ejemplo abajo) |
| que un temporizador no suene en *Dormir* | en *Dormir*: **Suena en** *En ningún sitio* (tarjeta *Temporizador · Sonido*) |
| ver el modo activo en el salvapantallas | *Temporizadores y actividades en vivo* › *En el salvapantallas* › **Icono del modo** |

## Cambiar de modo

- **Resumen › Actual**: *Modo*, opcionalmente *Durante un tiempo* (1, 3 u 8 horas, luego vuelve a Standard).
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

## En detalle

<a id="more"></a>
<details>
<summary>Qué muestran las filas, «Más ajustes del modo»</summary>

![Ajustes del modo Dormir](../images/wiki/modes-layer.es.jpg)

| La fila muestra | Significado |
|---|---|
| ● y ↺ | el modo fija su propio valor |
| *Estándar: …* sin ● | el modo puede cambiar este ajuste, pero usa el valor de Standard indicado |
| nada bajo el nombre | ningún modo puede cambiarlo; un cambio vale en todas partes |

El **resumen** del modo contiene nombre, icono, color, horario, *Eliminar modo* y la lista de todas sus diferencias. Los ajustes de modo sin fila propia en un área (p. ej. *Notificaciones silenciadas*, o los del salvapantallas mientras está desactivado en Standard) están en la tarjeta **Más ajustes del modo**.

</details>

<details>
<summary>Qué puede cambiar un modo</summary>

| Área | Ajustes |
|---|---|
| Pantalla | brillo, brillo automático, apagado automático y tiempo, activación por toque/acercamiento, vista de inicio |
| Salvapantallas | activado/desactivado, contenido, tiempo, brillo, rotación de imágenes, efectos del tiempo |
| Notificaciones | acción, silencio, insignias en vivo, insignias en vivo en el salvapantallas |
| Sonido y voz | sonido al tocar, asistente de voz, palabra de activación, sonido de activación, tono tras hablar, voz en pausa, suena en, tono, duración del tono, volumen del timbre (temporizadores) |
| Apariencia | claro/oscuro, tema, barra de título, panel |
| Presencia | qué hace la pantalla cuando alguien llega o se va |

Botones y gestos son iguales en todos los modos.

**Voz en pausa** en lugar de *asistente de voz apagado*: la pantalla no escucha, no suena ni brilla, pero el satélite y el dispositivo ESPHome siguen ahí, al reanudar no hace falta configurar nada. Anuncios y temporizadores siguen funcionando. *No molestar* y *Dormir* lo usan.

**Los temporizadores suenan en todos los modos**, como un despertador: un temporizador que termina suena y despierta la pantalla aunque las notificaciones estén silenciadas, según lo ajustado en *Suena en*. De fábrica, *No molestar* y *Dormir* no cambian eso. En la tarjeta *Temporizador · Sonido* un modo puede ajustar de otra forma **Suena en** (*En ningún sitio*: pantalla y altavoz en silencio, el aviso aparece igualmente; *Pantalla*: el altavoz queda en silencio; *Altavoz*; *Ambos*), **Tono**, **Duración del tono** y **Volumen del timbre**, p. ej. *Dormir*: más bajo y corto. En un modo estas filas se ven como en *Standard*, con ● y ↺. Al terminar el modo vuelve a valer *Standard*.

</details>
