# Modes

Un mode est un **ensemble de réglages** que vous changez d’un geste, comme Concentration sur iPhone : *Do not disturb* coupe les notifications et le son du toucher et met la voix en pause, *Sleep* rend l’écran sombre et silencieux. Un mode ne stocke que ce qui **diffère de Standard** ; revenir à Standard rétablit tout.

Préréglages : **Do not disturb**, **Focus** et **Sleep** (noms modifiables). Vous pouvez les changer, les supprimer et créer les vôtres. Nom, icône, couleur et programme valent pour tous les écrans ; **ce qu’un mode change et le changement de mode sont par écran**.

## Modifier un mode

![Titre de la page avec la pastille du mode](../images/wiki/modes-pills.png)

1. Ouvrez **HA Panel** dans la barre latérale et choisissez un écran.
2. Ouvrez la rubrique **Modes** et touchez un mode dans la liste, ou **＋ Nouveau mode**. La **pastille du mode** à côté du titre de la page (icône et nom, d’abord *Standard*) fait la même chose depuis n’importe quelle rubrique.
3. Toutes les zones affichent alors **les réglages de ce mode**. Un bandeau en haut indique le mode.
4. Modifiez une valeur : elle ne vaut **que dans ce mode** (● marque un écart, ↺ revient à Standard).
5. **Terminé** dans le bandeau (ou *Standard*) quitte le mode.

Choisir un mode dans la pastille ne l’**active pas** ; cela affiche seulement ses réglages.

![Réglages du mode Sleep](../images/wiki/modes-layer.jpg)

| La ligne affiche | Signification |
|---|---|
| ● et ↺ | le mode définit sa propre valeur |
| *comme Standard* | le mode ne touche pas ce réglage |
| *tous les modes* | aucun mode ne peut le changer ; une modification vaut partout |

**Vue d’ensemble** contient le nom, l’icône, la couleur, le programme, *Supprimer le mode* et la liste des écarts. Chaque écart ne vaut que pour l’écran choisi. Pour transférer un mode vers d’autres écrans, utilisez le bouton copier du bandeau (un mode) ou de la carte *Modes* (plusieurs modes). Les nouveaux écrans démarrent avec les préréglages du mode.

<a id="more"></a>

Les réglages de mode sans ligne propre dans cette zone (p. ex. *Notifications muettes*, ou l’économiseur tant qu’il est désactivé en Standard) sont dans la carte **Autres réglages du mode**.

## Ce qu’un mode peut changer

| Zone | Réglages |
|---|---|
| Écran | luminosité, luminosité auto, extinction auto et délai, réveil au toucher/à l’approche, page d’accueil |
| Économiseur | marche/arrêt, contenu, délai, luminosité, changement de photo, effets météo |
| Notifications | action, muet, badges en direct, badges dans l’économiseur |
| Son et voix | son du toucher, assistant vocal, mot d’activation, son du mot d’activation, voix en pause, son en fin de minuteur |
| Apparence | clair/sombre, thème, barre de titre, tableau de bord |
| Présence | ce que fait l’écran quand quelqu’un arrive ou part |

> [!NOTE]
> **Voix en pause** au lieu de *assistant vocal désactivé* : l’écran n’écoute pas le mot d’activation, ne joue aucun son et n’affiche pas de halo. Satellite, assistants et appareil ESPHome restent en place, la reprise ne relance aucune configuration. Annonces et minuteurs continuent. *Do not disturb* et *Sleep* l’utilisent automatiquement à partir de l’intégration 3.2.4 (app 3.4.4).

> [!NOTE]
> **Les minuteurs sonnent dans tous les modes**, comme un réveil : à partir de l’intégration 3.2.8 (app 3.4.7), un minuteur terminé sonne, réveille l’écran et affiche son message même quand les notifications sont muettes (*Do not disturb*, *Sleep*), tant qu’un *Son en fin de minuteur* est réglé pour l’écran. Pour qu’un mode reste silencieux, réglez **Son en fin de minuteur** sur *Désactivé* dans ce mode (zone *Minuteurs et activités en direct*, carte *Minuteur*). Si le son est désactivé pour l’écran, rien ne change : un écran muet reste silencieux.

Les touches et gestes sont les mêmes dans tous les modes.

## Changer de mode

- **Vue d’ensemble › Actuelle** : sélection *Mode*, éventuellement *Pour un temps* (1, 3 ou 8 heures, puis retour à Standard).
- **Sur l’écran** : Réglages › Écran › Mode, ou une touche/un geste réglé sur *Mode*.
- **Entité** : sélection *Mode* de l’écran, p. ex. dans un tableau de bord.
- **Automatisation** : action `hapanel.set_mode` (écrans ou pièces, durée ou fin optionnelle).
- **Programme** : donnez au mode une entrée Programme (Paramètres › Appareils et services › Entrées › Programme) et choisissez les écrans. Le début d’un bloc active le mode, la fin revient à Standard.

```yaml
action: hapanel.set_mode
data:
  area_id: chambre
  mode: Sleep          # nom ou id du mode, "Standard" pour revenir
  duration: "08:00:00" # optionnel ; ou until: "2026-12-14 07:00:00"
```

> [!TIP]
> Sous **Badges en direct › Dans l'économiseur**, l’icône du mode actif peut s’afficher à gauche de la barre de badges de l’économiseur (*Icône du mode*, désactivé par défaut).
