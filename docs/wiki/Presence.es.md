# Presencia

Una pantalla puede saber si hay alguien en la habitación y entonces **mostrar actividades en directo e insignias solo cuando hay alguien**.

![Funcionamiento de la presencia](../images/wiki/presence-flow.es.svg)

## Configuración

![Área Presencia en HA Panel](../images/wiki/presence-setup.es.jpg)

1. **HA Panel** › pantalla › área **Hardware y presencia**, tarjeta *Presencia*: actívala.
2. En **Sensores**, elige sensores de presencia o movimiento, personas, dispositivos o un área entera.
3. Ajusta **Ausente tras** (5 min por defecto; los sensores de movimiento a menudo caen un momento).
4. Opcional: en **Pantalla › Despertar y mantener despierta**, elige qué hace la pantalla cuando alguien llega o se va.

> [!TIP]
> Las automatizaciones pueden enviar actividades en directo a **todas** las pantallas. Cada pantalla decide si las muestra.

## Casos típicos

| Si … | entonces … |
|---|---|
| no hay nadie en la habitación | las actividades en directo siguen de forma invisible |
| alguien entra | aparecen al instante (barra, insignia, salvapantallas) |
| no hay nadie durante *Ausente tras* | salvapantallas o pantalla apagada (*Si no hay nadie*) |
| hay alguien | la pantalla sigue encendida (*Mientras haya alguien*: salvapantallas o panel) |

## En detalle

<!-- help:sensors -->
<details><summary>Presencia</summary>
<a id="sensors"></a>

![Presencia](../images/wiki/help/presence.es.svg)

Hay alguien en cuanto se activa uno de los sensores elegidos: sensor de movimiento, presencia u ocupación (activado) o una persona (en casa). Áreas, plantas, dispositivos y etiquetas cuentan con todos los sensores que encajan; se pueden excluir algunos.

Nadie significa: todos los sensores apagados durante más que «Ausente tras». Los sensores de movimiento a menudo caen brevemente, de ahí la espera.

Lo que ocurre entonces aparece en la lista *Qué controla la presencia* de la misma tarjeta: pantalla, actividades en vivo e insignias, avisos de temporizador, salvapantallas. **Cambiar** abre el área donde se ajusta.

</details>
<!-- /help:sensors -->

<details>
<summary>Todos los ajustes</summary>

| Dónde (barra lateral *HA Panel* › pantalla) | Ajuste | Significado |
|---|---|---|
| **Presencia** | sí/no | interruptor en la cabecera de la tarjeta |
| | Sensores | el selector de objetivos de Home Assistant: entidades (`binary_sensor` de presencia/movimiento/ocupación, `person`, `device_tracker`, `input_boolean`, `switch`, `zone`), dispositivos, áreas, plantas o etiquetas. Dispositivos, áreas, plantas y etiquetas cuentan con sus sensores de presencia, ocupación y movimiento (y las personas allí; los rastreadores de red y ayudantes de un área no cuentan). **Excluir objetivo** quita sensores. Hay alguien si uno está en `on` / `home` / `occupied` / `detected` / mayor que 0 |
| | Ausente tras | cuánto tiempo sin detección (5 min por defecto) |
| **Actividades en directo e insignias** | Actividades en vivo y badges solo con presencia | activado (por defecto): sin presencia las actividades siguen invisibles y aparecen en cuanto hay alguien |
| *Pantalla* › **Despertar y mantener despierta** | Si no hay nadie | nada (por defecto) / salvapantallas / pantalla apagada (tras *Ausente tras*) |
| | Mientras haya alguien | nada (por defecto) / salvapantallas / panel: despierta la pantalla y la mantiene ahí mientras hay alguien |

</details>

<details>
<summary>Reglas</summary>

- Hasta que un sensor informe, la pantalla cuenta como *presente* (no se oculta nada).
- Encender la pantalla a mano (toque, HA) anula el bloqueo de presencia hasta que la pantalla se apague.
- Las acciones de pantalla usan el [control de pantalla](Screen.md) normal; en pantallas sin control de retroiluminación se cierra el salvapantallas directamente.

</details>
