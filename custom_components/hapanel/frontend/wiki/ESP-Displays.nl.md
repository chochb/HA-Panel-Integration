# ESP-displays (experimenteel)

HA Panel draait ook op ESP32-touchdisplays. Ze krijgen de firmware **HA Panel ESP** (ESPHome + LVGL); de integratie vertaalt een bestaand dashboard naar tegels en stuurt het naar het display. Een aparte dashboardbouwer is er niet.

> [!WARNING]
> Vroege ontwikkeling: alleen op een virtueel display getest. Gepland board: Guition ESP32-S3-4848S040 (480 × 480).

## Instellen

1. HA Panel ESP-firmware flashen en het display in Home Assistant toevoegen (ESPHome).
2. ESPHome-apparaat › **Configureren** › **Sta het apparaat toe Home Assistant-acties uit te voeren** inschakelen (nodig voor tikken).
3. Zijbalk **HA Panel** › **ESP-displays** › **Dashboard** en **Weergave** kiezen (*Alle weergaven* = elke weergave wordt pagina's om te vegen).

## Wat wordt overgedragen

| Dashboard | Op het display |
|---|---|
| Tegel-, entiteit-, knop-, licht-, sensorkaarten … en custom cards met `entity` | één tegel |
| Entiteiten- en glance-kaarten | één tegel per rij, de titel als kop |
| Kopkaart | kop over de volle breedte |
| Raster, verticale/horizontale stapel, voorwaardelijk | hun kaarten |
| Al het andere (markdown, grafieken, afbeeldingen …) | staat onder **Niet overgedragen** |

Lampen en schakelaars schakelen met een tik; dimbare lampen krijgen een schuifregelaar (twee kolommen). Scènes en scripts starten met een tik. Andere entiteiten tonen hun status. Wijzigingen aan het dashboard komen vanzelf op het display.

## Alleen voor het ESP-display aanpassen

Onder **Tegels aanpassen** per entiteit: **breedte**, **naam** of **verbergen**. Het dashboard zelf blijft ongewijzigd. Verborgen tegels staan onder **Verborgen** (**Weer tonen**). Tik op een tegel in de **Voorbeeld** om naar de rij te springen.
