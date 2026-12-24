# Dépannage

Cherchez votre problème ci-dessous. Chaque réponse commence par ce qu’il faut faire.

> [!TIP]
> Regardez d’abord **HA Panel › panneau › Système › Diagnostic › Autotest**, et **Système › Historique** pour voir ce que le panneau a fait et pourquoi.

> [!NOTE]
> Capteurs de diagnostic de l’écran : à partir de l’intégration 3.2.0 avec l’app 3.4 aussi **Stockage libre** et **Température CPU** (attribut *thermal_status* d’Android).

<details>
<summary>L’assistant dit que le panneau ne répond pas sur le port 5555</summary>

Activez adb comme décrit dans [Installation](Installation.md). Après une réinitialisation d’usine, il est de nouveau désactivé.

</details>

<details>
<summary>Une autre app utilise un autre port adb (p. ex. Glassworks : 5556)</summary>

Saisissez le port dans **HA Panel › écran › Système › Maintenance à distance › Port adb** (par défaut 5555). Installation, mises à jour et redémarrage l’utilisent ensuite. Pour un nouvel écran, saisissez-le à l’étape adb de l’assistant. Glassworks bloque 5555 ; activez l’adb réseau sur sa page de gestion (port 8099) sous *Security*, puis confirmez une fois « Autoriser le débogage USB ? » avec *Toujours autoriser*.

</details>

<details>
<summary>Réparation « autoriser l’accès adb sur le panneau »</summary>

Confirmez « Autoriser le débogage USB ? » avec *Toujours autoriser*. Pas de demande : lancez l’action **HA Panel: allow adb access**. Une mise à jour de l’app qui échoue avec « le débogage USB n'est pas autorisé » a la même cause : un écran peut oublier l’autorisation, p. ex. après une mise à jour du firmware.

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

Shelly Stargate applique encore ses propres réglages d’affichage en arrière-plan. Désactivez l’assombrissement et
l’extinction dans les réglages d’affichage de Stargate ; *Extinction automatique* et l’écran de veille de HA Panel
prennent le relais. HA Panel désactive aussi la mise en veille d’Android à chaque connexion du panneau.

</details>

<details>
<summary>Réparation thermostat « capteur injoignable en Bluetooth »</summary>

Le capteur est trop loin ou sa pile est vide ; entre-temps le panneau utilise la valeur de HA. Le panneau active le
Bluetooth lui-même et le redémarre quand Android cesse de scanner (au plus une fois par heure).

</details>

<details>
<summary>Une activité en direct a disparu après un balayage</summary>

Elle continue comme badge dans la rangée de badges (ou comme barre lumineuse si les badges en direct sont désactivés).
Maintenez le badge pour l’afficher à nouveau. Voir [Notifications](Notifications.md).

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
<summary>Signaler un problème</summary>

Téléchargez les diagnostics de l'écran et ouvrez un rapport de bug : [Signaler un problème](Reporting-Issues.md).

</details>
