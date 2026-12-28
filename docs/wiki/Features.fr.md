# Fonctions

Ce que l'écran apporte en plus du tableau de bord : matériel, assistant vocal, proxy Bluetooth et caméra.

## Configuration

1. Ouvrez **HA Panel** dans la barre latérale, choisissez l'écran, section **Matériel**.
2. Désactivez ce dont vous n'avez pas besoin ; ses entités disparaissent.

<!-- help:hardware -->
<a id="hardware"></a>

## Matériel

Le matériel désactivé n’est plus lu et ses entités disparaissent de HA, ce qui réduit la charge et simplifie l’affichage.

Un relais utilisé par le thermostat reste verrouillé. Le proxy Bluetooth transmet les paquets à HA via ESPHome ; l’ajouter ensuite dans les appareils découverts.

Caméra (mouvement) : la caméra frontale détecte le mouvement sur l'écran lui-même, sans enregistrer ni envoyer d'images. HA reçoit seulement mouvement oui/non ; elle réveille comme la proximité.

Les lignes affichées dépendent de l'appareil : les écrans Shelly ont relais, entrée et capteurs (le X1 sans proximité ; le X2 a un relais, à partir de l'app 3.4 seul le relais 1 apparaît) ; NSPanel Pro Gen1 seulement lumière et proximité, Gen2 en plus 2 relais ; les tablettes lumière, proximité et caméra.

**Correction de température** (sous Capteurs, à partir de l'intégration 3.1.1b6 et de l'app 3.3.2b7) : l'écran chauffe lui-même (électronique, rétroéclairage), le capteur intégré mesure donc souvent trop chaud, sur le X2 d'environ 3 à 4 °C. Saisissez l'écart avec un thermomètre de référence, p. ex. −3,5 °C (−10 à +10 °C, pas de 0,1). L'écran l'applique lui-même : le capteur de température dans HA, l'écran et un thermostat utilisant le capteur de l'écran voient la même valeur, aussi sans HA. Disponible comme entité de l'appareil via l'icône en forme d'œil.

**LED des boutons** (Wall Display XL, à partir de l’intégration 3.2.0 et de l’app 3.4) : chacun des quatre boutons a une LED, de haut en bas *LED du bouton 1* … *LED du bouton 4*, comme interrupteurs dans HA. Par exemple pour montrer qu’une lumière ou l’alarme est allumée.

<!-- /help:hardware -->

<!-- help:voice -->
<a id="voice"></a>

## Assistant vocal

Le panneau détecte localement le mot d’activation, puis transmet la parole à Assist dans HA (Paramètres › Assistants vocaux). L’entité Assistant du panneau choisit l’assistant qui répond.

**Configurer dans Home Assistant** : juste après l’activation, l’assistant de configuration de Home Assistant pour satellites vocaux s’ouvre (tester le mot d’activation, choisir l’assistant et la voix), comme *Configurer l’assistant vocal* sur la page de l’appareil. Plus tard via **Configurer …** dans la carte. Si la boîte de dialogue n’est pas encore chargée, la page de l’appareil s’ouvre.

Une sensibilité élevée détecte une voix plus faible ou plus éloignée, mais augmente les activations accidentelles.

**Son** : un bref signal quand le mot d’activation est détecté (plusieurs sons ou aucun), avec son propre volume ; **Écouter** le joue sur le panneau.

**Indication visuelle** (optionnelle, désactivée par défaut) : **Bord lumineux**, **Bulle** ou **Les deux**, dans la couleur de votre choix. Elle montre l’écoute, la réflexion, la réponse et les erreurs, aussi au-dessus de l’économiseur d’écran.

**En pause** : n’écoute pas le mot d’activation, aucun son, aucun halo, sans désactiver l’assistant vocal. Satellite, assistants et appareil ESPHome restent, la reprise ne relance aucune configuration ; annonces et minuteurs continuent. Prévu pour des modes comme *Do not disturb* (voir [Modes](Modes.fr.md)). Comme entité : interrupteur *Voix en pause* (icône œil).

Deuxième mot d’activation : choisissez un autre mot sous **Deuxième mot d'activation**. Il a sa propre sensibilité, son, volume et couleur, et l’entité **Assistant 2** choisit son assistant (comme Voice PE). Les deux mots sont actifs en même temps ; les questions de suivi restent liées au mot qui a lancé la conversation.

Réponses rapides : si l’assistant diffuse sa réponse en continu (agent de conversation LLM avec un moteur TTS compatible streaming, p. ex. Home Assistant Cloud ou Piper), l’écran commence à parler dès la première phrase au lieu d’attendre la réponse complète. Les autres assistants fonctionnent comme avant.

Mot d'activation personnalisé : sous **Mot d'activation personnalisé**, saisissez l'adresse d'un modèle microWakeWord v2, au même format qu'ESPHome : le manifeste (.json) avec le modèle .tflite à côté. Placez les deux fichiers p. ex. dans `/config/www/wakewords/` et saisissez `/local/wakewords/hey_aether.json` (une adresse http(s) complète fonctionne aussi). L'écran télécharge et vérifie le modèle une fois ; il apparaît ensuite sous le nom du manifeste comme mot 1 ou 2. S'il ne se charge pas, l'écran écoute le mot intégré (*Okay Nabu*, mot 2 désactivé) et Home Assistant affiche une réparation avec la raison. Nécessite l'app 3.3.9 ou plus récente. Avec la voix via ESPHome (voir *Via ESPHome* plus bas), les mots d’activation personnalisés viennent plutôt de `/config/custom_wake_words/` ; HA Panel y copie celui qui existe lors du passage.

**Microphone** (à partir de l’intégration 3.2.1b1, toute version de l’app) : si beaucoup de commandes se terminent par *« Aucun texte reconnu »*, le micro de l’écran est trop faible pour la reconnaissance vocale. Sous **Microphone**, Home Assistant traite le son avant la reconnaissance, avec les mêmes réglages que les satellites vocaux ESPHome : **Gain automatique** (0–31 dB, amplifie la voix faible), **Suppression du bruit** (désactivée à maximale, filtre ventilateurs ou bourdonnements) et **Volume du micro** (Standard, ×2 jusqu’à ×10 ; dans l’entité comme facteur 1–10). Si la voix est simplement trop faible, augmentez d’abord le volume du micro (p. ex. ×2 à ×4 ; cela a résolu Int#64) ; trop fort sature le son. Le gain automatique et la suppression du bruit peuvent aider en plus. Les trois sont désactivés par défaut et valent pour les deux mots d’activation. Ils existent aussi comme entités de l’écran (icône œil).

**Via ESPHome** (à partir de l'intégration 3.2.2 et de l'app 3.4.2) : avec l'assistant vocal activé, l'écran est aussi un appareil ESPHome (le même que pour le proxy Bluetooth, lié à l'appareil HA Panel par son adresse MAC). Dès que Home Assistant l'a ajouté sous *Paramètres › Appareils et services › ESPHome*, la voix passe par la voie standard ESPHome, comme sur Voice PE : l'appareil ESPHome reçoit le satellite, **Mot d'activation** 1 et 2, **Assistant** 1 et 2, la détection de fin de parole et la liste des minuteurs. Les mots d'activation personnalisés viennent alors de `/config/custom_wake_words/` (manifeste .json et .tflite du même nom, lus au démarrage de Home Assistant) et se choisissent comme les mots intégrés. HA Panel bascule tout seul : son satellite et ses entités assistant disparaissent et leurs ID d'entité passent aux entités ESPHome (les automatisations continuent), assistants et mots d'activation sont repris, la pièce passe à l'appareil ESPHome s'il n'en a pas, et un mot personnalisé de `/config/www` est copié dans `/config/custom_wake_words/` (une réparation demande un redémarrage). Les autres entités ESPHome (mots d'activation, détection de fin de parole, proxy Bluetooth, liste des minuteurs) reçoivent le même début d'ID d'entité que les entités HA Panel, et les mots d'activation réglés dans HA Panel sont conservés. Son, indication et micro restent dans cette carte ; **Ouvrir l'appareil ESPHome** mène au reste. L'appareil ESPHome a aussi l'interrupteur **Bluetooth proxy** et la carte **Configurer** de Home Assistant ; **Configurer** dans ses infos (et celles de l'appareil HA Panel) ouvre ce panneau avec l'écran. Pour revenir en arrière, désactivez l'entrée ESPHome : HA Panel reprend satellite et assistants sous les anciens ID d'entité. Faites-le avant d'installer une intégration antérieure à 3.2.2.

**Vérification du mot d'activation** (à partir de l'app 3.4.5 et de Home Assistant 2026.12, uniquement avec la voix via ESPHome) : quand Home Assistant vérifie le mot d'activation une seconde fois (Paramètres › Système › Labs › *Next-generation voice* ; HA installe pour cela l'app *Voice Support*), l'écran envoie aussi les 1,5 dernières secondes de son. Le son et le halo n'apparaissent qu'une fois le mot accepté par HA (en général après environ 0,4 s) ; si HA le refuse, l'écran continue d'écouter sans rien signaler. HA ne vérifie que si tous les mots d'activation choisis ont un vérificateur (actuellement *Okay Nabu*, *Hey Jarvis* et *Hey Mycroft*, pas les mots personnalisés) ; sinon rien ne change. Avec l'app 3.4.5, Home Assistant pouvait garder l'ancien état après un changement de mot d'activation (pas encore de vérification, ou **Mot d'activation 2** sur « aucun mot ») ; à partir de l'app 3.4.6, le changement s'applique tout de suite. Merci à @slawekwawrzyniak-glitch ([#85](https://github.com/chochb/HA-Panel/pull/85)).

**Minuteurs vocaux** (à partir de l’intégration 3.2.0 et de l’app 3.4) : dites p. ex. *« Mets un minuteur de 10 minutes »*. Les minuteurs en cours apparaissent comme activités en direct (à partir de l’app 3.4.6), comme celles du service de notification : barre sous l’en-tête ou badge en direct selon le réglage de l’écran (aussi sur l’économiseur), avec nom, compte à rebours et progression ; balayer la replie, le minuteur continue. À la fin d’un minuteur, l’intégration affiche une notification en direct sur cet écran (sans boutons ; la toucher ou la balayer la confirme sur tous les écrans) ; en option, le bord de l’écran pulse en orange. Toucher un minuteur en cours affiche *+5 min*, *Temps restant …*, *Pause*/*Reprendre* et *Arrêter* (app 3.4.6, intégration 3.2.7) ; le son de fin se règle par écran (désactivé, son système, alarme, sons du mot d’activation). Plus : [Notifications › Minuteurs vocaux](Notifications.md#voice-timers).

<!-- /help:voice -->
