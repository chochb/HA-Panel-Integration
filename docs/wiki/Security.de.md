# Sicherheit

HA Panel nutzt einen eigenen eingeschränkten Home-Assistant-Benutzer, einen Schlüssel je Display und adb nur, solange es gebraucht wird.

![Sicherheitsebenen](../images/wiki/security-layers.svg)

## Auf einen Blick

1. **HA-Benutzer „HA Panel“:** normaler Benutzer (kein Admin), nur lokale Anmeldung. Jedes Display hat sein eigenes Token.
2. **Freigabe:** ein unbekanntes Display bekommt nichts, bis du es unter *Entdeckt* freigibst.
3. **Schlüssel:** jedes freigegebene Display bekommt einen Zufallsschlüssel; Home Assistant speichert nur dessen SHA-256.
4. **adb:** im Normalbetrieb aus; nur für Installationen, Updates und Fernwartung offen.
5. **Netzwerk:** die App spricht nur mit deinem Home Assistant. Internet nur für Foto- und Wetterfunktionen, die du einschaltest.
6. **Lokale Einstellungen:** auf Wunsch am Display gesperrt (nur ohne Verbindung, mit PIN oder nie), siehe [Display-Einstellungen](Display-Settings.de.md#zugriff-auf-die-einstellungen-am-display).

> [!IMPORTANT]
> Gib nur Displays frei, die du selbst eingerichtet hast. Ein Display, das sich mit bekannter ID, aber ohne richtigen Schlüssel anmeldet, wird zurückgehalten und gemeldet.

## Typische Fälle

| Wenn … | dann … |
|---|---|
| sich ein neues Display anmeldet | wartet es unter *Entdeckt* (kein Gerät, keine Entitäten, keine Befehle) |
| du es mit dem Assistenten einrichtest | werden Schlüssel und Token vorab vergeben, keine extra Freigabe |
| du sein Token widerrufst (Profil › Aktualisierungstokens) | wird nur dieses Display getrennt |
| sich eine bekannte ID ohne Schlüssel anmeldet | Reparatur *„Anmeldung ohne gültigen Schlüssel“*; das verbundene Display bleibt verbunden |
| du ein Display ablehnst | wird es bis zum Neustart von Home Assistant nicht wieder angeboten |

<details>
<summary>Home-Assistant-Benutzer und Tokens</summary>

- Die Integration legt **einen HA-Benutzer „HA Panel“** an und verwaltet ihn.
- Jedes Display bekommt sein **eigenes Aktualisierungstoken** `HA Panel: <Display>` und holt damit kurzlebige Zugriffstokens über `/auth/token`.
- Fehlt der Benutzer, legt die Integration ihn neu an und zieht die Displays bei ihrer nächsten Anmeldung um.

</details>

<details>
<summary>adb</summary>

- Die Integration hat einen eigenen adb-Schlüssel (`/config/.storage/hapanel_adbkey`), einmal am Display bestätigt
  („Von diesem Computer immer zulassen“).
- Im Normalbetrieb **schaltet die App adb aus**. Die Integration öffnet es nur bei Bedarf, die App schließt es wieder
  (Rückfall nach 30 Minuten ohne Home Assistant).
- Den adb-Zustand siehst und schaltest du unter **System › Fernwartung**.
- Ab Integration 3.2.0b1 schließt ein von Hand eingeschaltetes adb nach **adb schließt nach** von selbst wieder (Standard 60 Minuten, 0 = bleibt an). Der Schalter zeigt die Zeit im Attribut *off_at*. Installationen und Updates sind davon nicht betroffen. Für Displays mit eigenem adb-Port (andere App, z. B. Glassworks) gilt keine Frist.

</details>

<details>
<summary>App-Pakete und Netzwerk</summary>

- APKs werden nur installiert, wenn die SHA-256 in `hapanel.json` zur Datei passt, und nur aus der eingestellten Quelle.
- Die App nutzt WebSocket und REST unter derselben URL wie das Home-Assistant-Frontend.
- Optionaler Internetzugriff: Schoner-Fotos (Openverse, picsum, Pixabay mit deinem Schlüssel) und Wetterfotos.

</details>
