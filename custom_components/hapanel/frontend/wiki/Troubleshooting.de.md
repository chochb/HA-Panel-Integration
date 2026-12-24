# Fehlersuche

Such dein Problem unten. Jede Antwort beginnt mit dem, was zu tun ist.

> [!TIP]
> Schau zuerst in **HA Panel › Display › System › Diagnose › Selbsttest** und unter **System › Verlauf**, was das Display getan hat und warum.

> [!NOTE]
> Diagnose-Sensoren des Displays (Geräteseite › Diagnose): Systemlast, Speicher, App-CPU/-RAM und ab Integration 3.2.0 mit App 3.4 **Speicher frei** und **CPU-Temperatur** (Attribut *thermal_status*: none, light, moderate, severe … von Android). Ein voller Speicher oder eine heiße CPU erklären viele langsame oder abstürzende Displays.

<details>
<summary>Der Assistent sagt, das Display antwortet nicht auf Port 5555</summary>

adb wie unter [Installation](Installation.md) einschalten. Nach einem Werksreset ist es wieder aus.

</details>

<details>
<summary>Eine andere App nutzt einen anderen adb-Port (z. B. Glassworks: 5556)</summary>

Port unter **HA Panel › Display › System › Fernwartung › adb-Port** eintragen (Standard 5555). Installation, Updates und Neustart nutzen ihn dann. Beim Einrichten eines neuen Displays im adb-Schritt des Assistenten eintragen. Glassworks sperrt 5555; Netzwerk-adb auf seiner Verwaltungsseite (Port 8099) unter *Security* einschalten, dann „USB-Debugging zulassen?“ einmal mit *Immer zulassen* bestätigen.

</details>

<details>
<summary>Reparatur „adb-Zugriff am Display erlauben“</summary>

„USB-Debugging zulassen?“ mit *Immer zulassen* bestätigen. Kommt keine Abfrage: Aktion **HA Panel: adb-Zugriff erlauben** ausführen. Scheitert ein App-Update mit „USB-Debugging ist am Display nicht freigegeben“, ist das dieselbe Ursache: Displays können die Freigabe vergessen, z. B. nach einem Firmware-Update.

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
Ab Integration 3.0.1 schaltet HA Panel bei jeder Verbindung Stargates automatische Helligkeit, das automatische Dimmen
und das Wecken per Radar ab (Shelly-RPC) und stellt sie beim Zurückwechseln zu Stargate wieder her. Außerdem schaltet
es Androids eigenes Bildschirm-Timeout ab. *Automatisch ausschalten* und der Schoner von HA Panel übernehmen.

</details>

<details>
<summary>Thermostat-Reparatur „Sensor per Bluetooth nicht erreichbar“</summary>

Der Sensor ist zu weit weg oder sein Akku leer; bis dahin nutzt das Display den Wert aus HA. Das Display schaltet
Bluetooth selbst ein und startet es neu, wenn Android nicht mehr scannt (höchstens stündlich).

</details>

<details>
<summary>Eine Live-Aktivität ist nach dem Wischen verschwunden</summary>

Sie läuft als Badge in der Badge-Reihe weiter (oder als Leuchtleiste, wenn Live-Badges aus sind). Badge halten, um sie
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
<summary>Fehler melden</summary>

Diagnose des Displays herunterladen und eine Fehlermeldung anlegen: [Fehler melden](Reporting-Issues.md).

</details>
