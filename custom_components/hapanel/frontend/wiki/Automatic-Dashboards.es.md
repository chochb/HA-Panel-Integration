# Paneles automáticos

Los paneles que se construyen solos (el **Resumen** de HA, Áreas, simon42, Grafit y otras estrategias) también funcionan en la pantalla, sin navegador.

![Cómo se generan los paneles automáticos](../images/wiki/strategy-flow.svg)

## Configuración

1. Instala el panel de estrategia como siempre en Home Assistant (p. ej. simon42 desde HACS).
2. Abre **HA Panel** › pantalla › **Panel y apariencia** › tarjeta **Panel de control** y elígelo. El **Resumen** está en la lista.
3. Listo. La integración calcula las vistas y las envía a la pantalla.

> [!TIP]
> Las subpáginas enlazadas desde la vista actual se preparan antes y se abren al instante. Ajuste en *Panel y apariencia › Rendimiento*.

## Casos típicos

| Si … | entonces … |
|---|---|
| añades un dispositivo, área o entidad | el panel se recalcula en segundo plano |
| nada ha cambiado de verdad | la pantalla no recarga |
| tocas un mosaico de área o de resumen | la página se abre temporalmente; desliza a la derecha o toca atrás |
| una estrategia no puede ejecutarse | su error aparece en la pantalla y en el registro de HA (`custom_components.hapanel.strategy`) |
| una tarjeta de estrategia tiene opciones que la app no dibuja | aparece como problema, sin reparación (los paneles automáticos no se pueden editar) |

<details>
<summary>Compatibilidad</summary>

| Panel | Estrategia | Estado | Notas |
|---|---|---|---|
| Resumen (página de inicio HA 2026.x) | `home` | ✅ | también el panel `lovelace` por defecto sin configuración propia |
| Áreas | `areas` | ✅ | |
| Mapa | `map` | ✅ | |
| Entidades sin usar / estados originales | `original-states` | ✅ | |
| [simon42 Dashboard Strategy](https://github.com/TheRealSimon42/simon42-dashboard-strategy) | `custom:simon42-dashboard` | ✅ | tarjetas de resumen, luces, persianas y clima nativas |
| [Grafit](https://github.com/dnlbbrg/grafit-cards) | `custom:grafit` | ✅ | tarjetas de sala, glance, casa, columnas, multimedia y botones nativas con actualización en directo; ordenar botones, hojas y modo pared no disponibles |
| Secciones automáticas | `common-controls`, `device`, `entities` | ✅ | estrategias de sección y de vista en paneles normales |
| Otras estrategias propias | `custom:…` | 🟡 normalmente | funciona si se carga como recurso de script clásico; los módulos ES aún no |

Por favor [informa](https://github.com/chochb/HA-Panel-Integration/issues/new) de estrategias que no funcionen.

</details>

<details>
<summary>Cómo funciona</summary>

- La integración ejecuta el **propio código de estrategia** del panel en un motor JavaScript integrado
  ([QuickJS](https://pypi.org/project/quickjs-ng/), o V8 mediante [mini-racer](https://pypi.org/project/mini-racer/) en
  sistemas glibc) con los permisos del usuario HA de la pantalla. Nada se reconstruye ni se adivina: el resultado es el
  mismo que en el navegador.
- El resultado se guarda en caché y se recalcula tras cambios en registros o paneles y cada 15 minutos.
- Las tarjetas propias de una estrategia se dibujan de forma nativa cuando HA Panel las conoce; entidades, mosaicos,
  títulos y textos salen del código de la tarjeta y la app aplica los estados en directo.
- Las tarjetas Grafit colocadas a mano en un panel normal (habitación, inicio, glance, multimedia, tecla, cámaras) se
  calculan igual (integración 3.1.3b2 y app 3.3.4b3 o posteriores); el resto del panel queda como está guardado.
- Páginas precargadas: *Automático* (2, 4 o 6 según la memoria) o 0–16. Una página cuesta unos 5 MB; la precarga se
  detiene al 60 % de memoria de la app.

</details>

<details>
<summary>Requisitos</summary>

- Integración 2.0 / app 2.35 o posterior.
- `quickjs-ng` y `mini-racer` son dependencias de la integración; Home Assistant las instala (x86-64, ARM64). No se
  descarga nada en ejecución. El primer cálculo de un panel grande tarda unos segundos; los siguientes salen de la caché.

</details>
