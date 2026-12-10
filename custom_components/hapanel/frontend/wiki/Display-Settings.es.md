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
| el texto es demasiado pequeño o grande | **Zoom** en pasos del 5 % (barra lateral *Panel de control* › *Visualización*, o en la pantalla) |
| no quieres la barra de pestañas | desactiva la **Barra de título**; desliza para cambiar de vista |
| la pantalla debe volver a una vista | **Vista de inicio**: vuelve tras 10 s con la pantalla apagada |
| deslizar dos dedos hacia arriba debe apagar la luz | automatización sobre el evento *Deslizar* `up_2` (ejemplo abajo) |
| quieres un gesto secreto | página de ajustes › *Gestos* › grábalo y asígnalo |

<details>
<summary>Secciones de la página de ajustes</summary>

| Sección | Contenido |
|---|---|
| Pantalla | brillo, brillo automático, apagado automático, tiempo hasta apagar, acercamiento, despertar al tocar, sonido al tocar |
| Apariencia | modo claro/oscuro, tema, zoom, barra de título |
| Termostato | preajustes, programa, sensor, modo autónomo sin HA |
| Notificaciones | notificaciones abiertas, silencio, sonido, posición, direcciones de deslizamiento, barra luminosa, insignias en vivo |
| Gestos | grabar y asignar gestos |
| Sistema | conexión y dirección HA, actualización, reiniciar la app, vaciar caché, restablecer zoom/tema, adb, registro |

Los elementos poco usados están en subpáginas con flecha atrás.

</details>

<details>
<summary>Zoom</summary>

El zoom es un factor sobre la densidad del sistema Android en **pasos del 5 %** (100 % = sistema). X2 y X2i llegan a
170 % (aprox. un diseño CSS de 240 px de ancho). Se ajusta con la entidad de selección *Zoom*, la barra lateral
(*Panel de control* › *Visualización*) o la página de ajustes. El zoom cambia el número de columnas de las vistas de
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
