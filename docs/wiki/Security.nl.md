# Beveiliging

HA Panel gebruikt een eigen beperkte Home Assistant-gebruiker, een sleutel per display, en adb alleen zolang het nodig is.

![Beveiligingslagen](../images/wiki/security-layers.nl.svg)

## In het kort

1. **HA-gebruiker „HA Panel”:** gewone gebruiker (geen beheerder), alleen lokaal inloggen. Elk display heeft een eigen token.
2. **Goedkeuring:** een onbekend display krijgt niets tot je het onder *Ontdekt* goedkeurt.
3. **Sleutel:** elk goedgekeurd display krijgt een willekeurige sleutel; Home Assistant bewaart alleen de SHA-256.
4. **adb:** uit tijdens normaal gebruik; alleen open voor installaties, updates en onderhoud op afstand.
5. **Netwerk:** de app praat alleen met je Home Assistant. Internet alleen voor foto- en weerfuncties die je aanzet.
6. **Lokale instellingen:** op het scherm te vergrendelen (alleen zonder verbinding, met pincode of nooit), zie [Scherminstellingen](Display-Settings.nl.md#local-settings-access).

> [!IMPORTANT]
> Keur alleen displays goed die je zelf hebt ingesteld. Een display dat inlogt met een bekende ID maar zonder de juiste sleutel, wordt tegengehouden en gemeld.

## Typische situaties

| Als … | dan … |
|---|---|
| een nieuw display inlogt | wacht het onder *Ontdekt* (geen apparaat, geen entiteiten, geen opdrachten) |
| je het met de wizard instelt | worden sleutel en token vooraf toegekend, geen extra goedkeuring |
| je zijn token intrekt (profiel › vernieuwingstokens) | wordt alleen dat display losgekoppeld |
| een bekende ID zonder sleutel inlogt | reparatie *„inloggen zonder geldige sleutel”*; het verbonden display blijft verbonden |
| je een display weigert | wordt het tot de herstart van Home Assistant niet opnieuw aangeboden |

## In detail

<details>
<summary>Home Assistant-gebruiker en tokens</summary>

- De integratie maakt en beheert **één HA-gebruiker „HA Panel”**.
- Elk display krijgt een **eigen vernieuwingstoken** `HA Panel: <display>` en haalt daarmee kortlevende toegangstokens via `/auth/token`.
- Ontbreekt de gebruiker, dan maakt de integratie hem opnieuw en verhuist de displays bij hun volgende inlog.

</details>

<details>
<summary>adb</summary>

- De integratie heeft een eigen adb-sleutel (`/config/.storage/hapanel_adbkey`), één keer bevestigd op het display
  („Altijd toestaan vanaf deze computer”).
- Tijdens normaal gebruik **zet de app adb uit**. De integratie opent het alleen als het nodig is en de app sluit het weer
  (terugval na 30 minuten zonder Home Assistant).
- De adb-status zie en schakel je onder **Systeem › Onderhoud op afstand**.
- adb dat met de hand is aangezet, sluit vanzelf weer na **adb sluit na** (standaard 60 minuten, 0 = blijft aan). De schakelaar toont het tijdstip in het attribuut *off_at*. Installaties en updates worden niet beïnvloed. Voor displays met een eigen adb-poort (andere app, bijv. Glassworks) geldt geen limiet.

</details>

<details>
<summary>App-pakketten en netwerk</summary>

- APK’s worden alleen geïnstalleerd als de SHA-256 in `hapanel.json` bij het bestand past, en alleen uit de ingestelde bron.
- De app gebruikt WebSocket en REST op dezelfde URL als de Home Assistant-frontend.
- Optionele internettoegang: foto’s voor de schermbeveiliging (Openverse, picsum, Pixabay met jouw sleutel) en weerfoto’s.

</details>
