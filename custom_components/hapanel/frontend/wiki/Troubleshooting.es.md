# Solución de problemas

Busca tu problema abajo. Cada respuesta empieza por lo que hay que hacer.

> [!TIP]
> Mira primero **HA Panel › pantalla › Sistema › Diagnóstico › Autodiagnóstico**, y en **Sistema › Historial** qué hizo la pantalla y por qué.

> [!NOTE]
> Sensores de diagnóstico de la pantalla: desde la integración 3.2.0 con la app 3.4 también **Almacenamiento libre** y **Temperatura de CPU** (atributo *thermal_status* de Android).

<details>
<summary>El asistente dice que la pantalla no responde en el puerto 5555</summary>

Activa adb como en [Instalación](Installation.md). Tras un restablecimiento de fábrica vuelve a estar desactivado.

</details>

<details>
<summary>Otra app usa otro puerto adb (p. ej. Glassworks: 5556)</summary>

Introduce el puerto en **HA Panel › pantalla › Sistema › Mantenimiento remoto › Puerto adb** (por defecto 5555). Instalación, actualizaciones y reinicio lo usan entonces. Al configurar una pantalla nueva, introdúcelo en el paso adb del asistente. Glassworks bloquea 5555; activa adb por red en su página de gestión (puerto 8099) en *Security* y confirma una vez «¿Permitir depuración USB?» con *Permitir siempre*.

</details>

<details>
<summary>Reparación «permitir acceso adb en la pantalla»</summary>

Confirma «¿Permitir depuración USB?» con *Permitir siempre*. Si no aparece: ejecuta la acción **HA Panel: allow adb access**. Si una actualización de la app falla con «la depuración USB no está permitida», la causa es la misma: las pantallas pueden olvidar el permiso, p. ej. tras una actualización de firmware.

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

Shelly Stargate sigue aplicando sus propios ajustes de pantalla en segundo plano. Desactiva la atenuación y el apagado en
los ajustes de pantalla de Stargate; *Apagar automáticamente* y el salvapantallas de HA Panel toman el relevo. HA Panel
también desactiva el tiempo de espera de Android cada vez que la pantalla se conecta.

</details>

<details>
<summary>Reparación del termostato «sensor no accesible por Bluetooth»</summary>

El sensor está demasiado lejos o su pila está vacía; mientras tanto la pantalla usa el valor de HA. La pantalla activa
el Bluetooth y lo reinicia cuando Android deja de escanear (como mucho cada hora).

</details>

<details>
<summary>Una actividad en directo desapareció al deslizarla</summary>

Sigue como insignia en la fila de insignias (o como barra luminosa si las insignias en vivo están desactivadas).
Mantén pulsada la insignia para mostrarla otra vez. Ver [Notificaciones](Notifications.md).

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
<summary>Informar de un problema</summary>

Descarga los diagnósticos de la pantalla y abre un informe de error: [Informar de un problema](Reporting-Issues.md).

</details>
