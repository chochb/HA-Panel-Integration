# Seguridad

HA Panel usa su propio usuario restringido de Home Assistant, una clave por pantalla y adb solo mientras hace falta.

![Capas de seguridad](../images/wiki/security-layers.es.svg)

## En resumen

1. **Usuario HA «HA Panel»:** usuario normal (no administrador), solo inicio de sesión local. Cada pantalla tiene su propio token.
2. **Aprobación:** una pantalla desconocida no recibe nada hasta que la apruebas en *Descubiertos*.
3. **Clave:** cada pantalla aprobada recibe una clave aleatoria; Home Assistant solo guarda su SHA-256.
4. **adb:** apagado en uso normal; abierto solo para instalaciones, actualizaciones y mantenimiento remoto.
5. **Red:** la app solo habla con tu Home Assistant. Internet solo para las funciones de fotos y tiempo que actives.
6. **Ajustes locales:** bloqueables en la pantalla (solo sin conexión, con PIN o nunca), ver [Ajustes de la pantalla](Display-Settings.es.md#local-settings-access).

> [!IMPORTANT]
> Aprueba solo pantallas que hayas configurado tú. Una pantalla que se conecta con un ID conocido pero sin la clave correcta se retiene y se notifica.

## Casos típicos

| Si … | entonces … |
|---|---|
| se conecta una pantalla nueva | espera en *Descubiertos* (sin dispositivo, sin entidades, sin órdenes) |
| la configuras con el asistente | clave y token se asignan de antemano, sin aprobación extra |
| revocas su token (perfil › tokens de actualización) | solo esa pantalla se desconecta |
| un ID conocido se conecta sin clave | reparación *«inicio de sesión sin clave válida»*; la pantalla conectada sigue conectada |
| rechazas una pantalla | no se vuelve a ofrecer hasta reiniciar Home Assistant |

## En detalle

<details>
<summary>Usuario de Home Assistant y tokens</summary>

- La integración crea y gestiona **un usuario HA «HA Panel»**.
- Cada pantalla recibe su **propio token de actualización** `HA Panel: <pantalla>` y obtiene tokens de acceso de corta duración por `/auth/token`.
- Si falta el usuario, la integración lo vuelve a crear y traslada las pantallas en su siguiente inicio de sesión.

</details>

<details>
<summary>adb</summary>

- La integración tiene su propia clave adb (`/config/.storage/hapanel_adbkey`), confirmada una vez en la pantalla
  («Permitir siempre desde este ordenador»).
- En uso normal **la app apaga adb**. La integración lo abre solo cuando hace falta y la app lo vuelve a cerrar
  (respaldo tras 30 minutos sin Home Assistant).
- El estado de adb se ve y se cambia en **Sistema › Mantenimiento remoto**.
- adb activado a mano se cierra solo tras **adb se cierra tras** (60 minutos por defecto, 0 = sigue activo). El interruptor muestra la hora en el atributo *off_at*. Instalaciones y actualizaciones no se ven afectadas. Las pantallas con un puerto adb propio (otra app, p. ej. Glassworks) no tienen límite.

</details>

<details>
<summary>Paquetes de la app y red</summary>

- Los APK solo se instalan si el SHA-256 de `hapanel.json` coincide con el archivo, y solo desde el origen configurado.
- La app usa WebSocket y REST en la misma URL que la interfaz de Home Assistant.
- Acceso a Internet opcional: fotos del salvapantallas (Openverse, picsum, Pixabay con tu clave) y fotos del tiempo.

</details>
