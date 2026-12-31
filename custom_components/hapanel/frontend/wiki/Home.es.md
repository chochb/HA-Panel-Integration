# Wiki de HA Panel

HA Panel muestra tus paneles de Home Assistant **de forma nativa** en cualquier dispositivo Android, tableta o panel de pared: rápido y sin navegador.

| ![Tu panel, dibujado de forma nativa](../images/screens/hero-xl.jpg) | ![Tu tema, claro u oscuro](../images/screens/themes.jpg) | ![Actividades en directo e insignias en vivo](../images/screens/live-activities.jpg) | ![Pop-ups y diálogos de más información](../images/screens/popups.jpg) | ![Salvapantallas: reloj, fotos, el tiempo tras el cristal](../images/screens/screensaver.jpg) | ![M3 Cards y tarjetas personalizadas populares](../images/screens/m3-overview-light.jpg) | ![Todos los ajustes en Home Assistant](../images/screens/sidebar-overview.jpg) | ![Ajustes en la pantalla, incluso sin HA](../images/screens/settings-display.jpg) |
|---|---|---|---|---|---|---|---|

| Quiero … | Página |
|---|---|
| configurar una pantalla | [Instalación](Installation.md) |
| configurar las funciones grandes paso a paso | [Asistentes de configuración](Setup-Wizards.md) |
| controlar cuándo la pantalla está encendida, atenuada o apagada | [Control de pantalla](Screen.md) |
| mostrar reloj, fotos o el tiempo en reposo | [Salvapantallas](Screensaver.md) |
| enviar notificaciones y actividades en directo | [Notificaciones](Notifications.md) |
| crear notificaciones sin YAML | [Notificaciones › Blueprint](Notifications.md#blueprint) |
| mostrar cosas solo si hay alguien en la habitación | [Presencia](Presence.md) |
| cambiar varios ajustes a la vez (No molestar, Dormir …) | [Modos](Modes.es.md) |
| cambiar zoom, barra de título, vista de inicio o deslizamientos | [Ajustes de la pantalla](Display-Settings.md) |
| usar Resumen, Áreas, simon42 o Grafit | [Paneles automáticos](Automatic-Dashboards.md) |
| comprobar si mis tarjetas son compatibles | [Tarjetas compatibles](Cards.md) · [M3 Cards](M3-Cards.md) · [HOMEii Music Flow](HOMEii-Music-Flow.md) |
| que la pantalla regule la calefacción | [Termostato](Thermostat.md) |
| usar voz, proxy Bluetooth o cámara | [Funciones](Features.md) |
| cuidar la batería de una tableta | [Automatización de batería](Battery-Automation.md) |
| usar un Sonoff NSPanel Pro | [NSPanel Pro](NSPanel-Pro.md) |
| usar una pantalla táctil ESP32 (experimental) | [Pantallas ESP](ESP-Displays.md) |
| probar primero las versiones nuevas | [Canal beta](Beta-Channel.md) |
| volver a la app original o desinstalar | [App original y desinstalación](Stargate-and-Uninstall.md) |
| resolver un problema | [Solución de problemas](Troubleshooting.md) |
| informar de un problema | [Informar de un problema](Reporting-Issues.md) |
| aportar soporte para una tarjeta | [Contribuir tarjetas](Contributing-Cards.md) |
| entender qué se protege y cómo | [Seguridad](Security.md) |

> [!TIP]
> En Home Assistant, el icono de libro en la cabecera de la página **HA Panel** abre esta wiki en tu idioma.

<details>
<summary>Dispositivos compatibles</summary>

- **Shelly Wall Display** X2, X2i, XL (en uso diario), X1i, X1 (informes de usuarios; la X1 no tiene sensor de proximidad)
- **Sonoff NSPanel Pro** 86/120 Gen1 y 86 Gen2 (ver [NSPanel Pro](NSPanel-Pro.md))
- **Tabletas Android** desde Android 7.0 (p. ej. Teclast T65) y otros paneles de pared Android
  ([infórmanos](https://github.com/chochb/HA-Panel-Integration/issues/new))

</details>

<details>
<summary>Arquitectura</summary>

- La **app Android** ([chochb/HA-Panel](https://github.com/chochb/HA-Panel)) dibuja Lovelace de forma nativa.
- La **integración de Home Assistant** ([chochb/HA-Panel-Integration](https://github.com/chochb/HA-Panel-Integration))
  instala, configura y conecta la app.
- README: [English](https://github.com/chochb/HA-Panel-Integration/blob/main/README.md) ·
  [Deutsch](https://github.com/chochb/HA-Panel-Integration/blob/main/README.de.md)
- Registro de cambios: [app](https://github.com/chochb/HA-Panel/blob/main/CHANGELOG.md) ·
  [integración](https://github.com/chochb/HA-Panel-Integration/blob/main/CHANGELOG.md)

</details>
