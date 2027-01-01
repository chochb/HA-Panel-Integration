# Fonctions

Ce que l’écran apporte en plus du tableau de bord : matériel (relais, capteurs, boutons), assistant vocal, proxy Bluetooth et caméra.

## Mise en place

![Zone Matériel dans HA Panel](../images/wiki/hardware-setup.fr.jpg)

1. **HA Panel** › écran › zone **Matériel et présence**, cartes *Relais et entrées*, *Capteurs et caméra*, *Bluetooth*.
2. **Relais et entrées** : désactiver ce qui n’est pas branché ; ses entités disparaissent.
3. **Capteurs et caméra** : lumière, proximité, température (avec correction), caméra sur les tablettes.
4. **Bluetooth** : proxy Bluetooth ; ajouter ensuite l’appareil ESPHome que HA découvre.
5. **Lecteur de musique (Sendspin)** : l’écran devient un lecteur dans Music Assistant.

![Zone Assistant vocal dans HA Panel](../images/wiki/voice-setup.fr.jpg)

1. **HA Panel** › écran › zone **Assistant vocal**.
2. **Général** : l’activer ; la configuration de Home Assistant s’ouvre (assistant, voix, test du mot d’activation). Choisir le **Mot d’activation** et, en option, un **Deuxième mot d'activation**.
3. **Détection** : sensibilité et son quand le mot d’activation est entendu (**Écouter** le joue). **Son après la parole** (désactivé par défaut) joue un son court sur l’écran dès que vous avez fini de parler, pour savoir que l’assistant travaille.

## Cas typiques

| Je veux … | Réglage |
|---|---|
| que la température intégrée corresponde à mon thermomètre | **Correction de température** sous *Capteurs*, p. ex. −3,5 °C |
| que l’entrée SW commute le relais 1 | zone *Gestes et boutons* › entrée › *Basculer l’entité* |
| qu’une LED d’un bouton du XL montre l’alarme armée | commuter *LED du bouton n* dans une automatisation |
| que la voix ne réagisse pas la nuit | *En pause*, idéalement dans le mode *Sommeil* |
| réponses et minuteurs sur un haut-parleur (HomePod, Sonos, Music Assistant) | carte *Sortie* : **Haut-parleur**, puis *Réponses vocales et annonces* ; carte *Minuteur* : *Fin du minuteur sur* |
| entendre que ma phrase est arrivée pendant que la réponse se fait attendre (surtout avec une enceinte) | **Son après la parole** (carte *Détection*) ; il vient toujours de l’écran |
| trop souvent « aucun texte reconnu » | **Volume du micro** 2× à 4× (carte *Microphone*) |
| que les réponses commencent plus tôt | un assistant qui diffuse en continu (LLM + TTS en streaming, p. ex. HA Cloud ou Piper) |
| « Mets un minuteur pâtes de 8 minutes » | fonctionne dès que la voix est activée, voir [Minuteurs](Notifications.fr.md#timers) |

## En détail

<!-- help:hardware -->
<details><summary>Matériel</summary>
<a id="hardware"></a>

Le matériel désactivé n’est plus lu et ses entités disparaissent de HA : moins de charge et moins de désordre. Un relais utilisé par le thermostat reste verrouillé. Chaque ligne indique à quoi sert la fonction en ce moment (p. ex. le capteur de lumière règle la luminosité, touches attribuées).

Les lignes affichées dépendent de l’appareil : les écrans Shelly ont relais, entrée et capteurs (X1 sans proximité, X2 un relais) ; NSPanel Pro Gen1 lumière et proximité, Gen2 en plus 2 relais ; tablettes lumière, proximité et caméra.

**Correction de température** : l’écran chauffe lui-même, le capteur intégré indique souvent trop chaud (X2 environ 3 à 4 °C). Saisir l’écart avec un thermomètre de référence ; HA, l’écran et le thermostat utilisent la valeur corrigée.

**Caméra (mouvement)** : la caméra frontale détecte le mouvement sur l’écran même, sans enregistrer ni envoyer d’images. HA reçoit seulement mouvement oui/non ; elle réveille comme la proximité.

</details>
<!-- /help:hardware -->

<!-- help:voice -->
<details><summary>Assistant vocal</summary>
<a id="voice"></a>

L’écran écoute localement le mot d’activation, puis envoie la parole à HA Assist (Paramètres › Assistants vocaux). L’entité *Assistant* de l’écran choisit quel assistant répond.

Une sensibilité plus haute entend une voix plus faible ou plus lointaine, mais se déclenche plus souvent par erreur. *En pause* arrête l’écoute, le son et la lueur sans désactiver la voix ; annonces et minuteurs continuent.

**Haut-parleur** (carte *Sortie*) : réponses vocales et annonces sur un lecteur multimédia au lieu de l’écran, ou en plus. Les questions de suivi fonctionnent : l’écran réécoute dès que le haut-parleur a fini. Vaut pour la voix via HA Panel et via ESPHome. Si le haut-parleur est indisponible, l’écran joue la réponse lui-même. Sur les lecteurs Music Assistant, le **carillon d'annonce** (environ 2 s) peut être désactivé, entièrement avec *Jamais* ou avec *Pas pour les réponses vocales* pour les seules réponses vocales : les réponses commencent alors plus tôt, les annonces gardent leur carillon. La fin des minuteurs a sa propre ligne *Carillon avant la fin du minuteur* dans la carte *Minuteur*.

</details>
<!-- /help:voice -->

<details>
<summary>Deuxième mot d’activation, mots personnalisés</summary>

Le **Deuxième mot d'activation** a sa propre sensibilité, son, volume et couleur ; l’entité **Assistant 2** choisit son assistant (comme Voice PE). Les deux sont actifs en même temps ; les questions de suivi restent avec le mot qui a commencé.

**Mot d'activation personnalisé** : l’adresse d’un modèle microWakeWord v2 (manifeste `.json` avec le `.tflite` à côté), p. ex. fichiers dans `/config/www/wakewords/` et l’adresse `/local/wakewords/hey_aether.json`. L’écran le télécharge et le vérifie une fois. S’il ne peut pas être chargé, l’écran utilise *Okay Nabu* et HA affiche une réparation. Avec la voix via ESPHome, les mots personnalisés viennent de `/config/custom_wake_words/`.

</details>

<details>
<summary>Microphone, indication visuelle</summary>

**Microphone** : Home Assistant peut traiter l’audio avant la reconnaissance, comme sur les satellites ESPHome : **Gain automatique** (0–31 dB), **Suppression du bruit** et **Volume du micro** (Par défaut, 2× … 10×). Si la voix est trop faible, augmenter d’abord le volume (2× à 4×) ; trop sature. Tout est désactivé par défaut, pour les deux mots d’activation.

**Indication visuelle** (désactivée par défaut) : **Bord lumineux**, **Bulle** ou **Les deux**, dans la couleur de votre choix ; montre l’écoute, la réflexion, la réponse et les erreurs, aussi au-dessus de l’économiseur d’écran.

</details>

<details>
<summary>Voix via ESPHome</summary>

Avec l’assistant vocal activé, l’écran est aussi un appareil ESPHome (le même que pour le proxy Bluetooth). Dès que HA l’a ajouté sous *Paramètres › Appareils et services › ESPHome*, la voix fonctionne de la manière ESPHome standard, comme sur Voice PE : l’appareil ESPHome reçoit le satellite, les mots d’activation 1 et 2, les assistants 1 et 2, la détection de fin de parole et la liste des minuteurs.

HA Panel bascule tout seul : son propre satellite et ses entités assistant sont supprimés et leurs identifiants passent aux entités ESPHome (les automatisations continuent de fonctionner), mots d’activation et assistants sont repris, et un mot personnalisé est copié dans `/config/custom_wake_words/` (une réparation demande un redémarrage). Son, indication et microphone restent dans HA Panel ; **Ouvrir l'appareil ESPHome** mène au reste. Pour revenir, désactiver l’entrée ESPHome.

**Vérification du mot d’activation** (Home Assistant 2026.12, *Paramètres › Système › Labs › Next-generation voice*) : l’écran envoie les dernières 1,5 s d’audio ; carillon et lueur ne viennent qu’une fois le mot accepté par HA. Fonctionne quand chaque mot choisi a un vérificateur (*Okay Nabu*, *Hey Jarvis*, *Hey Mycroft*). Merci à @slawekwawrzyniak-glitch ([#85](https://github.com/chochb/HA-Panel/pull/85)).

</details>

<details>
<summary>LED des boutons (Wall Display XL)</summary>

Chacun des quatre boutons a une LED, *LED du bouton 1* … *LED du bouton 4* (de haut en bas), comme interrupteurs dans HA, p. ex. pour montrer qu’une lumière ou l’alarme est active.

</details>

<details><summary>Lecteur de musique (Sendspin)</summary>

Depuis l’app 3.4.11b2 et l’intégration 3.3.3b3, l’écran peut lire la musique de [Music Assistant](https://www.music-assistant.io/) comme lecteur **Sendspin**, en synchronisation avec vos autres lecteurs Sendspin.

1. **HA Panel** › écran › zone **Matériel et présence** › carte *Lecteur de musique (Sendspin)* › **Lecteur de musique** activé.
2. L’écran trouve Music Assistant tout seul. Sinon, saisissez l’adresse sous **Serveur**, p. ex. `192.168.1.5:8927`.
3. **Appairage :** dans Music Assistant, choisissez *Appairer* sur le nouveau lecteur et saisissez le **jeton d’appairage** affiché sur la carte (bouton *Copier*). Ou activez **Autoriser sans appairage** : tout serveur Sendspin du réseau pourra utiliser l’écran.
4. Le lecteur apparaît dans Music Assistant (et comme `media_player` dans HA) avec le nom de l’écran.

Pendant que l’assistant vocal écoute ou répond, la musique est coupée puis revient. Le lecteur utilise peu de mémoire (environ 17 Mo de plus au repos) et ne garde pas le focus audio tant que rien ne joue. État sur l’écran : *Réglages › Connexion › Lecteur de musique*.

</details>
