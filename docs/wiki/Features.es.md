# Funciones

Lo que la pantalla aporta además del panel: hardware, asistente de voz, proxy Bluetooth y cámara.

## Configuración

1. Abre **HA Panel** en la barra lateral, elige la pantalla, sección **Hardware**.
2. Desactiva lo que no necesites; sus entidades desaparecen.

<!-- help:hardware -->
<a id="hardware"></a>

## Hardware

El hardware desactivado deja de leerse y sus entidades desaparecen de HA, lo que reduce la carga y el desorden.

Un relé usado por el termostato permanece bloqueado. El proxy Bluetooth reenvía paquetes a HA mediante ESPHome; después, añádelo en los dispositivos descubiertos.

Cámara (movimiento): la cámara frontal detecta movimiento en la propia pantalla, sin guardar ni enviar imágenes. HA solo recibe movimiento sí/no; despierta como la proximidad.

Las filas que aparecen dependen del dispositivo: las pantallas Shelly tienen relés, entrada y sensores (la X1 sin proximidad; la X2 tiene un relé, desde la app 3.4 solo aparece el relé 1); NSPanel Pro Gen1 solo luz y proximidad, Gen2 además 2 relés; las tabletas luz, proximidad y cámara.

**Corrección de temperatura** (en Sensores, desde la integración 3.1.1b6 y la app 3.3.2b7): la pantalla se calienta sola (electrónica, retroiluminación), por eso el sensor integrado suele medir demasiado caliente, en el X2 unos 3 a 4 °C. Introduce la diferencia con un termómetro de referencia, p. ej. −3,5 °C (−10 a +10 °C, pasos de 0,1). La pantalla la aplica ella misma: el sensor de temperatura en HA, la pantalla y un termostato con el sensor de la pantalla ven el mismo valor, también sin HA. Como entidad en el dispositivo mediante el icono del ojo.

**LED de los botones** (Wall Display XL, desde la integración 3.2.0 y la app 3.4): cada uno de los cuatro botones tiene un LED, de arriba abajo *LED del botón 1* … *LED del botón 4*, como interruptores en HA. Úsalos p. ej. para mostrar que una luz o la alarma está encendida.

<!-- /help:hardware -->

<!-- help:voice -->
<a id="voice"></a>

## Asistente de voz

La pantalla escucha localmente la palabra de activación y luego envía la voz a Assist de HA (Ajustes › Asistentes de voz). La entidad Asistente de la pantalla selecciona qué asistente responde.

**Configurar en Home Assistant**: justo después de activarlo se abre la configuración de Home Assistant para satélites de voz (probar la palabra de activación, elegir asistente y voz), igual que *Configurar asistente de voz* en la página del dispositivo. Más tarde con **Configurar …** en la tarjeta. Si el diálogo aún no está cargado, se abre la página del dispositivo.

Una sensibilidad mayor detecta voz más baja o más lejana, pero puede activarse por error con más frecuencia.

**Sonido**: un tono breve al detectar la palabra de activación (varios tonos o ninguno) con su propio volumen; **Escuchar** lo reproduce en la pantalla.

**Indicación visual** (opcional, desactivada por defecto): **Borde luminoso**, **Burbuja** o **Ambos**, en el color que elijas. Muestra escucha, procesamiento, respuesta y error, también sobre el salvapantallas.

**En pausa**: no escucha la palabra de activación, sin sonido ni borde luminoso, sin apagar el asistente de voz. Satélite, asistentes y dispositivo ESPHome se mantienen, al reanudar no se inicia ninguna configuración; avisos y temporizadores siguen. Pensado para modos como *Do not disturb* (ver [Modos](Modes.es.md)). Como entidad: interruptor *Voz en pausa* (icono del ojo).

Segunda palabra de activación: elige otra palabra en **Segunda palabra de activación**. Tiene su propia sensibilidad, sonido, volumen y color, y la entidad **Asistente 2** selecciona su asistente (como Voice PE). Ambas palabras están activas a la vez; las preguntas de seguimiento se quedan con la palabra que inició la conversación.

Respuestas rápidas: si el asistente transmite su respuesta en streaming (agente de conversación LLM con un motor TTS compatible con streaming, p. ej. Home Assistant Cloud o Piper), la pantalla empieza a hablar tras la primera frase en lugar de esperar la respuesta completa. Los demás asistentes funcionan como antes.

Palabra de activación propia: en **Palabra de activación propia** introduce la dirección de un modelo microWakeWord v2, el mismo formato que usa ESPHome: el manifiesto (.json) con el modelo .tflite al lado. Coloca ambos archivos p. ej. en `/config/www/wakewords/` e introduce `/local/wakewords/hey_aether.json` (también vale una dirección http(s) completa). La pantalla descarga y comprueba el modelo una vez; después aparece con el nombre del manifiesto como palabra 1 o 2. Si no se puede cargar, la pantalla escucha la palabra integrada (*Okay Nabu*, palabra 2 desactivada) y Home Assistant muestra una reparación con el motivo. Requiere la app 3.3.9 o posterior. Con la voz a través de ESPHome (ver *A través de ESPHome* más abajo), las palabras de activación propias vienen en su lugar de `/config/custom_wake_words/`; HA Panel copia allí la existente al cambiar.

**Micrófono** (desde la integración 3.2.1b1, cualquier versión de la app): si muchos comandos terminan en *«No se reconoció texto»*, el micrófono de la pantalla es demasiado bajo para el reconocimiento de voz. En **Micrófono** Home Assistant procesa el audio antes del reconocimiento, con los mismos ajustes que los satélites de voz ESPHome: **Ganancia automática** (0–31 dB, realza la voz baja), **Supresión de ruido** (desactivada a máxima, filtra ventiladores o zumbidos) y **Volumen del micrófono** (Estándar, ×2 hasta ×10; en la entidad como factor 1–10). Si la voz es simplemente demasiado baja, sube primero el volumen del micrófono (p. ej. ×2 a ×4; esto lo resolvió en Int#64); demasiado satura el audio. La ganancia automática y la supresión de ruido pueden ayudar además. Los tres están desactivados por defecto y valen para ambas palabras de activación. También están disponibles como entidades de la pantalla (icono de ojo).

**Vía ESPHome** (desde la integración 3.2.2 y la app 3.4.2): con el asistente de voz activado, la pantalla también es un dispositivo ESPHome (el mismo del proxy Bluetooth, vinculado al dispositivo HA Panel por su MAC). En cuanto Home Assistant lo añade en *Ajustes › Dispositivos y servicios › ESPHome*, la voz va por la vía estándar de ESPHome, como en Voice PE: el dispositivo ESPHome recibe el satélite, **Palabra de activación** 1 y 2, **Asistente** 1 y 2, la detección de fin de habla y la lista de temporizadores. Las palabras propias vienen entonces de `/config/custom_wake_words/` (manifiesto .json y .tflite con el mismo nombre, leídos al iniciar Home Assistant) y se eligen como las integradas. HA Panel cambia solo: su satélite y sus entidades de asistente desaparecen y sus ID de entidad pasan a las entidades ESPHome (las automatizaciones siguen funcionando), se adoptan asistentes y palabras, el área pasa al dispositivo ESPHome si no tiene, y una palabra propia de `/config/www` se copia a `/config/custom_wake_words/` (una reparación pide un reinicio). Las demás entidades ESPHome (palabras de activación, detección de fin de habla, proxy Bluetooth, lista de temporizadores) reciben el mismo comienzo de ID de entidad que las entidades de HA Panel, y se conservan las palabras de activación ajustadas en HA Panel. Tono, indicación y micrófono siguen en esta tarjeta; **Abrir dispositivo ESPHome** lleva al resto. El dispositivo ESPHome tiene además el interruptor **Bluetooth proxy** y la tarjeta **Configurar** de Home Assistant; **Configurar** en la información del dispositivo (también en el de HA Panel) abre esta barra lateral con la pantalla. Para volver, desactiva la entrada ESPHome: HA Panel recupera el satélite y los asistentes con los ID de entidad anteriores. Hazlo antes de instalar una integración anterior a 3.2.2.

**Verificación de la palabra de activación** (desde la app 3.4.5 y Home Assistant 2026.12, solo con voz vía ESPHome): cuando Home Assistant comprueba la palabra de activación una segunda vez (Ajustes › Sistema › Labs › *Next-generation voice*; HA instala para ello la app *Voice Support*), la pantalla envía también los últimos 1,5 s de audio. El sonido y el brillo solo aparecen cuando HA ha aceptado la palabra (normalmente tras unos 0,4 s); si HA la rechaza, la pantalla sigue escuchando en silencio. HA solo verifica si todas las palabras de activación elegidas tienen verificador (por ahora *Okay Nabu*, *Hey Jarvis* y *Hey Mycroft*, no las palabras propias); si no, todo sigue como antes. Con la app 3.4.5, Home Assistant podía mantener el estado anterior tras cambiar una palabra de activación (aún sin verificación, o **Palabra de activación 2** en "ninguna"); desde la app 3.4.6 el cambio se aplica al momento. Gracias a @slawekwawrzyniak-glitch ([#85](https://github.com/chochb/HA-Panel/pull/85)).

**Temporizadores por voz** (desde la integración 3.2.0 y la app 3.4): di p. ej. *«Pon un temporizador de 10 minutos»*. Los temporizadores en marcha aparecen como actividades en vivo (desde la app 3.4.6), como las del servicio de notificaciones: barra bajo la cabecera o insignia en vivo según el ajuste de la pantalla (también en el salvapantallas), con nombre, cuenta atrás y progreso; al deslizarla se pliega, el temporizador sigue. Cuando termina un temporizador, la integración muestra una notificación en vivo en esa pantalla (sin botones; tocarla o deslizarla la confirma en todas las pantallas); opcionalmente el borde de la pantalla parpadea en naranja. Al tocar un temporizador en marcha aparecen *+5 min*, *Tiempo restante …*, *Pausa*/*Reanudar* y *Detener* (app 3.4.6, integración 3.2.7); el sonido final se ajusta por pantalla (apagado, sonido del sistema, alarma, tonos de la palabra de activación). Más: [Notificaciones › Temporizadores por voz](Notifications.md#voice-timers).

<!-- /help:voice -->
