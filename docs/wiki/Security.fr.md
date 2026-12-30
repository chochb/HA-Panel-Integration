# Sécurité

HA Panel utilise son propre utilisateur Home Assistant restreint, une clé par panneau, et adb seulement quand il le faut.

![Niveaux de sécurité](../images/wiki/security-layers.fr.svg)

## En bref

1. **Utilisateur HA « HA Panel » :** utilisateur normal (pas admin), connexion locale uniquement. Chaque panneau a son propre jeton.
2. **Approbation :** un panneau inconnu ne reçoit rien tant que vous ne l’approuvez pas sous *Découverts*.
3. **Clé :** chaque panneau approuvé reçoit une clé aléatoire ; Home Assistant n’en stocke que le SHA-256.
4. **adb :** désactivé en fonctionnement normal ; ouvert seulement pour installations, mises à jour et maintenance à distance.
5. **Réseau :** l’app ne parle qu’à votre Home Assistant. Internet seulement pour les fonctions photo et météo que vous activez.
6. **Paramètres locaux :** verrouillables sur l’écran (seulement sans connexion, avec code PIN ou jamais), voir [Paramètres de l’écran](Display-Settings.fr.md#local-settings-access).

> [!IMPORTANT]
> N’approuvez que les panneaux que vous avez installés vous-même. Un panneau qui se connecte avec un ID connu mais sans la bonne clé est retenu et signalé.

## Cas typiques

| Si … | alors … |
|---|---|
| un nouveau panneau se connecte | il attend sous *Découverts* (pas d’appareil, pas d’entités, pas de commandes) |
| vous l’installez avec l’assistant | clé et jeton sont attribués à l’avance, pas d’approbation supplémentaire |
| vous révoquez son jeton (profil › jetons d’actualisation) | seul ce panneau est déconnecté |
| un ID connu se connecte sans clé | réparation *« connexion sans clé valide »* ; le panneau connecté reste connecté |
| vous refusez un panneau | il n’est plus proposé avant le redémarrage de Home Assistant |

## En détail

<details>
<summary>Utilisateur Home Assistant et jetons</summary>

- L’intégration crée et gère **un utilisateur HA « HA Panel »**.
- Chaque panneau reçoit son **propre jeton d’actualisation** `HA Panel: <panneau>` et obtient des jetons d’accès de courte durée via `/auth/token`.
- Si l’utilisateur manque, l’intégration le recrée et y rattache les panneaux à leur prochaine connexion.

</details>

<details>
<summary>adb</summary>

- L’intégration a sa propre clé adb (`/config/.storage/hapanel_adbkey`), confirmée une fois sur le panneau
  (« Toujours autoriser depuis cet ordinateur »).
- En fonctionnement normal, **l’app désactive adb**. L’intégration ne l’ouvre que si besoin et l’app le referme
  (secours après 30 minutes sans Home Assistant).
- L’état d’adb se voit et se règle sous **Système › Maintenance à distance**.
- adb activé à la main se referme seul après **adb se ferme après** (60 minutes par défaut, 0 = reste actif). L’interrupteur indique l’heure dans l’attribut *off_at*. Installations et mises à jour ne sont pas concernées. Les écrans avec leur propre port adb (autre app, p. ex. Glassworks) n’ont pas de limite.

</details>

<details>
<summary>Paquets de l’app et réseau</summary>

- Les APK ne sont installés que si le SHA-256 de `hapanel.json` correspond au fichier, et seulement depuis la source configurée.
- L’app utilise WebSocket et REST sur la même URL que l’interface de Home Assistant.
- Accès Internet facultatif : photos de l’écran de veille (Openverse, picsum, Pixabay avec votre clé) et photos météo.

</details>
