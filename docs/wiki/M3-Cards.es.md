# M3 Cards

HA Panel dibuja de forma nativa las **67 tarjetas y la insignia** de [M3 Cards](https://github.com/j0sp0r/m3-cards): el mismo YAML que en el navegador, sin WebView.

![Cuatro vistas con tarjetas M3 en una Shelly Wall Display XL: inicio, energía, estado y dispositivos](../images/screens/m3-overview-light.jpg)

## Configuración

1. Instala M3 Cards como siempre en Home Assistant (HACS/Marketplace). El navegador y el editor lo siguen necesitando.
2. Construye tu panel con tarjetas `custom:m3-…` en el editor de HA.
3. Asigna el panel a la pantalla. Listo.

> [!TIP]
> Claro y oscuro siguen el modo del tema de la pantalla; `color`, `accent` y los colores de estado salen de la configuración de la tarjeta, como en el navegador.

## Qué cambia en la pantalla

| Si … | entonces … |
|---|---|
| una tarjeta busca sus entidades (batería, aperturas, fugas …) | consulta a Home Assistant directamente, también entidades no usadas en otro sitio |
| una tarjeta muestra energía | usa las mismas estadísticas diarias que el panel de energía de HA |
| usas la barra de navegación | se ancla al borde de la pantalla y deja sitio para la última tarjeta |
| tocas el hash de una tarjeta popup | se abre como un pop-up de Bubble Card |
| tocas la tarjeta de búsqueda | se abre la búsqueda de entidades de la app |

<details>
<summary>Tarjetas compatibles</summary>

| Grupo | Tarjetas |
|---|---|
| Básicas | light, button, chip buttons, heading, cover, cover mini, climate, climate mini, **badge** (`m3-badge`) |
| Hora y tiempo | clock (tiles, shapes, lockscreen, scallop, ring), time (presets, compact, wheel), weather |
| Sala y multimedia | room, media (full, compact, mini, volume only) |
| Estado y ayudantes | gauge, group, progress, battery, counter, status, timer, availability, popup, search |
| Energía | power list, top consumers, power summary, tariff, dynamic tariff, cost, energy, energy flow, energy usage, solar battery, supply, multi graph |
| Seguridad y presencia | alarm, lock, openings, leak, occupancy, presence, check-in |
| Clima y luz | heating, humidifier, climate overview, lights overview |
| Casa y dispositivos | updates, to-do, calendar, waste collection, NAS / system monitor, router, router diagnostics, network devices, vacuum, vacuum maintenance, camera, doorbell, appliance, remote, 3D printer, vehicle, aquarium, plants, pet, public transport departures |
| Detalle y navegación | detail view, navigation bar (footer, floating, segmented, sheet, header) |

</details>

<details>
<summary>Limitaciones conocidas</summary>

- Tarjeta de clima: los estilos `expressive` y `active_fill` se dibujan como el estilo estándar.
- Tarjeta multimedia: la biblioteca abre el navegador multimedia de la app en lugar del panel integrado.
- Tarjeta de sala: aún sin imagen de banner ni chips de vista previa.
- Resumen de luces: tocar una luz abre el diálogo de más información.
- Los filtros de etiquetas (`labels`) se ignoran por ahora.
- Tarjeta de búsqueda: solo búsqueda de entidades, sin Assist.
- Barra de navegación: un `path` relativo cuenta como activo en todas las vistas.

¿Algo se ve distinto que en el navegador? Abre una [incidencia](https://github.com/chochb/HA-Panel/issues/new) con el
YAML de la tarjeta y una captura de ambos.

</details>

<details>
<summary>Agradecimientos</summary>

Diseño, opciones y comportamiento de las tarjetas: [j0sp0r/m3-cards](https://github.com/j0sp0r/m3-cards). HA Panel solo
las redibuja de forma nativa; informa de problemas propios de la pantalla a HA Panel, no a M3 Cards.

</details>
