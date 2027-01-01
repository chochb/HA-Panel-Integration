# Termostato

La pantalla regula la calefacción ella misma: mide con un sensor y conmuta su relé, incluso sin Home Assistant.

## Configurar

![Área Termostato en HA Panel](../images/wiki/thermostat-setup.es.jpg)

1. **HA Panel** › pantalla › área **Termostato**: activarlo.
2. **Calefacción y sensor**: elegir el **relé** de la calefacción y el **sensor** (sensor Bluetooth o el de la pantalla).
3. **Horario y temperaturas**: ajustar Confort, Eco, Noche y Ausente, luego el plan semanal. Los cambios se aplican al momento; solo la primera activación se guarda.

## Sensores Bluetooth
<a id="sensors"></a>

La pantalla lee por sí misma un sensor de temperatura Bluetooth, sin emparejar y sin proxy. El sensor debe estar añadido a Home Assistant y emitir uno de estos formatos:

- **BTHome v2, sin cifrar** (integración de HA *BTHome*)
- **Termómetros SwitchBot** (integración de HA *SwitchBot*)

Probado con **Shelly BLU H&T** y **SwitchBot Meter**. Otros sensores Bluetooth con estos formatos también son compatibles, por ejemplo termómetros con firmware BTHome. Los sensores BTHome cifrados (con clave) y otros formatos no los puede leer la pantalla; por eso la lista no los muestra. Hasta la primera lectura por radio, la pantalla usa el valor de HA.

## Casos típicos

| Quiero … | Ajuste |
|---|---|
| menos clics del relé | **Umbral de conmutación** mayor |
| el sensor integrado marca de más | **Corrección de temperatura** en *Hardware y presencia › Sensores y cámara* |
| calentar menos en vacaciones | **Ausente** hasta cancelarlo |
| que la calefacción siga si HA no está | *Hardware y presencia › Controles locales › Si HA no responde* (la calefacción sigue regulando igualmente) |
| el mismo horario en varias pantallas | icono copiar de la tarjeta |

## En detalle

<!-- help:thermostat -->
<details><summary>Termostato</summary>
<a id="thermostat"></a>

![Termostato](../images/wiki/help/thermo.es.svg)

La pantalla regula la calefacción localmente, incluso sin HA, usando el sensor y el relé de calefacción seleccionados.

El umbral de conmutación evita conmutaciones frecuentes: un valor mayor implica menos conmutaciones pero más variación de temperatura. La calefacción se enciende como máximo una vez por minuto y se apaga de inmediato.

**Funcionamiento** (tarjeta *Ahora*): Horario sigue el plan semanal; Confort, Eco, Noche y Ausente mantienen su temperatura hasta volver a Horario. *Todos ausentes* y *Todos en horario* valen para todas las pantallas con termostato. Si la pantalla abre los [controles locales](Display-Settings.es.md#local-controls) cuando HA falla se ajusta en *Hardware y presencia › Controles locales › Si HA no responde*, ya no en el termostato.

La **corrección de temperatura** (−10 a +10 °C) se aplica al sensor elegido y solo en el termostato. Para el sensor integrado es mejor usar la [corrección de temperatura en Hardware y presencia › Sensores y cámara](Features.md#hardware): también se aplica al sensor en HA. Ambas se suman.

</details>
<!-- /help:thermostat -->

<!-- help:schedule -->
<details><summary>Horario</summary>
<a id="schedule"></a>

![Horario](../images/wiki/help/day.es.svg)

El horario contiene periodos para cada día de la semana (Confort, Eco, Noche). Fuera de esos periodos se aplica el preajuste predeterminado seleccionado. Configura las temperaturas de los preajustes en Temperaturas.

Toca un día o una barra para editar. Como alternativa, usa un ayudante de horario de HA con los datos adicionales “preset: comfort, eco o sleep”.

El icono de copiar de cada tarjeta copia el horario, las temperaturas y la regulación a otras pantallas (estado guardado); relé, sensor y corrección de temperatura se quedan en el dispositivo.

</details>
<!-- /help:schedule -->
