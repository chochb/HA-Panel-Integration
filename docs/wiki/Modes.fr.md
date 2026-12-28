# Modes

Un mode est un **ensemble de réglages** que l’on bascule d’un toucher, comme Concentration sur iOS : *Ne pas déranger* coupe les notifications et le son des touches et met la voix en pause, *Sommeil* rend l’écran sombre et silencieux. Un mode n’enregistre que ce qui **diffère de Standard** ; revenir à Standard rétablit tout.

![Titre de page avec la pastille de mode](../images/wiki/modes-pills.fr.jpg)

## Mise en place

![Zone Modes dans HA Panel](../images/wiki/modes-setup.fr.jpg)

1. **HA Panel** › écran › zone **Modes**.
2. **Mode actif** : activer un mode tout de suite (autres moyens plus bas).
3. **Modes** : toucher un mode ou **＋ Nouveau mode** pour le modifier. Toutes les zones montrent alors les réglages de ce mode ; une valeur modifiée ne vaut **que dans ce mode** (● marque une différence, ↺ revient à Standard). **Terminé** dans le bandeau en sort.
4. En option : donner au mode un **programme** (sa vue d’ensemble), il bascule alors tout seul.

La **pastille de mode** à côté du titre ouvre les réglages d’un mode depuis n’importe quelle zone ; elle ne l’active pas.

Nom, icône, couleur et programme valent pour tous les écrans ; ce qu’un mode change et la bascule valent par écran. Le bouton copier du bandeau transfère un mode à d’autres écrans.

## Cas typiques

| Je veux … | Réglage |
|---|---|
| sombre et silencieux la nuit | *Sommeil* avec un programme, p. ex. 22:00–07:00 |
| pas de bannière pendant un film | *Ne pas déranger* pour 3 heures (*Vue d’ensemble › Actuelle › Pour un temps*) |
| l’écran de la chambre sombre quand je vais au lit | automatisation avec `hapanel.set_mode` (exemple plus bas) |
| qu’un minuteur reste silencieux en *Sommeil* | dans *Sommeil* : **Sonne sur** *Nulle part* (carte *Minuteur · Sonnerie*) |
| voir le mode actif sur l’écran de veille | *Minuteurs et activités en direct* › *Dans l'économiseur* › **Icône du mode** |

## Changer de mode

- **Vue d’ensemble › Actuelle** : *Mode*, en option *Pour un temps* (1, 3 ou 8 heures, puis retour à Standard).
- **Sur l’écran** : page de réglages › Écran › Mode, ou un bouton/geste réglé sur *Mode*.
- **Entité** : sélection *Mode* de l’écran, p. ex. dans un tableau de bord.
- **Programme** : une entrée Programme sur le mode ; le début d’un bloc active le mode, sa fin revient à Standard.
- **Automatisation** :

```yaml
action: hapanel.set_mode
data:
  area_id: chambre
  mode: Sommeil          # nom ou id du mode, "Standard" revient au mode normal
  duration: "08:00:00" # optionnel ; ou until: "2026-12-14 07:00:00"
```

## En détail

<a id="more"></a>
<details>
<summary>Ce que montrent les lignes, « Autres réglages du mode »</summary>

![Réglages du mode Sommeil](../images/wiki/modes-layer.fr.jpg)

| La ligne montre | Signification |
|---|---|
| ● et ↺ | le mode fixe sa propre valeur |
| *Standard : …* sans ● | le mode peut changer ce réglage, mais utilise la valeur Standard indiquée |
| rien sous le nom | aucun mode ne peut changer ce réglage ; un changement s’applique partout |

La **vue d’ensemble** du mode contient nom, icône, couleur, programme, *Supprimer le mode* et la liste de toutes ses différences. Les réglages de mode sans ligne propre dans une zone (p. ex. *Notifications en sourdine*, ou ceux de l’écran de veille tant qu’il est désactivé en Standard) sont dans la carte **Autres réglages du mode**.

</details>

<details>
<summary>Ce qu’un mode peut changer</summary>

| Zone | Réglages |
|---|---|
| Écran | luminosité, luminosité automatique, extinction automatique et délai, réveil au toucher/à l’approche, vue d’accueil |
| Écran de veille | activé/désactivé, contenu, délai, luminosité, changement d’image, effets météo |
| Notifications | action, sourdine, badges en direct, badges en direct sur l’écran de veille |
| Son et voix | son des touches, assistant vocal, mot d’activation, son du mot d’activation, son après la parole, voix en pause, sonne sur, sonnerie, durée de la sonnerie, volume de la sonnerie (minuteurs) |
| Apparence | clair/sombre, thème, barre de titre, tableau de bord |
| Présence | ce que fait l’écran quand quelqu’un arrive ou part |

Boutons et gestes sont les mêmes dans tous les modes.

**Voix en pause** au lieu de *assistant vocal désactivé* : l’écran n’écoute pas, ne joue aucun son et n’affiche aucune lueur, mais le satellite et l’appareil ESPHome restent en place, la reprise ne demande aucune configuration. Annonces et minuteurs continuent. *Ne pas déranger* et *Sommeil* l’utilisent.

**Les minuteurs sonnent dans tous les modes**, comme un réveil : un minuteur terminé sonne et réveille l’écran même notifications en sourdine, comme réglé sous *Sonne sur*. Par défaut, *Ne pas déranger* et *Sommeil* n’y changent rien. Dans la carte *Minuteur · Sonnerie*, un mode peut régler autrement **Sonne sur** (*Nulle part* : écran et haut-parleur muets, la notification s’affiche quand même ; *Panneau* : le haut-parleur reste muet ; *Haut-parleur* ; *Les deux*), **Sonnerie**, **Durée de la sonnerie** et **Volume de la sonnerie**, p. ex. *Sommeil* : plus bas et court. Dans un mode, ces lignes ont le même aspect que dans *Standard*, avec ● et ↺. À la fin du mode, *Standard* s’applique de nouveau.

</details>
