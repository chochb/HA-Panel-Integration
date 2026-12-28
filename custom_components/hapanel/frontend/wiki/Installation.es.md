# Instalación

Instala la integración una vez; después cada pantalla se configura con un asistente en Home Assistant.

![Asistente de configuración](../images/wiki/install-wizard.svg)

## Configuración

1. Ajustes › **Marketplace** (HA 2026.11+) o **HACS** › añade el repositorio `https://github.com/chochb/HA-Panel-Integration`, instala **HA Panel** y reinicia Home Assistant.
2. Ajustes › Dispositivos y servicios › **Añadir integración** › *HA Panel*. Aparece la página **HA Panel** en la barra lateral.
3. Activa una vez **adb por Wi-Fi** en la pantalla (ver abajo).
4. La pantalla aparece en Ajustes › Dispositivos y servicios › **Descubiertos**. Pulsa **Añadir** (o *Añadir dispositivo* › dirección IP).
5. Sigue el asistente: qué sustituye HA Panel → adb → panel → funciones → entidades Shelly → autodiagnóstico.

> [!TIP]
> Las Shelly Wall Display que ya están en la integración Shelly se descubren solas. Elige **Adoptar** en el asistente y tus automatizaciones siguen con los mismos ID de entidad.

## Casos típicos

| Si … | entonces … |
|---|---|
| es una Shelly Wall Display de la integración Shelly | aparece en *Descubiertos* |
| es un NSPanel Pro o una tableta | *Añadir dispositivo* › dirección IP, o instala la app tú mismo |
| instalaste la app e introdujiste la dirección de HA | la pantalla espera aprobación en *Descubiertos* |
| el puerto 5555 no responde | el asistente muestra la guía adb de ese modelo |
| la pantalla pregunta «¿Permitir depuración USB?» | marca **Permitir siempre desde este ordenador** y pulsa **Permitir** |
| el autodiagnóstico muestra puntos rojos | corrígelos y pulsa **Comprobar de nuevo** (también luego en *Sistema › Diagnóstico*) |

<details>
<summary>Requisitos</summary>

- Home Assistant 2025.1 o posterior (Marketplace desde 2026.11, antes HACS)
- Cualquier dispositivo Android con Android 7.0 o posterior en la misma red, p. ej. una tableta o un panel de pared.
  Soporte de hardware adicional para Shelly Wall Display (X1, X1i, X2, X2i, XL) y Sonoff NSPanel Pro (Gen1, Gen2)
- adb por Wi-Fi activado una vez; en algunos dispositivos hace falta un ordenador con `adb` y un cable USB

</details>

<details>
<summary>adb en una Shelly Wall Display</summary>

1. Pantalla: **Ajustes › General › Acerca del dispositivo**. Toca las filas **Versión de firmware** (F) y **Revisión de hardware** (H):
   - desde el firmware 2.8.4, todos los modelos (también 2.8.7): `H F H H F F F F`, como máximo 2 s entre toques. Si el modo de depuración ya está activo, la misma secuencia lo vuelve a desactivar.
   - firmware hasta 2.8.3: `F H F F H F H H`
2. Se abren las **Developer Options** de Shelly (solo en inglés); después también en **Ajustes › Developer Options**. Toca **Open Android settings** › **Opciones para desarrolladores** › **Depuración por USB** activada.
3. Desde el firmware 2.8.5: activa **Enable ADB** en las Developer Options de Shelly (adb por Wi-Fi, puerto 5555). Firmware anterior: conecta un ordenador por USB, ejecuta
   `adb devices` (confirma en la pantalla) y `adb tcpip 5555`, desconecta. El puerto 5555 sigue abierto tras reiniciar.
   Textos como en el firmware 2.8.7; los menús de Shelly siguen el idioma de la pantalla, las Developer Options de Shelly están siempre en inglés.

**Firmware 2.8.6:** se informó de que la secuencia de toques no abría las opciones de desarrollador ([ShellyElevate #125](https://github.com/RapierXbox/ShellyElevate/issues/125)). En 2.8.7 el desbloqueo es igual que en 2.8.5: actualiza a 2.8.7 y toca la secuencia de arriba.

</details>

<details>
<summary>Firmware 2.8.6, 2.8.7 y adb</summary>

- Desde el firmware 2.8.4 hasta 2.8.7 el desbloqueo de arriba funciona en todos los modelos; 2.8.7 tiene la misma secuencia que 2.8.5.
- Para **2.8.6** se informó de una secuencia que no funciona. En 2.8.6: actualiza a 2.8.7.
- adb siguió activo en actualizaciones hasta 2.8.5 (aún sin confirmar para las posteriores). El asistente lee el firmware y solo avisa en 2.8.6; mientras
  HA Panel no esté instalado, un aviso de reparación advierte cuando la integración Shelly ofrece 2.8.6.

</details>

<details>
<summary>adb en un NSPanel Pro, tableta u otro panel</summary>

- **NSPanel Pro:** ver [NSPanel Pro](NSPanel-Pro.md). Acepta adb sin preguntar.
- **Tabletas:** Ajustes de Android › Acerca de › toca 7 veces **Número de compilación** › Opciones de desarrollador › **Depuración USB** activada.
  Android 11+: **Depuración inalámbrica** activada; más antiguo: una vez por USB, `adb devices`, confirmar, `adb tcpip 5555`.
  Algunos paneles ya traen adb en el puerto 5555.
- **Sin adb:** instala `hapanel.apk` tú mismo e introduce la dirección de Home Assistant en la app. La pantalla espera
  entonces aprobación en *Descubiertos*. Las actualizaciones y el mantenimiento remoto siguen necesitando adb.

</details>

<details>
<summary>Qué hace el asistente, paso a paso</summary>

1. **Tarjeta del modelo:** qué sustituye HA Panel en este modelo, qué se queda, cómo volver.
2. **adb:** comprueba el puerto 5555 y conecta con la clave adb propia de la integración (confirmar en la pantalla, hasta 60 s).
3. **Panel:** propuesta = nombre del área de la pantalla.
4. **Instalación:** la app pasa a ser la pantalla de inicio; se crean usuario HA, token y clave (sin aprobación extra).
5. **Funciones:** ajustes de fábrica según el tipo de modelo (acercamiento, salvapantallas, automatización de batería,
   termostato local). Todo se puede cambiar después en la barra lateral.
6. **Entidades Shelly** (solo Shelly): **Adoptar** (recomendado: las entidades de HA Panel reciben los ID anteriores,
   las de Shelly `_shelly`, la entrada Shelly se desactiva), **En paralelo** o **Solo desactivar**.
7. **Autodiagnóstico:** conexión, versión de la app, acceso, adb, pantalla de inicio, panel, pantalla, reloj,
   temperatura, relés y presencia. Los puntos rojos dicen qué hacer.

El tipo de dispositivo decide qué se ofrece: relés, botones y Stargate en Shelly, suspensión de Android desactivada y
derecho de bloqueo en el NSPanel Pro, batería y cámara en tabletas.

</details>

<details>
<summary>La página HA Panel en la barra lateral</summary>

Elige la pantalla arriba. A la izquierda está la lista de secciones en los grupos *Visualización*, *Funciones* y *Dispositivo*, cada una con un estado breve; a la derecha, la sección elegida. En el móvil aparece primero la lista y luego la sección con una flecha atrás. Los ajustes bloqueados muestran el motivo y llevan a la causa con *Cambiar*; el *Resumen* los reúne en *Avisos*; el número junto a *Resumen* los cuenta. *Ignorar* deja de contar un aviso aceptado a propósito (el ajuste no cambia), *Mostrar de nuevo* recupera los avisos ignorados. Cada sección es una columna de tarjetas (p. ej. *Tiempos*, *Despertar*); solo los grupos grandes se abren como subpágina desde una lista, y la línea de ruta de arriba lleva de vuelta. El campo de búsqueda de la cabecera (en el móvil, sobre la lista de secciones) encuentra cada ajuste con su sección. En escritorio y tableta las pantallas son pestañas en la cabecera; lo que ya no cabe pasa, desde la derecha, al menú *Más*. El orden se cambia arrastrando una pestaña (con el ratón, o pulsación larga en la tableta) o con las flechas de *Cambiar orden …* en *Más*. En el móvil la pantalla se elige con la píldora de la cabecera; las flechas de esa lista cambian el orden. Conexión, versiones y hallazgos están en la tarjeta de estado del *Resumen*. El título de la página lleva la ayuda, la elección del modo y, a la derecha, el icono ↺ para restablecer; el interruptor principal es la primera fila de la primera tarjeta. Antes de un cambio que deja otra cosa sin efecto, la página pide confirmación. La sección *Modos* muestra todos los modos. Una sección se puede
enlazar directamente, p. ej. `/hapanel#screen`. Las pastillas de estado muestran conexión, versiones y carga. *?* explica
la página; el icono de libro abre esta wiki; el icono de información de una tarjeta abre la ayuda detallada. ↺ en el título abre una ventana donde eliges las tarjetas del área que quieres restablecer. El icono de copiar en la cabecera de cada sección (también en mosaicos y subpáginas; la primera sección de un área se llama *General*) copia ajustes a otras pantallas (en la ventana, primero los ajustes y luego las pantallas de destino): lo que cambiaste en esa sección durante esta sesión aparece preseleccionado y se puede quitar; el resto de ajustes de la sección se puede añadir. Antes de copiar se comprueba cada pantalla: lo que rompería algo (nada despierta la pantalla, vista de otro panel) nunca se copia; lo que no tendría efecto o es de la habitación aparece con casilla. *Deshacer* restaura el estado anterior durante 10 minutos. Tras un cambio manual, una barra ofrece aplicarlo a pantallas con el mismo valor (pantallas como píldoras, toca para quitar o añadir); *Sistema › Vista › Ofrecer aplicar en otras* lo desactiva.

</details>

<details>
<summary>Origen de la app y actualizaciones</summary>

Integración › **Configurar** › **Origen de actualizaciones de la app**:

```
https://github.com/chochb/HA-Panel/releases/latest/download
```

Cada 15 minutos la integración lee `hapanel.json` (versión, SHA-256, notas) y descarga `hapanel.apk` si es nueva. La
versión anterior se conserva (`hapanel-prev.apk`) para volver atrás. Los APK por arquitectura (`abis`) se usan cuando
encajan. Deja el campo vacío para poner tú mismo `hapanel.apk` y `hapanel.json` en `/config/hapanel/`.

Las nuevas versiones de la app aparecen como `update.<display>_app`; instalar conserva acceso, clave y ajustes. Las
actualizaciones de la integración llegan por el Marketplace (o HACS). Ver también [Canal beta](Beta-Channel.md).

</details>
