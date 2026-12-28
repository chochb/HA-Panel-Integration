# Termostato

La pantalla regula la calefacción ella misma: mide con un sensor y conmuta su relé, incluso sin Home Assistant.

## Configurar

![Área Termostato en HA Panel](../images/wiki/thermostat-setup.es.jpg)

1. **HA Panel** › pantalla › área **Termostato**: activarlo.
2. Elegir el **sensor** (sensor Bluetooth o el de la pantalla) y el **Relé de calefacción**.
3. Ajustar las **Temperaturas** (Confort, Eco, Noche, Ausente).
4. Ajustar el **Horario** y guardar.

## Casos típicos

| Quiero … | Ajuste |
|---|---|
| menos clics del relé | **Umbral de conmutación** mayor |
| el sensor integrado marca de más | **Corrección de temperatura** en *Hardware › Sensores* |
| calentar menos en vacaciones | **Ausente** hasta cancelarlo |
| que la calefacción siga si HA no está | **Autónomo sin HA** |
| el mismo horario en varias pantallas | icono copiar de la tarjeta |

<!-- help:thermostat -->
<a id="thermostat"></a>

## Termostato

![Termostato](../images/wiki/help/thermo.es.svg)

La pantalla regula la calefacción localmente, incluso sin HA, usando el sensor y el relé de calefacción seleccionados.

El umbral de conmutación evita conmutaciones frecuentes: un valor mayor implica menos conmutaciones pero más variación de temperatura. La calefacción se enciende como máximo una vez por minuto y se apaga de inmediato.

Ausente mantiene la temperatura de ausencia hasta que se cancela. El modo autónomo muestra solo el termostato tras un minuto sin HA.

La **corrección de temperatura** (−10 a +10 °C) se aplica al sensor elegido y solo en el termostato. Para el sensor integrado es mejor usar la [corrección de temperatura en Hardware › Sensores](Features.md#hardware): también se aplica al sensor en HA. Ambas se suman.

<!-- /help:thermostat -->

<!-- help:schedule -->
<a id="schedule"></a>

## Horario

![Horario](../images/wiki/help/day.es.svg)

El horario contiene periodos para cada día de la semana (Confort, Eco, Noche). Fuera de esos periodos se aplica el preajuste predeterminado seleccionado. Configura las temperaturas de los preajustes en Temperaturas.

Toca un día o una barra para editar. Como alternativa, usa un ayudante de horario de HA con los datos adicionales “preset: comfort, eco o sleep”.

<!-- /help:schedule -->

El icono de copiar de cada tarjeta copia el horario, las temperaturas y la regulación a otras pantallas (estado guardado); relé, sensor y corrección de temperatura se quedan en el dispositivo.
