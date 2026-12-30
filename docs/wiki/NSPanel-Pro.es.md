# Sonoff NSPanel Pro

HA Panel funciona en el NSPanel Pro 86 y 120 (Gen1) y en el 86 Gen2. eWeLink sigue en segundo plano para Zigbee y Matter.

## Configuración

1. **Activa adb en el panel:**
   - Gen1: app eWeLink › ajustes del panel › toca 8 veces el **ID del dispositivo** (modo desarrollador) › activa ADB.
   - Gen2 / firmware reciente: en el panel *Ajustes › Acerca de*, toca la información del dispositivo hasta que aparezca **Enable ADB**.
2. Home Assistant: Ajustes › Dispositivos y servicios › HA Panel › **Añadir dispositivo** › dirección IP del panel.
3. Sigue el asistente (panel, funciones, autodiagnóstico). La app pasa a ser la pantalla de inicio.

> [!WARNING]
> El firmware original acepta adb **sin confirmación**. Mantén el panel en una red de confianza. En Gen1, según Sonoff,
> activar adb termina el soporte de garantía y las actualizaciones de firmware.

## Casos típicos

| Si … | entonces … |
|---|---|
| se despierta solo demasiado a menudo | sube el **Umbral de proximidad** (entidad numérica, 20 por defecto, 5–500) |
| no se despierta cuando te acercas | baja el **Umbral de proximidad** |
| quieres volver a eWeLink | *Sistema › Mantenimiento remoto* › **Cambiar a eWeLink** |
| eWeLink/MQTT debe quedarse con los relés del Gen2 | desmarca los relés en *Hardware* |
| informas de un problema | página del dispositivo › ⋮ › **Descargar diagnósticos** y adjunta el archivo |

## En detalle

<details>
<summary>Modelos</summary>

| Modelo | Estado |
|---|---|
| NSPanel Pro 86 (Gen1, 480×480, Android 8.1) | ✅ sensor de luz, acercamiento, brillo, pantalla apagada/encendida; sin relés |
| NSPanel Pro 120 (Gen1, 750×1334) | ✅ como el 86; apagado inmediato y despertar al tocar |
| NSPanel Pro 86 Gen2 (RK3326-S, Android 11, 2 relés) | ✅ perfil propio; 2 interruptores de relé **experimentales** (por adb) |

Probado por usuarios con equipos reales ([#15](https://github.com/chochb/HA-Panel/issues/15)).

</details>

<details>
<summary>Qué cambia la integración en el panel</summary>

- Suspensión de pantalla de Android desactivada (un Gen1 ya no se despierta al tocar una vez que Android apagó la pantalla).
- El derecho «bloquear pantalla» (administrador del dispositivo, solo *force-lock*) para que HA Panel apague la pantalla al instante.
  La desinstalación desde la integración lo devuelve primero; a mano: *Ajustes de Android › Seguridad › Administradores del dispositivo*.

</details>

<details>
<summary>Acercamiento e informe de hardware</summary>

- El sensor de acercamiento mide luz reflejada, no distancia. HA Panel aprende el nivel en reposo y cuenta como «cerca»
  cuando el valor sube el **Umbral de proximidad**. Los diagnósticos muestran el nivel en reposo actual.
- El archivo de diagnósticos contiene el informe de hardware: datos de compilación de Android, sensores, nodos de
  retroiluminación/LED/GPIO/entrada y apps de inicio. Sin direcciones IP o MAC, claves ni tokens.

</details>
