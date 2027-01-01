# Solución de problemas

Busca tu problema abajo. Cada respuesta empieza por lo que hay que hacer.

> [!TIP]
> Mira primero **HA Panel › pantalla › Sistema › Comprobar e informar de errores › Autodiagnóstico**, y en **Sistema › Comprobar e informar de errores › Historial** qué hizo la pantalla y por qué.

> [!NOTE]
> Sensores de diagnóstico de la pantalla (página del dispositivo › Diagnóstico): carga del sistema, memoria, CPU/RAM de la app y **Almacenamiento libre** y **Temperatura de CPU** (atributo *thermal_status*: none, light, moderate, severe … de Android). Un almacenamiento lleno o una CPU caliente explican muchas pantallas lentas o que se cuelgan.

<details>
<summary>La pantalla pierde la conexión una y otra vez</summary>

Mira en *Ajustes › Sistema › Reparaciones*: a partir de 5 cortes en 24 horas HA Panel indica la causa probable y qué hacer. Detalles en [Cortes de conexión](Connection-Drops.md).

</details>

<details>
<summary>El asistente dice que la pantalla no responde en el puerto 5555</summary>

Activa adb como en [Instalación](Installation.md). Tras un restablecimiento de fábrica vuelve a estar desactivado.

</details>

<details>
<summary>Otra app usa otro puerto adb (p. ej. Glassworks: 5556)</summary>

Introduce el puerto en **HA Panel › pantalla › Sistema › Mantenimiento remoto › Puerto adb** (por defecto 5555). Instalación, actualizaciones y reinicio lo usan entonces. Al configurar una pantalla nueva, introdúcelo en el paso adb del asistente. Glassworks bloquea 5555; activa adb por red en su página de gestión (puerto 8099) en *Security* y confirma una vez «¿Permitir depuración USB?» con *Permitir siempre*.

</details>

<details>
<summary>El dispositivo ESPHome de la pantalla no aparece en Home Assistant</summary>

Activa el asistente de voz o el proxy Bluetooth de la pantalla: la conexión ESPHome (puerto 6053) solo funciona mientras uno de los dos esté activo. Home Assistant muestra entonces la pantalla en *Ajustes › Dispositivos y servicios › Descubiertos*. Si no aparece (p. ej. mDNS bloqueado entre redes), añádela a mano: *Añadir integración › ESPHome*, host = dirección IP de la pantalla, puerto 6053.

</details>

<details>
<summary>El dispositivo ESPHome sigue desconectado: otra app usa el puerto 6053 (p. ej. Glassworks)</summary>

Solo una app puede atender el puerto 6053. Quita la otra app o desactiva su parte ESPHome (Glassworks: deshazlo por completo con su instalador). HA Panel lo reintenta solo tras 10 s y luego hasta cada 60 s; cuando el puerto quede libre no hace falta reiniciar la app.

</details>

<details>
<summary>El satélite de voz no está disponible tras reiniciar Home Assistant</summary>

ESPHome se rinde si la pantalla responde demasiado lento mientras arranca Home Assistant. Recarga la entrada ESPHome de la pantalla (*Ajustes › Dispositivos y servicios › ESPHome › ⋮ › Recargar*).

</details>

<details>
<summary>Tras pasar a ESPHome, los ID de entidad terminan en _2/_3 o la palabra de activación 2 está vacía</summary>

Actualiza la integración: desde 3.2.2b2 los ID antiguos vuelven en el siguiente arranque de Home Assistant; desde 3.2.2b3 se mantienen las dos palabras de activación ajustadas en HA Panel y las demás entidades ESPHome reciben el prefijo de HA Panel. Si la palabra 2 sigue vacía, elígela de nuevo en el dispositivo ESPHome. Los ID ya ocupados no se tocan; renómbralos en los ajustes de la entidad.

</details>

<details>
<summary>Registro: «…-assist_satellite already exists - ignoring»</summary>

Hasta la integración 3.2.2 puede significar un satélite muerto: tras pasar a ESPHome, el siguiente reinicio de la app (por ejemplo una actualización) deja una copia antigua del satélite. La pantalla oye la palabra de activación, pero Home Assistant no inicia nada y los anuncios no llegan. Solución: reiniciar Home Assistant una vez. Desde 3.2.2.1 la integración renombra las entidades solo con la entrada de ESPHome descargada, y esto ya no ocurre.

</details>

<details>
<summary>Volver a la voz a través de HA Panel (o antes de instalar una integración anterior a 3.2.2)</summary>

Desactiva la entrada ESPHome de la pantalla (*Ajustes › Dispositivos y servicios › ESPHome › ⋮ › Desactivar*). HA Panel recupera sus entidades de satélite y asistente con los ID antiguos. Vuelve a activar la entrada para regresar a ESPHome.

</details>

<details>
<summary>Reparación «permitir acceso adb en la pantalla»</summary>

Confirma «¿Permitir depuración USB?» con *Permitir siempre*. Si no aparece: ejecuta la acción **HA Panel: Permitir acceso adb**. Si una actualización de la app falla con «la depuración USB no está permitida», la causa es la misma: las pantallas pueden olvidar el permiso, p. ej. tras una actualización de firmware. Durante una actualización de la app o un cambio, HA Panel espera hasta 60 s a que pulses *Permitir* y muestra la reparación correspondiente.

</details>

<details>
<summary>«&lt;pantalla&gt; quiere conectarse» tras reinstalar la app</summary>

Es normal: la nueva instalación tiene una clave nueva. Apruébala.

</details>

<details>
<summary>Reparación «Panel … no compatible»</summary>

El panel usa tarjetas u opciones que la app no dibuja. Sustitúyelas (p. ej. por mosaicos), elimínalas o ignora el
problema. Ver [Tarjetas compatibles](Cards.md) y [Contribuir tarjetas](Contributing-Cards.md).

</details>

<details>
<summary>La pantalla muestra la app de Shelly tras reiniciar</summary>

Barra lateral › Sistema: comprueba si está en Stargate y luego *Cambiar a HA Panel*.

</details>

<details>
<summary>Una pantalla Shelly se atenúa a los pocos segundos o se pone negra sola</summary>

Shelly Stargate es una app de sistema protegida que sigue ejecutándose en segundo plano y aplica sus propios ajustes de pantalla.
HA Panel desactiva en cada conexión el brillo automático, la atenuación automática y el despertar por radar de Stargate
(Shelly RPC) y los restablece al volver a Stargate. El tiempo de espera de la pantalla de Android lo desactiva una sola
vez tras la instalación o el cambio a HA Panel (los valores anteriores se guardan y vuelven al regresar a Stargate o al
desinstalar). *Pantalla apagada automáticamente* y el salvapantallas de HA Panel toman el relevo.

</details>

<details>
<summary>Reparación del termostato «sensor no accesible por Bluetooth»</summary>

El sensor está demasiado lejos o su pila está vacía; mientras tanto la pantalla usa el valor de HA. La pantalla activa
el Bluetooth y lo reinicia cuando Android deja de escanear (como mucho cada hora).

</details>

<details>
<summary>Una actividad en directo desapareció al deslizarla</summary>

Sigue como insignia en la fila de insignias (o como barra luminosa si las insignias en vivo están desactivadas).
Toca la insignia para mostrarla otra vez. Ver [Notificaciones](Notifications.md).

</details>

<details>
<summary>Una actualización de la app falla o no se ofrece</summary>

Comprueba que adb se puede activar (barra lateral › Sistema) y la URL de origen de la app en las opciones de la
integración. Las betas solo llegan con el canal *Beta* ([Canal beta](Beta-Channel.md)).

</details>

<details>
<summary>La pantalla se llama «Pegasus», «Jenna» o «Blake»</summary>

Son nombres en clave de Android. HA Panel renombra esos dispositivos con el nombre del modelo; actualiza la integración.

</details>

<details>
<summary>La pantalla muestra Stargate (u otra app) en lugar de HA Panel</summary>

Algunas apps detienen HA Panel desde fuera: Shelly Stargate lo hizo en un Wall Display XL tras una actualización desde la nube de Shelly. Android no vuelve a iniciar HA Panel por sí solo. HA Panel lo detecta: si una pantalla sigue desconectada y la app ya no se ejecuta, la vuelve a iniciar por adb de red (tras 2, 7 y 22 minutos) y muestra la reparación *HA Panel reiniciado*. Si adb no es accesible, aparece la reparación *HA Panel no se está ejecutando*: inicia HA Panel en la pantalla y deja activado el adb de red. También inicia la app tras cada actualización de la app y trae HA Panel al frente si la app solo se ejecuta en segundo plano mientras otra app (p. ej. los ajustes de Android o Stargate) está delante. El adb de red también se mantiene activado mientras la app no demuestre que se inicia sola al arrancar la pantalla (algunas pantallas, como la X2, lo bloquean); si no, nada podría recuperar HA Panel tras un corte de corriente. Desde la integración 3.2.8, al conectarse la pantalla (como mucho cada 6 horas) también vuelve a poner HA Panel como pantalla de inicio y lo añade de nuevo a la lista de inicio automático del fabricante; el estado encontrado aparece en el archivo de diagnóstico en start_check.

</details>

<details>
<summary>Informar de un problema</summary>

Descarga los diagnósticos de la pantalla y abre un informe de error: [Informar de un problema](Reporting-Issues.md).

</details>
