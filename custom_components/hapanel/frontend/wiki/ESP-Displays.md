# ESP displays (experimental)

HA Panel can also run on ESP32 touch displays. They get the **HA Panel ESP** firmware (ESPHome + LVGL); the integration translates an existing dashboard into tiles and sends it to the display. There is no separate dashboard builder.

> [!WARNING]
> Early development: tested on a virtual display only. Supported board planned: Guition ESP32-S3-4848S040 (480 × 480).

## Set up

1. Flash the HA Panel ESP firmware and add the display in Home Assistant (ESPHome).
2. ESPHome device › **Configure** › enable **Allow the device to perform Home Assistant actions** (taps need it).
3. Sidebar **HA Panel** › **ESP displays** › choose **Dashboard** and **View** (*All views* = every view becomes pages you swipe through).

## What is transferred

| Dashboard | On the display |
|---|---|
| Tile, entity, button, light, sensor … cards and custom cards with `entity` | one tile |
| Entities and glance cards | one tile per row, the title as heading |
| Heading card | heading over the full width |
| Grid, vertical/horizontal stack, conditional | their cards |
| Everything else (markdown, graphs, pictures …) | listed under **Not transferred** |

Lights and switches toggle on tap; dimmable lights get a slider (two columns). Scenes and scripts run on tap. Other entities show their state. Changes to the dashboard reach the display by themselves.

## Adjust for the ESP display only

Under **Adjust tiles**, per entity: **width**, **name** or **hide**. The dashboard itself stays unchanged. Hidden tiles are listed under **Hidden** (**Show again**). Tap a tile in the **Preview** to jump to its row.
