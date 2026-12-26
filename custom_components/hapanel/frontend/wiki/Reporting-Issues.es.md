# Informar de un problema

¿Algo no funciona? Un solo archivo nos lo dice casi todo. Adjúntalo a cada informe de error.

## 1. Descargar los diagnósticos

Ajustes › Dispositivos y servicios › HA Panel › tu pantalla › ⋮ › **Descargar diagnósticos**.

Atajo: barra lateral de HA Panel › pantalla › Sistema › Autoprueba › **Descargar diagnósticos** o **Informar de un problema** (abre el formulario con tus versiones).

El archivo contiene versiones, los ajustes de la pantalla, la autoprueba, el historial (qué encendió o apagó la pantalla y por qué), los hallazgos del panel, el registro de la app (últimas 500 líneas), informes de fallos con traza (app 3.1 o posterior), el estado de la pantalla y del hardware y el informe de hardware.

**No** contiene direcciones IP o MAC, correos electrónicos, nombres de host, claves, tokens ni el nombre de la pantalla. Échale un vistazo de todos modos antes de subirlo.

¿Pantalla desconectada? El archivo sigue conteniendo el último informe de la app que recibió Home Assistant.

## Cierres de la app, modo seguro, tarjetas de error

Desde la app 3.3.4 con la integración 3.1.3, los problemas de la pantalla aparecen en *Ajustes › Reparaciones*:

- **HA Panel se cerró** – la app se cerró inesperadamente. La reparación indica el error y la línea de código.
- **HA Panel en modo seguro** – la app se cerró tres veces en cinco minutos al mostrar el panel y ahora arranca sin él, así la pantalla sigue conectada. En cuanto cambies el panel en Home Assistant o elijas otro para la pantalla, se vuelve a cargar; *Volver a cargar el panel* en la pantalla hace lo mismo.
- **No se pudieron mostrar tarjetas** – una tarjeta falló; muestra una tarjeta de error y el resto del panel funciona.

Para los tres: adjunta los diagnósticos y el **YAML del panel** (panel › ⋮ › Editar › ⋮ › Editor de configuración en bruto; quita lo privado); con él podemos reproducir el cierre en nuestras pantallas de prueba.

## La memoria no deja de crecer

Desde la app 3.4.5b6 la pantalla vigila su propia memoria. Si la memoria tras una limpieza llega al triple del valor tras el inicio (y al menos 48 MB más), cuenta en la pantalla qué tipos de objetos la llenan y guarda un **informe de memoria**: nombres de clase con cantidad y tamaño y algunos contadores internos. Sin textos, entidades ni contenido del panel; la instantánea usada para contar se borra enseguida. 15 minutos tras el inicio se crea un informe de comparación. Un informe pausa la app 1–3 segundos, como mucho cada 6 horas.

Los informes están en los diagnósticos (`memory_reports`) y en el registro de la app (líneas con *Speicherbericht*). Si la pantalla se vuelve lenta o se reinicia tras horas, descarga los diagnósticos **antes** de reiniciar la app.

## 2. Opcional: registro de depuración

Solo si te lo pedimos, o para problemas de instalación o del lado de Home Assistant: Ajustes › Dispositivos y servicios › HA Panel › ⋮ › **Habilitar el registro de depuración**, reproduce el problema y luego **Deshabilitar el registro de depuración**. Home Assistant descarga el archivo de registro. Con la integración 3.0.1b8 y la app 3.1b7 las pantallas pasan a la vez a registro detallado: su registro, los valores de los sensores y los cambios de brillo acaban en el mismo archivo.

> [!WARNING]
> Este registro viene de Home Assistant y **no** está anonimizado por HA Panel. Busca direcciones IP y nombres antes de subirlo.

## 3. Abrir la incidencia

[Nuevo informe de error](https://github.com/chochb/HA-Panel-Integration/issues/new?template=bug_report.yml): qué hiciste, qué esperabas, qué pasó, y arrastra los archivos.

## Consejos

- Anota la hora: el historial y el registro tienen marcas de tiempo.
- Para problemas de pantalla, una foto o captura ayuda mucho.
