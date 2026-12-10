# Termostato

La pantalla regula la calefacción ella misma: mide con un sensor y conmuta su relé, incluso sin Home Assistant.

## Configuración

1. Abre **HA Panel** en la barra lateral, elige la pantalla, sección **Termostato**, y actívalo.
2. Elige el **sensor** (Bluetooth o el de la pantalla) y el **relé** de la calefacción.
3. Ajusta las **temperaturas** y el **programa**.

<!-- help:thermostat -->
<a id="thermostat"></a>

## Termostato

![Termostato](../images/wiki/help/thermo.es.svg)

La pantalla regula la calefacción localmente, incluso sin HA, usando el sensor y el relé de calefacción seleccionados.

El umbral de conmutación evita conmutaciones frecuentes: un valor mayor implica menos conmutaciones pero más variación de temperatura. La calefacción se enciende como máximo una vez por minuto y se apaga de inmediato.

Ausente mantiene la temperatura de ausencia hasta que se cancela. El modo autónomo muestra solo el termostato tras un minuto sin HA.

<!-- /help:thermostat -->

<!-- help:schedule -->
<a id="schedule"></a>

## Horario

![Horario](../images/wiki/help/day.es.svg)

El horario contiene periodos para cada día de la semana (Confort, Eco, Noche). Fuera de esos periodos se aplica el preajuste predeterminado seleccionado. Configura las temperaturas de los preajustes en Temperaturas.

Toca un día o una barra para editar. Como alternativa, usa un ayudante de horario de HA con los datos adicionales “preset: comfort, eco o sleep”.

<!-- /help:schedule -->
