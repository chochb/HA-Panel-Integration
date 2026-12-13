# Funciones

Lo que la pantalla aporta además del panel: hardware, asistente de voz, proxy Bluetooth y cámara.

## Configuración

1. Abre **HA Panel** en la barra lateral, elige la pantalla, sección **Funciones**.
2. Desactiva lo que no necesites; sus entidades desaparecen.

<!-- help:hardware -->
<a id="hardware"></a>

## Hardware

El hardware desactivado deja de leerse y sus entidades desaparecen de HA, lo que reduce la carga y el desorden.

Un relé usado por el termostato permanece bloqueado. El proxy Bluetooth reenvía paquetes a HA mediante ESPHome; después, añádelo en los dispositivos descubiertos.

Cámara (movimiento): la cámara frontal detecta movimiento en la propia pantalla, sin guardar ni enviar imágenes. HA solo recibe movimiento sí/no; despierta como la proximidad.

Las filas que aparecen dependen del dispositivo: las pantallas Shelly tienen relés, entrada y sensores; NSPanel Pro Gen1 solo luz y proximidad, Gen2 además 2 relés; las tabletas luz, proximidad y cámara.

<!-- /help:hardware -->

<!-- help:voice -->
<a id="voice"></a>

## Asistente de voz

La pantalla escucha localmente la palabra de activación y luego envía la voz a Assist de HA (Ajustes › Asistentes de voz). La entidad Asistente de la pantalla selecciona qué asistente responde.

Una sensibilidad mayor detecta voz más baja o más lejana, pero puede activarse por error con más frecuencia.

**Sonido**: un tono breve al detectar la palabra de activación (varios tonos o ninguno) con su propio volumen; **Escuchar** lo reproduce en la pantalla.

**Indicación visual** (opcional, desactivada por defecto): **Borde luminoso**, **Burbuja** o **Ambos**, en el color que elijas. Muestra escucha, procesamiento, respuesta y error, también sobre el salvapantallas.

Segunda palabra de activación: elige otra palabra en **Segunda palabra de activación**. Tiene su propia sensibilidad, sonido, volumen y color, y la entidad **Asistente 2** selecciona su asistente (como Voice PE). Ambas palabras están activas a la vez; las preguntas de seguimiento se quedan con la palabra que inició la conversación.

<!-- /help:voice -->
