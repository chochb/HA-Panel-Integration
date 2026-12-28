# HOMEii Music Flow

HA Panel tekent de kaart [HOMEii Music Flow](https://github.com/r11a/homeii-music-flow) (`custom:homeii-music-flow`, `custom:homeii-music-mobile`) native, zonder WebView. Net als het origineel praat hij via de **HOMEii Flow Engine** met Music Assistant.

## Instellen

1. Installeer de kaart en de integratie **HOMEii Flow Engine** zoals gewoonlijk in Home Assistant (HACS/Marketplace). Het display heeft de engine nodig.
2. Voeg de kaart in de HA-editor toe aan je dashboard.
3. Wijs het dashboard toe aan het display. Klaar.

## Wat native werkt

| Onderdeel | Native |
|---|---|
| Speler | hoes, titel, voortgang, vorige/afspelen/volgende, volume, dempen, ±-knoppen (`mobile_volume_step_buttons`), volumewiel (tik op het percentage, `volume_wheel`) |
| Radiosnelkeuze | tot 5 radiofavorieten uit Music Assistant boven de onderste balk (`radio_shortcuts_enabled`, standaard aan); elk display houdt eigen vastgezette zenders (snelkeuze lang indrukken of menu van een zender, tot 5) – de kaart bewaart haar vastgezette zenders in de browser, die een wandscherm niet kan lezen. Met `shortcut_scope: user` of `global` (kaart 6.3.1, Engine 1.3.1) gebruikt het scherm dezelfde vastgezette lijst als de kaart in de browser; gedeelde zenders vereisen een beheerdersaccount. |
| Actiewaaier | shuffle, herhalen, favoriet, wachtrij, spelers, groep, overdragen; met `mobile_quick_actions` ook slaaptimer, songtekst (Music Assistant, met `lrclib_lyrics_enabled` ook lrclib.net), Queue Flow (hoezen van de wachtrij, tikken springt erheen), nummerradio, geschiedenis |
| Wachtrij | afspelen, hierna afspelen, omhoog/omlaag, verwijderen, leegmaken |
| Spelers | speler kiezen, volume, dempen, wachtrij hierheen verplaatsen, groep vormen/verlaten/opheffen |
| Bibliotheek | afspeellijsten, artiesten, albums, nummers, radio, podcasts, favorietenfilter (`mobile_library_tabs`); album, afspeellijst, artiest openen |
| Zoeken | resultaten per type gegroepeerd |
| Elk item | nu afspelen, hierna afspelen, achteraan toevoegen, wachtrij vervangen, radio starten, favoriet |

## (Nog) niet native

Staat een van deze extra's in de kaart **aan**, dan toont het display een melding *gedeeltelijk ondersteund* onder **Instellingen › Reparaties**. Elke melding kun je apart negeren.

| Optie | Extra |
|---|---|
| `screensaver_enabled` | eigen schermbeveiliging van de kaart (gebruik de [HA Panel-schermbeveiliging](Screensaver.nl.md)) |
| `ambient_light_enabled` | sfeerlicht op basis van de hoeskleuren |
| `voice_assistant_enabled` | spraakassistent en dicteren in de kaart |
| `power_button_enabled`, `aux_button_2…4_enabled` | aan/uit-knop en extra knoppen |
| `hotel_mode`, `night_mode` | hotelmodus, nachtmodus |
| `mobile_home_shortcut`, `mobile_show_up_next`, `mobile_cover_flow` | home-snelkoppeling, voorvertoning „hierna”, cover flow |

Niet gepland: omroepen (TTS) en Sendspin (browser als speler). Alle andere opties van het origineel werken of hebben op een wanddisplay geen effect; de volledige lijst staat bij [Ondersteunde kaarten](Cards.nl.md).

<details>
<summary>Dank</summary>

Kaartontwerp, opties en engine: [r11a/homeii-music-flow](https://github.com/r11a/homeii-music-flow). HA Panel tekent hem alleen native na; meld displayspecifieke problemen bij HA Panel, niet bij HOMEii.

</details>
