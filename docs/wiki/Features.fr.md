# Fonctions

Ce que l'écran apporte en plus du tableau de bord : matériel, assistant vocal, proxy Bluetooth et caméra.

## Configuration

1. Ouvrez **HA Panel** dans la barre latérale, choisissez l'écran, section **Fonctions**.
2. Désactivez ce dont vous n'avez pas besoin ; ses entités disparaissent.

<!-- help:hardware -->
<a id="hardware"></a>

## Matériel

Le matériel désactivé n’est plus lu et ses entités disparaissent de HA, ce qui réduit la charge et simplifie l’affichage.

Un relais utilisé par le thermostat reste verrouillé. Le proxy Bluetooth transmet les paquets à HA via ESPHome ; l’ajouter ensuite dans les appareils découverts.

Caméra (mouvement) : la caméra frontale détecte le mouvement sur l'écran lui-même, sans enregistrer ni envoyer d'images. HA reçoit seulement mouvement oui/non ; elle réveille comme la proximité.

Les lignes affichées dépendent de l'appareil : les écrans Shelly ont relais, entrée et capteurs ; NSPanel Pro Gen1 seulement lumière et proximité, Gen2 en plus 2 relais ; les tablettes lumière, proximité et caméra.

<!-- /help:hardware -->

<!-- help:voice -->
<a id="voice"></a>

## Assistant vocal

Le panneau détecte localement le mot d’activation, puis transmet la parole à Assist dans HA (Paramètres › Assistants vocaux). L’entité Assistant du panneau choisit l’assistant qui répond.

Une sensibilité élevée détecte une voix plus faible ou plus éloignée, mais augmente les activations accidentelles.

**Son** : un bref signal quand le mot d’activation est détecté (plusieurs sons ou aucun), avec son propre volume ; **Écouter** le joue sur le panneau.

**Indication visuelle** (optionnelle, désactivée par défaut) : **Bord lumineux**, **Bulle** ou **Les deux**, dans la couleur de votre choix. Elle montre l’écoute, la réflexion, la réponse et les erreurs, aussi au-dessus de l’économiseur d’écran.

Deuxième mot d’activation : choisissez un autre mot sous **Deuxième mot d'activation**. Il a sa propre sensibilité, son, volume et couleur, et l’entité **Assistant 2** choisit son assistant (comme Voice PE). Les deux mots sont actifs en même temps ; les questions de suivi restent liées au mot qui a lancé la conversation.

<!-- /help:voice -->
