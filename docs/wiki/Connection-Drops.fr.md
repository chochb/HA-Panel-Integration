# Coupures de connexion

HA Panel surveille en arrière-plan la connexion de chaque écran à Home Assistant. Si un écran perd la connexion encore et encore, une **réparation** apparaît sous *Paramètres › Système › Réparations* – avec la cause probable et ce que vous pouvez faire. Pas de notification, au plus une réparation par écran.

## Quand la réparation apparaît-elle ?

- À partir de **5 coupures en 24 heures** sur un écran.
- Elle disparaît d'elle-même dès qu'il y en a moins de 3 en 24 heures.
- **Les redémarrages de Home Assistant ne comptent pas** (tous les écrans se reconnectent alors, c'est normal), ni les installations ou mises à jour de l'app.
- La réparation indique le schéma et les dernières coupures avec heure, durée, cause et raison.

## Causes probables

HA Panel déduit la cause du schéma des coupures. Il ne voit pas à l'intérieur de votre Wi-Fi – le résultat est un indice, pas une preuve.

| Schéma | Cause probable | Recommandation |
|---|---|---|
| Peu après l'allumage de l'écran (sous 60 s) | Économie d'énergie Wi-Fi de l'écran éteint (p. ex. Shelly Wall Display X2i) | Garder l'app à jour (depuis 3.4.2, HA Panel vérifie la connexion dès le réveil) ; vérifier le point d'accès proche |
| App antérieure à 3.4.2 | Problème connu au réveil | Installer la mise à jour de l'app |
| Plusieurs écrans en même temps | Réseau (routeur, point d'accès, switch) ou Home Assistant surchargé | Journal du routeur/point d'accès, sauvegardes/mises à jour dans HA, alimentation du réseau |
| Autre point d'accès après la coupure (app 3.4.11 ou plus) | Roaming entre deux points d'accès | Vérifier le Wi-Fi à l'écran, baisser la puissance du point d'accès le plus éloigné, roaming rapide/band steering désactivé pour tester |
| Signal Wi-Fi faible (sous −75 dBm) | Réception Wi-Fi à l'écran | Point d'accès plus proche ou supplémentaire, le 2,4 GHz porte plus loin |
| L'app a planté ou redémarré | Plantage | Télécharger les diagnostics et [signaler le problème](Reporting-Issues.md) |
| App ou écran redémarré (HA a perdu la connexion, l'app n'a signalé aucune coupure ensuite) | Plantage, redémarrage manuel, réinstallation, coupure de courant | Redémarré vous-même ? Ignorer la réparation. Sinon diagnostics + [signaler](Reporting-Issues.md) |
| Aucun schéma | inconnue | Vérifier signal Wi-Fi et alimentation ; diagnostics + signalement si cela continue |

## Où voir les coupures

- **Diagnostics de l'écran** (*Paramètres › Appareils et services › HA Panel › écran › Télécharger les diagnostics*) : la section *connections* liste chaque coupure des 7 derniers jours avec heure, raison, durée, secondes après l'allumage, signal Wi-Fi et cause probable.
- Capteur **Connecté** de l'écran : attributs *disconnects_24h* et *disconnect_cause*, ainsi que *last_disconnect*, *last_disconnect_reason* et *last_disconnect_offline_s*.

> [!NOTE]
> Les secondes après l'allumage et le signal Wi-Fi viennent de l'app (à partir de 3.4.10). Avec des apps plus anciennes, les coupures au réveil sont reconnues moins sûrement.
