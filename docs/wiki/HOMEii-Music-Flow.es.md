# HOMEii Music Flow

HA Panel dibuja la tarjeta [HOMEii Music Flow](https://github.com/r11a/homeii-music-flow) (`custom:homeii-music-flow`, `custom:homeii-music-mobile`) de forma nativa, sin WebView. Igual que el original, habla con Music Assistant a través del **HOMEii Flow Engine**.

## Configuración

1. Instala la tarjeta y la integración **HOMEii Flow Engine** en Home Assistant como siempre (HACS/Marketplace). El panel necesita el motor.
2. Añade la tarjeta al panel en el editor de HA.
3. Asigna el panel al display. Listo.

## Qué funciona de forma nativa

| Área | Nativo |
|---|---|
| Reproductor | carátula, título, progreso, anterior/reproducir/siguiente, volumen, silencio, botones ± (`mobile_volume_step_buttons`) |
| Abanico de acciones | aleatorio, repetir, favorito, cola, reproductores, grupo, transferir |
| Cola | reproducir, reproducir a continuación, subir/bajar, quitar, vaciar |
| Reproductores | elegir reproductor, volumen, silencio, mover la cola aquí, unirse/salir/disolver grupos |
| Biblioteca | listas, artistas, álbumes, canciones, radio, podcasts, filtro de favoritos (`mobile_library_tabs`); abrir álbum, lista, artista |
| Búsqueda | resultados agrupados por tipo |
| Cada elemento | reproducir ahora, a continuación, añadir a la cola, reemplazar la cola, iniciar radio, favorito |

## (Todavía) no nativo

Si uno de estos extras está **activado** en la tarjeta, el display muestra un aviso *parcialmente compatible* en **Ajustes › Reparaciones**. Cada aviso se puede ignorar por separado.

| Opción | Extra |
|---|---|
| `screensaver_enabled` | salvapantallas propio de la tarjeta (usa el [salvapantallas de HA Panel](Screensaver.es.md)) |
| `lrclib_lyrics_enabled` | letras |
| `ambient_light_enabled` | luz ambiental según la carátula |
| `voice_assistant_enabled` | asistente de voz y dictado en la tarjeta |
| `radio_shortcuts_enabled` | accesos rápidos de radio (usa la pestaña radio de la biblioteca) |
| `mobile_studio_shortcut` | acceso directo al estudio (editor de la tarjeta) |
| `show_theme_toggle` | interruptor claro/oscuro (el tema sigue a HA Panel) |
| `volume_wheel` | rueda de volumen (se muestra un control deslizante) |
| `power_button_enabled`, `aux_button_2…4_enabled` | botón de encendido y botones adicionales |
| `hotel_mode`, `night_mode` | modo hotel, modo noche |
| `mobile_home_shortcut`, `mobile_show_up_next`, `mobile_cover_flow` | acceso directo a inicio, vista previa «a continuación», cover flow |
| `mobile_quick_actions` | acciones rápidas distintas de *like* y *queue* (temporizador, letras, queue flow, radio, historial) |

No previsto: anuncios (TTS) y Sendspin (navegador como reproductor). Todas las demás opciones del original funcionan o no tienen efecto en un display de pared; la lista completa está en [Tarjetas compatibles](Cards.es.md).

<details>
<summary>Créditos</summary>

Diseño, opciones y motor de la tarjeta: [r11a/homeii-music-flow](https://github.com/r11a/homeii-music-flow). HA Panel solo la redibuja de forma nativa; informa de los problemas propios del display a HA Panel, no a HOMEii.

</details>
