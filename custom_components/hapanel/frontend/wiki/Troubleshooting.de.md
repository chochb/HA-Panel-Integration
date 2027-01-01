# Fehlersuche

Such dein Problem unten. Jede Antwort beginnt mit dem, was zu tun ist.

> [!TIP]
> Schau zuerst in **HA Panel › Display › System › Prüfen und Fehler melden › Selbsttest** und unter **System › Prüfen und Fehler melden › Verlauf**, was das Display getan hat und warum.

> [!NOTE]
> Diagnose-Sensoren des Displays (Geräteseite › Diagnose): Systemlast, Speicher, App-CPU/-RAM und **Speicher frei** und **CPU-Temperatur** (Attribut *thermal_status*: none, light, moderate, severe … von Android). Ein voller Speicher oder eine heiße CPU erklären viele langsame oder abstürzende Displays.

<details>
<summary>Das Display verliert immer wieder die Verbindung</summary>

Unter *Einstellungen › System › Reparaturen* nachsehen: ab 5 Abbrüchen in 24 Stunden nennt HA Panel die wahrscheinliche Ursache und was zu tun ist. Details in [Verbindungsabbrüche](Connection-Drops.md).

</details>

<details>
<summary>Der Assistent sagt, das Display antwortet nicht auf Port 5555</summary>

adb wie unter [Installation](Installation.md) einschalten. Nach einem Werksreset ist es wieder aus.

</details>

<details>
<summary>Eine andere App nutzt einen anderen adb-Port (z. B. Glassworks: 5556)</summary>

Port unter **HA Panel › Display › System › Fernwartung › adb-Port** eintragen (Standard 5555). Installation, Updates und Neustart nutzen ihn dann. Beim Einrichten eines neuen Displays im adb-Schritt des Assistenten eintragen. Glassworks sperrt 5555; Netzwerk-adb auf seiner Verwaltungsseite (Port 8099) unter *Security* einschalten, dann „USB-Debugging zulassen?“ einmal mit *Immer zulassen* bestätigen.

</details>

<details>
<summary>Das ESPHome-Gerät des Displays taucht in Home Assistant nicht auf</summary>

Sprachassistent oder Bluetooth-Proxy des Displays einschalten: Die ESPHome-Verbindung (Port 6053) läuft nur, solange eins davon an ist. Home Assistant zeigt das Display dann unter *Einstellungen › Geräte & Dienste › Entdeckt*. Kommt es nicht (z. B. mDNS zwischen Netzen gesperrt), von Hand hinzufügen: *Integration hinzufügen › ESPHome*, Host = IP-Adresse des Displays, Port 6053.

</details>

<details>
<summary>Das ESPHome-Gerät bleibt offline: eine andere App belegt Port 6053 (z. B. Glassworks)</summary>

Port 6053 kann nur eine App bedienen. Die andere App entfernen oder ihren ESPHome-Teil abschalten (Glassworks: mit seinem Installer vollständig rückgängig machen). HA Panel versucht es nach 10 s und dann bis zu alle 60 s von selbst erneut; ist der Port frei, ist kein App-Neustart nötig.

</details>

<details>
<summary>Der Sprach-Satellit ist nach einem Home-Assistant-Neustart nicht verfügbar</summary>

ESPHome gibt auf, wenn das Display beim Start von Home Assistant zu langsam antwortet. Den ESPHome-Eintrag des Displays neu laden (*Einstellungen › Geräte & Dienste › ESPHome › ⋮ › Neu laden*).

</details>

<details>
<summary>Nach dem Umzug auf ESPHome enden Entitäts-IDs auf _2/_3 oder Aktivwort 2 ist leer</summary>

Integration aktualisieren: Ab 3.2.2b2 kommen die alten Entitäts-IDs beim nächsten Home-Assistant-Start zurück; ab 3.2.2b3 bleiben beide in HA Panel gesetzten Aktivwörter erhalten und die übrigen ESPHome-Entitäten bekommen das HA-Panel-Präfix. Ist Aktivwort 2 weiter leer, am ESPHome-Gerät neu wählen. Schon vergebene Entitäts-IDs bleiben unangetastet; sie in den Entitätseinstellungen umbenennen.

</details>

<details>
<summary>Log: „…-assist_satellite already exists - ignoring“</summary>

Bis Integration 3.2.2 kann das einen toten Satelliten bedeuten: Nach dem Umzug auf ESPHome bleibt beim nächsten App-Neustart (z. B. App-Update) eine alte Kopie des Satelliten stehen. Das Display hört das Aktivwort, aber Home Assistant startet nichts und Ansagen kommen nicht an. Abhilfe: Home Assistant einmal neu starten. Ab 3.2.2.1 benennt die Integration die Entitäten nur bei entladenem ESPHome-Eintrag um, dann passiert das nicht mehr.

</details>

<details>
<summary>Zurück zur Sprache über HA Panel (oder vor einer Integration älter als 3.2.2)</summary>

Den ESPHome-Eintrag des Displays deaktivieren (*Einstellungen › Geräte & Dienste › ESPHome › ⋮ › Deaktivieren*). HA Panel übernimmt Satellit und Assistent-Entitäten wieder unter den alten Entitäts-IDs. Eintrag wieder aktivieren, um zurück auf ESPHome zu gehen.

</details>

<details>
<summary>Reparatur „adb-Zugriff am Display erlauben“</summary>

„USB-Debugging zulassen?“ mit *Immer zulassen* bestätigen. Kommt keine Abfrage: Aktion **HA Panel: adb-Zugriff erlauben** ausführen. Scheitert ein App-Update mit „USB-Debugging ist am Display nicht freigegeben“, ist das dieselbe Ursache: Displays können die Freigabe vergessen, z. B. nach einem Firmware-Update. Bei App-Update oder Umschalten wartet HA Panel bis zu 60 s auf dein *Zulassen* und zeigt die passende Reparatur.

</details>

<details>
<summary>„&lt;Display&gt; möchte sich verbinden“ nach Neuinstallation der App</summary>

Erwartet: die neue Installation hat einen neuen Schlüssel. Freigeben.

</details>

<details>
<summary>Reparatur „Dashboard … nicht unterstützt“</summary>

Das Dashboard nutzt Karten oder Optionen, die die App nicht zeichnet. Ersetzen (z. B. durch Kacheln), entfernen oder
den Befund ignorieren. Siehe [Unterstützte Karten](Cards.md) und [Karten beitragen](Contributing-Cards.md).

</details>

<details>
<summary>Das Display zeigt nach einem Neustart die Shelly-App</summary>

Seitenleiste › System: prüfen, ob es auf Stargate steht, dann *Zu HA Panel wechseln*.

</details>

<details>
<summary>Ein Shelly-Display dimmt nach wenigen Sekunden oder wird von selbst schwarz</summary>

Shelly Stargate läuft als geschützte System-App im Hintergrund weiter und wendet seine eigenen Display-Einstellungen an.
HA Panel schaltet bei jeder Verbindung Stargates automatische Helligkeit, das automatische Dimmen
und das Wecken per Radar ab (Shelly-RPC) und stellt sie beim Zurückwechseln zu Stargate wieder her. Androids eigenes
Bildschirm-Timeout schaltet es einmalig nach der Installation bzw. dem Wechsel zu HA Panel ab (die alten Werte bleiben
gespeichert und kommen beim Zurückwechseln oder Deinstallieren zurück). *Bildschirm automatisch aus* und der Schoner von HA Panel übernehmen.

</details>

<details>
<summary>Thermostat-Reparatur „Sensor per Bluetooth nicht erreichbar“</summary>

Der Sensor ist zu weit weg oder sein Akku leer; bis dahin nutzt das Display den Wert aus HA. Das Display schaltet
Bluetooth selbst ein und startet es neu, wenn Android nicht mehr scannt (höchstens stündlich).

</details>

<details>
<summary>Eine Live-Aktivität ist nach dem Wischen verschwunden</summary>

Sie läuft als Badge in der Badge-Reihe weiter (oder als Leuchtleiste, wenn Live-Badges aus sind). Badge antippen, um sie
wieder zu zeigen. Siehe [Mitteilungen](Notifications.md).

</details>

<details>
<summary>Ein App-Update scheitert oder wird nicht angeboten</summary>

Prüfen, ob adb eingeschaltet werden kann (Seitenleiste › System), und die App-Quelle in den Integrationsoptionen.
Betas gibt es nur mit Update-Kanal *Beta* ([Beta-Kanal](Beta-Channel.md)).

</details>

<details>
<summary>Das Display heißt „Pegasus“, „Jenna“ oder „Blake“</summary>

Das sind Android-Codenamen. HA Panel benennt solche Geräte in den Modellnamen um; Integration aktualisieren.

</details>

<details>
<summary>Das Display zeigt Stargate (oder eine andere App) statt HA Panel</summary>

Manche Apps beenden HA Panel von außen – Shelly Stargate tat das an einem Wall Display XL nach einem Update aus der Shelly-Cloud. Android startet HA Panel dann nicht von selbst neu. HA Panel merkt das: Bleibt ein Display getrennt und läuft die App nicht mehr, startet es sie per Netz-adb wieder (nach 2, 7 und 22 Minuten) und zeigt die Reparatur *HA Panel neu gestartet*. Ist adb nicht erreichbar, erscheint die Reparatur *HA Panel läuft nicht*: HA Panel am Display starten und Netz-adb eingeschaltet lassen. Sie startet die App außerdem nach jedem App-Update selbst und holt HA Panel nach vorn, wenn die App nur im Hintergrund läuft und eine andere App (z. B. Android-Einstellungen oder Stargate) vorn ist. Netz-adb bleibt außerdem an, solange die App nicht nachweist, dass sie sich nach dem Hochfahren selbst startet (manche Displays wie das X2 blockieren das); sonst könnte nach einem Stromausfall nichts HA Panel zurückholen. Ab Integration 3.2.8 setzt sie dann beim Verbinden (höchstens alle 6 Stunden) außerdem HA Panel wieder als Startbildschirm und trägt es erneut in die Autostart-Liste des Herstellers ein; den vorgefundenen Stand zeigt das Diagnosepaket unter start_check.

</details>

<details>
<summary>Fehler melden</summary>

Diagnose des Displays herunterladen und eine Fehlermeldung anlegen: [Fehler melden](Reporting-Issues.md).

</details>
