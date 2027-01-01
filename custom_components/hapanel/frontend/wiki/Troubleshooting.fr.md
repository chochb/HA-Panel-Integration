# Dépannage

Cherchez votre problème ci-dessous. Chaque réponse commence par ce qu’il faut faire.

> [!TIP]
> Regardez d’abord **HA Panel › panneau › Système › Vérifier et signaler un problème › Autotest**, et **Système › Vérifier et signaler un problème › Historique** pour voir ce que le panneau a fait et pourquoi.

> [!NOTE]
> Capteurs de diagnostic de l’écran (page de l’appareil › Diagnostic) : charge système, mémoire, CPU/RAM de l’app ainsi que **Stockage libre** et **Température CPU** (attribut *thermal_status* : none, light, moderate, severe … fourni par Android). Un stockage plein ou un CPU chaud expliquent bien des écrans lents ou qui plantent.

<details>
<summary>L'écran perd la connexion encore et encore</summary>

Regardez sous *Paramètres › Système › Réparations* : à partir de 5 coupures en 24 heures, HA Panel indique la cause probable et quoi faire. Détails dans [Coupures de connexion](Connection-Drops.md).

</details>

<details>
<summary>L’assistant dit que le panneau ne répond pas sur le port 5555</summary>

Activez adb comme décrit dans [Installation](Installation.md). Après une réinitialisation d’usine, il est de nouveau désactivé.

</details>

<details>
<summary>Une autre app utilise un autre port adb (p. ex. Glassworks : 5556)</summary>

Saisissez le port dans **HA Panel › écran › Système › Maintenance à distance › Port adb** (par défaut 5555). Installation, mises à jour et redémarrage l’utilisent ensuite. Pour un nouvel écran, saisissez-le à l’étape adb de l’assistant. Glassworks bloque 5555 ; activez l’adb réseau sur sa page de gestion (port 8099) sous *Security*, puis confirmez une fois « Autoriser le débogage USB ? » avec *Toujours autoriser*.

</details>

<details>
<summary>L’appareil ESPHome de l’écran n’apparaît pas dans Home Assistant</summary>

Activez l’assistant vocal ou le proxy Bluetooth de l’écran : la connexion ESPHome (port 6053) ne tourne que tant que l’un des deux est actif. Home Assistant affiche alors l’écran sous *Paramètres › Appareils et services › Découverts*. Sinon (p. ex. mDNS bloqué entre réseaux), ajoutez-le à la main : *Ajouter une intégration › ESPHome*, hôte = adresse IP de l’écran, port 6053.

</details>

<details>
<summary>L’appareil ESPHome reste hors ligne : une autre app occupe le port 6053 (p. ex. Glassworks)</summary>

Une seule app peut servir le port 6053. Supprimez l’autre app ou désactivez sa partie ESPHome (Glassworks : annulez-le entièrement avec son installateur). HA Panel réessaie seul après 10 s puis jusqu’à toutes les 60 s ; une fois le port libre, inutile de redémarrer l’app.

</details>

<details>
<summary>Le satellite vocal est indisponible après un redémarrage de Home Assistant</summary>

ESPHome abandonne si l’écran répond trop lentement pendant le démarrage de Home Assistant. Rechargez l’entrée ESPHome de l’écran (*Paramètres › Appareils et services › ESPHome › ⋮ › Recharger*).

</details>

<details>
<summary>Après le passage à ESPHome, des ID d’entité finissent par _2/_3 ou le mot d’activation 2 est vide</summary>

Mettez à jour l’intégration : dès 3.2.2b2 les anciens ID d’entité reviennent au prochain démarrage de Home Assistant ; dès 3.2.2b3 les deux mots d’activation réglés dans HA Panel sont conservés et les autres entités ESPHome reçoivent le préfixe de HA Panel. Si le mot d’activation 2 reste vide, choisissez-le à nouveau sur l’appareil ESPHome. Les ID déjà pris restent tels quels ; renommez-les dans les paramètres de l’entité.

</details>

<details>
<summary>Journal : « …-assist_satellite already exists - ignoring »</summary>

Jusqu’à l’intégration 3.2.2, cela peut signifier un satellite mort : après le passage à ESPHome, le redémarrage suivant de l’app (par exemple une mise à jour) laisse une ancienne copie du satellite. L’écran entend le mot d’activation, mais Home Assistant ne lance rien et les annonces n’arrivent pas. Solution : redémarrer Home Assistant une fois. À partir de 3.2.2.1, l’intégration renomme les entités uniquement lorsque l’entrée ESPHome est déchargée, cela ne se produit plus.

</details>

<details>
<summary>Revenir à la voix via HA Panel (ou avant d’installer une intégration antérieure à 3.2.2)</summary>

Désactivez l’entrée ESPHome de l’écran (*Paramètres › Appareils et services › ESPHome › ⋮ › Désactiver*). HA Panel reprend ses entités satellite et assistant sous les anciens ID. Réactivez l’entrée pour repasser à ESPHome.

</details>

<details>
<summary>Réparation « autoriser l’accès adb sur le panneau »</summary>

Confirmez « Autoriser le débogage USB ? » avec *Toujours autoriser*. Pas de demande : lancez l’action **HA Panel: Autoriser l'accès adb**. Une mise à jour de l’app qui échoue avec « le débogage USB n'est pas autorisé » a la même cause : un écran peut oublier l’autorisation, p. ex. après une mise à jour du firmware. Lors d’une mise à jour de l’app ou d’un basculement, HA Panel attend jusqu’à 60 s que vous touchiez *Autoriser* et affiche la réparation correspondante.

</details>

<details>
<summary>« &lt;panneau&gt; veut se connecter » après réinstallation de l’app</summary>

Normal : la nouvelle installation a une nouvelle clé. Approuvez-la.

</details>

<details>
<summary>Réparation « Tableau de bord … non pris en charge »</summary>

Le tableau de bord utilise des cartes ou options que l’app ne dessine pas. Remplacez-les (p. ex. par des tuiles),
supprimez-les ou ignorez le problème. Voir [Cartes prises en charge](Cards.md) et [Contribuer des cartes](Contributing-Cards.md).

</details>

<details>
<summary>Le panneau affiche l’app Shelly après un redémarrage</summary>

Barre latérale › Système : vérifiez s’il est réglé sur Stargate, puis *Passer à HA Panel*.

</details>

<details>
<summary>Un écran Shelly s’assombrit après quelques secondes ou devient noir tout seul</summary>

Shelly Stargate est une app système protégée qui continue de tourner en arrière-plan et applique ses propres réglages d’affichage.
HA Panel désactive à chaque connexion du panneau la luminosité automatique, l’assombrissement automatique et le réveil
par radar de Stargate (Shelly RPC), et les rétablit quand vous revenez à Stargate. Il désactive aussi une seule fois,
après l’installation ou le passage à HA Panel, la mise en veille d’Android (les anciennes valeurs sont conservées et
remises au retour à Stargate ou à la désinstallation). *Écran éteint automatiquement* et l’écran de veille de HA Panel prennent le relais.

</details>

<details>
<summary>Réparation thermostat « capteur injoignable en Bluetooth »</summary>

Le capteur est trop loin ou sa pile est vide ; entre-temps le panneau utilise la valeur de HA. Le panneau active le
Bluetooth lui-même et le redémarre quand Android cesse de scanner (au plus une fois par heure).

</details>

<details>
<summary>Une activité en direct a disparu après un balayage</summary>

Elle continue comme badge dans la rangée de badges (ou comme barre lumineuse si les badges en direct sont désactivés).
Touchez le badge pour l’afficher à nouveau. Voir [Notifications](Notifications.md).

</details>

<details>
<summary>Une mise à jour de l’app échoue ou n’est pas proposée</summary>

Vérifiez qu’adb peut être activé (barre latérale › Système) et l’URL de la source de l’app dans les options de
l’intégration. Les bêtas ne viennent qu’avec le canal *Bêta* ([Canal bêta](Beta-Channel.md)).

</details>

<details>
<summary>Le panneau s’appelle « Pegasus », « Jenna » ou « Blake »</summary>

Ce sont des noms de code Android. HA Panel renomme ces appareils avec le nom du modèle ; mettez l’intégration à jour.

</details>

<details>
<summary>L'écran affiche Stargate (ou une autre app) au lieu de HA Panel</summary>

Certaines applications arrêtent HA Panel de l'extérieur – Shelly Stargate l'a fait sur un Wall Display XL après une mise à jour depuis le cloud Shelly. Android ne relance alors pas HA Panel de lui-même. HA Panel le détecte : si un écran reste déconnecté et que l'application ne tourne plus, il la relance via adb réseau (après 2, 7 et 22 minutes) et affiche la réparation *HA Panel redémarré*. Si adb n'est pas joignable, la réparation *HA Panel ne fonctionne pas* apparaît : lancez HA Panel sur l'écran et laissez adb réseau activé. Elle lance aussi l'application après chaque mise à jour de l'application et ramène HA Panel au premier plan si l'application ne tourne qu'en arrière-plan alors qu'une autre application (p. ex. les paramètres Android ou Stargate) est devant. L'adb réseau reste aussi activé tant que l'application ne prouve pas qu'elle démarre seule au démarrage de l'écran (certains écrans comme le X2 le bloquent) ; sinon rien ne pourrait relancer HA Panel après une coupure de courant. Depuis l'intégration 3.2.8, à chaque connexion de l'écran (au plus toutes les 6 heures), elle redéfinit aussi HA Panel comme écran d'accueil et le réinscrit dans la liste de démarrage automatique du fabricant ; l'état trouvé figure dans le fichier de diagnostic sous start_check.

</details>

<details>
<summary>Signaler un problème</summary>

Téléchargez les diagnostics de l'écran et ouvrez un rapport de bug : [Signaler un problème](Reporting-Issues.md).

</details>
