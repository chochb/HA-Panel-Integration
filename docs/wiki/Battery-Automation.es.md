# Automatización de batería (tabletas)

Mantiene la batería de una tableta entre **20 % y 80 %**, para que no envejezca por estar siempre cargando.

![Rango de batería](../images/wiki/battery-range.svg)

## Configuración

1. Abre **HA Panel** en la barra lateral, elige la tableta, sección **Funciones › Automatización de batería**, y actívala.
2. Ajusta los límites si quieres (carga activada en ≤ 20 %, desactivada en ≥ 80 %).
3. Elige **Controlar la carga mediante**: *Automático*, *Dispositivo* o *Enchufe*.
4. Con *Enchufe*: elige el enchufe donde está conectado el cargador.

> [!NOTE]
> La tarjeta solo aparece en pantallas que informan de una batería. Las pantallas Shelly no tienen.

## Casos típicos

| Si … | entonces … |
|---|---|
| la tableta tiene root | *Dispositivo*: HA Panel detiene la carga de Android, sin hardware extra |
| no tiene root | *Enchufe*: HA conmuta un enchufe inteligente |
| la batería baja del 10 % (Dispositivo) | la app activa la carga, incluso sin Home Assistant |
| la pantalla está desconectada 10 min (Enchufe) | se enciende el enchufe (¿batería vacía?) |
| desactivas la automatización | la carga se vuelve a activar |

<details>
<summary>Control por el dispositivo: requisitos</summary>

Android **no tiene API pública** para detener la carga. HA Panel usa un interruptor de carga del kernel en
`/sys/class/power_supply` (p. ej. `battery/charging_enabled`, `battery/input_suspend`, `battery/store_mode`), como
*Advanced Charging Controller*. Escribirlo requiere **root** en casi todos los dispositivos (se pide por `su`). Sin root
la tarjeta muestra *no (sin root)*: usa un enchufe o el límite de carga del fabricante (p. ej. Samsung *Proteger
batería* 85 %, Pixel *Optimización de carga* 80 %).

</details>

<details>
<summary>Opciones y entidades</summary>

| Opción | Cómo |
|---|---|
| **Automático** (por defecto) | dispositivo si se puede, si no el enchufe |
| **Dispositivo** | la carga de Android se detiene y se reanuda |
| **Enchufe** | `switch`, `input_boolean`, `light` o `fan` |

Entidades para tus automatizaciones: `sensor.<display>_battery`, `binary_sensor.<display>_charging`.
Desde la app 2.47 / integración 2.4.0.

</details>
