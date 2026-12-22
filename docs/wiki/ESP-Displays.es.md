# Pantallas ESP (experimental)

HA Panel también funciona en pantallas táctiles ESP32. Reciben el firmware **HA Panel ESP** (ESPHome + LVGL); la integración traduce un panel existente en mosaicos y lo envía a la pantalla. No hay un editor de paneles aparte.

> [!WARNING]
> Desarrollo temprano: probado solo en una pantalla virtual. Placa prevista: Guition ESP32-S3-4848S040 (480 × 480).

## Configuración

1. Grabar el firmware HA Panel ESP y añadir la pantalla en Home Assistant (ESPHome).
2. Dispositivo ESPHome › **Configurar** › activar **Permitir que el dispositivo realice acciones de Home Assistant** (necesario para los toques).
3. Barra lateral **HA Panel** › **Pantallas ESP** › elegir **Panel** y **Vista** (*Todas las vistas* = cada vista se convierte en páginas para deslizar).

## Qué se transfiere

| Panel | En la pantalla |
|---|---|
| Tarjetas de mosaico, entidad, botón, luz, sensor … y tarjetas personalizadas con `entity` | un mosaico |
| Tarjetas de entidades y glance | un mosaico por fila, el título como encabezado |
| Tarjeta de encabezado | encabezado a todo el ancho |
| Cuadrícula, pila vertical/horizontal, condicional | sus tarjetas |
| Todo lo demás (markdown, gráficos, imágenes …) | aparece en **No transferido** |

Las luces e interruptores se conmutan con un toque; las luces regulables tienen un deslizador (dos columnas). Escenas y scripts se ejecutan con un toque. Las demás entidades muestran su estado. Los cambios en el panel llegan solos a la pantalla.

## Ajustar solo para la pantalla ESP

En **Ajustar mosaicos**, por entidad: **ancho**, **nombre** u **ocultar**. El panel en sí no cambia. Los mosaicos ocultos aparecen en **Ocultos** (**Mostrar de nuevo**). Tocar un mosaico en la **Vista previa** lleva a su fila.
