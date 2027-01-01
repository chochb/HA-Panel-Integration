# Cortes de conexión

HA Panel vigila en segundo plano la conexión de cada pantalla con Home Assistant. Si una pantalla pierde la conexión una y otra vez, aparece una **reparación** en *Ajustes › Sistema › Reparaciones*, con la causa probable y lo que puedes hacer. Sin notificación, como mucho una reparación por pantalla.

## ¿Cuándo aparece la reparación?

- A partir de **5 cortes en 24 horas** en una pantalla.
- Desaparece sola cuando hay menos de 3 en 24 horas.
- **Los reinicios de Home Assistant no cuentan** (todas las pantallas se reconectan entonces, es normal), ni las instalaciones o actualizaciones de la app.
- La reparación muestra el patrón y los últimos cortes con hora, duración, causa y motivo.

## Causas probables

HA Panel deduce la causa del patrón de los cortes. No puede ver dentro de tu Wi-Fi: el resultado es una pista, no una prueba.

| Patrón | Causa probable | Recomendación |
|---|---|---|
| Poco después de encender la pantalla (en 60 s) | Ahorro de energía Wi-Fi con la pantalla apagada (p. ej. Shelly Wall Display X2i) | Mantener la app actualizada (desde 3.4.2 HA Panel comprueba la conexión nada más despertar); revisar el punto de acceso cercano |
| App anterior a 3.4.2 | Problema conocido al despertar | Instalar la actualización de la app |
| Varias pantallas a la vez | Red (router, punto de acceso, switch) o Home Assistant ocupado | Registro del router/punto de acceso, copias/actualizaciones en HA, alimentación de la red |
| Otro punto de acceso tras el corte (app 3.4.11 o más) | Roaming entre dos puntos de acceso | Revisar el Wi-Fi en la pantalla, bajar la potencia del punto más lejano, roaming rápido/band steering desactivado como prueba |
| Señal Wi-Fi débil (por debajo de −75 dBm) | Recepción Wi-Fi en la pantalla | Punto de acceso más cerca o adicional, 2,4 GHz llega más lejos |
| La app se cerró o reinició | Cierre inesperado | Descargar diagnósticos y [comunicar el problema](Reporting-Issues.md) |
| App o pantalla reiniciada (HA perdió la conexión, la app no informó de ningún corte después) | Cierre, reinicio manual, reinstalación, corte de luz | ¿La reiniciaste tú? Ignora la reparación. Si no, diagnósticos + [comunicar](Reporting-Issues.md) |
| Sin patrón | desconocida | Revisar señal Wi-Fi y alimentación; diagnósticos + aviso si continúa |

## Dónde ver los cortes

- **Diagnósticos de la pantalla** (*Ajustes › Dispositivos y servicios › HA Panel › pantalla › Descargar diagnósticos*): la sección *connections* lista cada corte de los últimos 7 días con hora, motivo, duración, segundos tras encender, señal Wi-Fi y causa probable.
- Sensor **Conectado** de la pantalla: atributos *disconnects_24h* y *disconnect_cause*, además de *last_disconnect*, *last_disconnect_reason* y *last_disconnect_offline_s*.

> [!NOTE]
> Los segundos tras encender y la señal Wi-Fi los envía la app (desde 3.4.10). Con apps más antiguas, HA Panel reconoce peor los cortes al despertar.
