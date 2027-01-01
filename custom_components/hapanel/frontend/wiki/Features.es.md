# Funciones

Lo que la pantalla aporta además del panel: hardware (relés, sensores, botones), asistente de voz, proxy Bluetooth y cámara.

## Configurar

![Área Hardware en HA Panel](../images/wiki/hardware-setup.es.jpg)

1. **HA Panel** › pantalla › área **Hardware y presencia**, tarjetas *Relés y entradas*, *Sensores y cámara*, *Bluetooth*.
2. **Relés y entradas**: desactivar lo que no está conectado; sus entidades desaparecen.
3. **Sensores y cámara**: luz, proximidad, temperatura (con corrección), cámara en tabletas.
4. **Bluetooth**: proxy Bluetooth; después añadir el dispositivo ESPHome que HA descubre.
5. **Reproductor de música (Sendspin)**: la pantalla se convierte en un reproductor de Music Assistant.

![Área Asistente de voz en HA Panel](../images/wiki/voice-setup.es.jpg)

1. **HA Panel** › pantalla › área **Asistente de voz**.
2. **General**: activarlo; se abre la configuración de Home Assistant (asistente, voz, prueba de la palabra de activación). Elegir la **Palabra de activación** y, opcionalmente, una **Segunda palabra de activación**.
3. **Detección**: sensibilidad y sonido al oír la palabra de activación (**Escuchar** lo reproduce). **Tono tras hablar** (desactivado de fábrica) da un tono corto en la pantalla en cuanto terminas de hablar, para saber que el asistente está trabajando.

## Casos típicos

| Quiero … | Ajuste |
|---|---|
| que la temperatura integrada coincida con mi termómetro | **Corrección de temperatura** en *Sensores*, p. ej. −3,5 °C |
| que la entrada SW conmute el relé 1 | área *Gestos y botones* › entrada › *Alternar entidad* |
| que un LED de un botón del XL muestre la alarma armada | conmutar *LED del botón n* en una automatización |
| que la voz no reaccione de noche | *En pausa*, mejor en el modo *Dormir* |
| respuestas y temporizadores en un altavoz (HomePod, Sonos, Music Assistant) | tarjeta *Salida*: **Altavoz**, luego *Respuestas de voz y avisos*; tarjeta *Temporizador*: *Fin del temporizador en* |
| oír que mi frase ha llegado mientras la respuesta tarda un poco (sobre todo con altavoz) | **Tono tras hablar** (tarjeta *Detección*); siempre sale de la pantalla |
| «no se reconoció texto» demasiado a menudo | **Volumen del micrófono** 2× a 4× (tarjeta *Micrófono*) |
| que las respuestas empiecen antes | un asistente que transmite (LLM + TTS en streaming, p. ej. HA Cloud o Piper) |
| «Pon un temporizador de pasta de 8 minutos» | funciona en cuanto la voz está activa, ver [Temporizadores](Notifications.es.md#timers) |

## En detalle

<!-- help:hardware -->
<details><summary>Hardware</summary>
<a id="hardware"></a>

El hardware desactivado deja de leerse y sus entidades desaparecen de HA: menos carga y menos desorden. Un relé que usa el termostato queda bloqueado. Cada fila muestra para qué se usa la función ahora (p. ej. el sensor de luz controla el brillo, botones asignados).

Las filas dependen del dispositivo: las pantallas Shelly tienen relés, entrada y sensores (X1 sin proximidad, X2 un relé); NSPanel Pro Gen1 luz y proximidad, Gen2 además 2 relés; tabletas luz, proximidad y cámara.

**Corrección de temperatura**: la pantalla se calienta a sí misma, el sensor integrado suele marcar de más (X2 unos 3 a 4 °C). Introducir la diferencia con un termómetro de referencia; HA, la pantalla y el termostato usan el valor corregido.

**Cámara (movimiento)**: la cámara frontal detecta movimiento en la propia pantalla, sin guardar ni enviar imágenes. HA solo recibe movimiento sí/no; despierta como la proximidad.

</details>
<!-- /help:hardware -->

<!-- help:voice -->
<details><summary>Asistente de voz</summary>
<a id="voice"></a>

La pantalla escucha localmente la palabra de activación y luego envía la voz a HA Assist (Ajustes › Asistentes de voz). La entidad *Asistente* de la pantalla elige qué asistente responde.

Más sensibilidad oye voz más baja o lejana, pero se activa más a menudo por error. *En pausa* detiene escucha, sonido y brillo sin apagar la voz; anuncios y temporizadores siguen funcionando.

**Altavoz** (tarjeta *Salida*): respuestas de voz y avisos en un reproductor en lugar de la pantalla, o además. Las preguntas de seguimiento siguen funcionando: la pantalla vuelve a escuchar cuando el altavoz termina. Vale para la voz vía HA Panel y vía ESPHome. Si el altavoz no está disponible, la pantalla reproduce la respuesta. En los reproductores de Music Assistant se puede desactivar el **tono de aviso** (unos 2 s), del todo con *Nunca* o con *No en respuestas de voz* solo para las respuestas de voz: las respuestas empiezan antes y los avisos conservan su tono. El fin de los temporizadores tiene su propia fila *Tono antes del fin del temporizador* en la tarjeta *Temporizador*.

</details>
<!-- /help:voice -->

<details>
<summary>Segunda palabra de activación, palabras propias</summary>

La **Segunda palabra de activación** tiene su propia sensibilidad, sonido, volumen y color; la entidad **Asistente 2** elige su asistente (como Voice PE). Ambas están activas a la vez; las preguntas de seguimiento siguen con la palabra que empezó.

**Palabra de activación propia**: la dirección de un modelo microWakeWord v2 (manifiesto `.json` con el `.tflite` al lado), p. ej. archivos en `/config/www/wakewords/` y la dirección `/local/wakewords/hey_aether.json`. La pantalla la descarga y comprueba una vez. Si no se puede cargar, usa *Okay Nabu* y HA muestra una reparación. Con voz vía ESPHome, las palabras propias vienen de `/config/custom_wake_words/`.

</details>

<details>
<summary>Micrófono, indicación visual</summary>

**Micrófono**: Home Assistant puede procesar el audio antes del reconocimiento, como en los satélites ESPHome: **Ganancia automática** (0–31 dB), **Supresión de ruido** y **Volumen del micrófono** (Predeterminado, 2× … 10×). Si la voz es muy baja, subir primero el volumen (2× a 4×); demasiado satura. Todo apagado por defecto, para ambas palabras.

**Indicación visual** (apagada por defecto): **Borde luminoso**, **Burbuja** o **Ambos** en el color que se quiera; muestra escucha, pensamiento, respuesta y error, también sobre el salvapantallas.

</details>

<details>
<summary>Voz vía ESPHome</summary>

Con el asistente de voz activo, la pantalla también es un dispositivo ESPHome (el mismo que usa el proxy Bluetooth). Cuando HA lo ha añadido en *Ajustes › Dispositivos y servicios › ESPHome*, la voz funciona al modo estándar de ESPHome, como en Voice PE: el dispositivo ESPHome recibe el satélite, las palabras de activación 1 y 2, los asistentes 1 y 2, la detección de fin de habla y la lista de temporizadores.

HA Panel cambia solo: su propio satélite y entidades de asistente se eliminan y sus IDs pasan a las entidades ESPHome (las automatizaciones siguen funcionando), palabras y asistentes se transfieren, y una palabra propia se copia a `/config/custom_wake_words/` (una reparación pide un reinicio). Sonido, indicación y micrófono quedan en HA Panel; **Abrir dispositivo ESPHome** lleva al resto. Para volver, desactivar la entrada ESPHome.

**Verificación de la palabra de activación** (Home Assistant 2026.12, *Ajustes › Sistema › Labs › Next-generation voice*): la pantalla envía los últimos 1,5 s de audio; el aviso y el brillo llegan solo cuando HA acepta la palabra. Funciona si cada palabra elegida tiene verificador (*Okay Nabu*, *Hey Jarvis*, *Hey Mycroft*). Gracias a @slawekwawrzyniak-glitch ([#85](https://github.com/chochb/HA-Panel/pull/85)).

</details>

<details>
<summary>LED de los botones (Wall Display XL)</summary>

Cada uno de los cuatro botones tiene un LED, *LED del botón 1* … *LED del botón 4* (de arriba abajo), como interruptores en HA, p. ej. para mostrar que una luz o la alarma está activa.

</details>

<details><summary>Reproductor de música (Sendspin)</summary>

Desde la app 3.4.11b2 y la integración 3.3.3b3, la pantalla puede reproducir música de [Music Assistant](https://www.music-assistant.io/) como reproductor **Sendspin**, sincronizada con tus otros reproductores Sendspin.

1. **HA Panel** › pantalla › área **Hardware y presencia** › tarjeta *Reproductor de música (Sendspin)* › **Reproductor de música** activado.
2. La pantalla encuentra Music Assistant sola. Si no, introduce la dirección en **Servidor**, p. ej. `192.168.1.5:8927`.
3. **Emparejamiento:** en Music Assistant elige *Emparejar* en el nuevo reproductor e introduce el **token de emparejamiento** de la tarjeta (botón *Copiar*). O activa **Permitir sin emparejar**: cualquier servidor Sendspin de tu red podrá usar la pantalla.
4. El reproductor aparece en Music Assistant (y como `media_player` en HA) con el nombre de la pantalla.

Mientras el asistente de voz escucha o responde, la música se silencia y vuelve después. El reproductor usa poca memoria (unos 17 MB más en reposo) y no retiene el foco de audio mientras no suena nada. Estado en la pantalla: *Ajustes › Conexión › Reproductor de música*.

</details>
