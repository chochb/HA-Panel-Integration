# Solución de problemas

Busca tu problema abajo. Cada respuesta empieza por lo que hay que hacer.

> [!TIP]
> Mira primero **HA Panel › pantalla › Sistema › Diagnóstico › Autodiagnóstico**, y en **Sistema › Historial** qué hizo la pantalla y por qué.

<details>
<summary>El asistente dice que la pantalla no responde en el puerto 5555</summary>

Activa adb como en [Instalación](Installation.md). Tras un restablecimiento de fábrica vuelve a estar desactivado.

</details>

<details>
<summary>Reparación «permitir acceso adb en la pantalla»</summary>

Confirma «¿Permitir depuración USB?» con *Permitir siempre*. Si no aparece: ejecuta la acción **HA Panel: allow adb access**.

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
<summary>Recoger registros para una incidencia</summary>

- Home Assistant: Ajustes › Sistema › Registros, filtro `hapanel`. Más detalle:
  ```yaml
  logger:
    logs:
      custom_components.hapanel: debug
  ```
- Pantalla (adb activado): `adb logcat -G 4M`, luego `adb logcat | grep -i hapanel`.

Abre una [incidencia](https://github.com/chochb/HA-Panel-Integration/issues) con el modelo de pantalla, las versiones de
app e integración y las líneas del registro.

</details>
