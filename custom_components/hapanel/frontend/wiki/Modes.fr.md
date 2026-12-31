# Modes

Un mode est un **ensemble de réglages** que l’on bascule d’un toucher, comme Concentration sur iOS : *Ne pas déranger* coupe les notifications et le son des touches et met la voix en pause, *Sommeil* rend l’écran sombre et silencieux. Un mode n’enregistre que ce qui **diffère de Standard** ; revenir à Standard rétablit tout.

![Mode et utilisateur sur l’écran](../images/wiki/a/a-modes.webp)

1. Le cercle montre le mode (anneau coloré avec un petit symbole) et l’utilisateur (image au centre), ici dans l’économiseur comme case de la disposition.
2. Un appui ouvre *Mode et utilisateur* : choisir directement un mode ou un utilisateur.

## Mise en place

![Zone Utilisateurs et modes dans HA Panel](../images/wiki/modes-setup.fr.jpg)

1. **HA Panel** › écran › **Utilisateurs et modes** (sous *Fonctions*), cartes *Actuelle*, *Modes* et *Basculer*. *Actuelle* figure aussi dans la *Vue d’ensemble*.
2. **Actuelle** : changer tout de suite le mode actif, en option *Retour à Standard* dans 1, 3 ou 8 heures (autres moyens plus bas).
3. **Modes** : **Modifier** sur un mode, ou **＋ Nouveau mode**. Sa fenêtre montre *Général* (nom, icône, couleur), *Activer automatiquement* (programme) et *Différent de Standard* : tout ce que le mode règle autrement sur cet écran (↺ = comme Standard). Les réglages sont groupés par zone ; chaque groupe affiche *x sur y différents de Standard* et se déplie. Cocher un réglage l’ajoute au mode, le décocher l’en retire.
4. En option : **Modifier dans les zones** montre toutes les zones avec les valeurs de ce mode ; une valeur modifiée ne vaut **que dans ce mode** (● marque une différence). **Terminé** dans la barre en sort.

L’**icône de bascule** dans l’en-tête (à gauche du livre du wiki) y mène depuis n’importe quelle zone : choisissez un mode ou un utilisateur pour voir et modifier ses valeurs. Elle n’active rien.

Nom, icône, couleur et programme valent pour tous les écrans ; ce qu’un mode change et la bascule valent par écran. Le bouton copier dans la fenêtre du mode le transfère à d’autres écrans.

## Cas typiques

| Je veux … | Réglage |
|---|---|
| sombre et silencieux la nuit | *Sommeil* avec un programme, p. ex. 22:00–07:00 |
| pas de bannière pendant un film | *Ne pas déranger* pour 3 heures (*Vue d’ensemble › Actuelle › Retour à Standard*) |
| l’écran de la chambre sombre quand je vais au lit | automatisation avec `hapanel.set_mode` (exemple plus bas) |
| qu’un minuteur reste silencieux en *Sommeil* | dans *Sommeil* : **Sonne sur** *Nulle part* (carte *Minuteur · Sonnerie*) |
| voir le mode actif sur l’écran de veille | *Écran de veille* › *Contenus* › *Activités en direct* › **Icône du mode** |

## En détail

<details><summary>Changer de mode</summary>
<a id="switch"></a>

- **Utilisateurs et modes › Actuelle** (aussi *Vue d’ensemble*) : *Mode actif*, en option *Retour à Standard* dans 1, 3 ou 8 heures.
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

</details>

<details><summary>Utilisateurs</summary>
<a id="users"></a>

Un **utilisateur** est, comme un mode, une couche au-dessus du *Standard*, mais pour une personne : tableau de bord, thème, photos de l'économiseur, lecture, calendriers et listes de tâches dans l'économiseur, pipeline vocal et sons. **Priorité : Standard < Utilisateur < Mode**, un mode l'emporte donc (p. ex. *Sommeil* reste sombre). **Aucun utilisateur** est le standard : les réglages de l'écran s'appliquent. Pour un invité, créez-le comme utilisateur à part.

![Cartes Utilisateur, Sur l'écran et Basculer](../images/wiki/users-setup.fr.jpg)

1. **Utilisateurs et modes** › carte **Utilisateur** : **Personnes de Home Assistant** reprend photo et nom des personnes, **＋ Nouvel utilisateur** en crée un sans personne. **Modifier** ouvre sa fenêtre comme pour un mode. *Général › Image* : par défaut l'image de la personne dans Home Assistant, sinon **Personnalisée** (téléverser) ou seulement **Icône**. *Terminer l'utilisateur* : *Jamais*, *Après l'économiseur* (l’écran de veille montre encore les photos et rendez-vous de l’utilisateur, au réveil plus aucun utilisateur n’est actif) ou *Quand personne n'est là* (nécessite la présence dans *Matériel et présence*).
2. **Sur l'écran** (carte) : Onglets **Tableau de bord**, **Écran de veille** et **Économiseur musical**, chacun avec *Afficher*, *Afficher en* **Cercle** (photo de l’utilisateur avec anneau de la couleur du mode et petit symbole du mode) ou **Badge** (en tête de la barre de badges comme un badge en direct, sans position propre), *Affiche* (*Mode*, *Utilisateur* ou *Les deux* ; le symbole n’apparaît que si un mode ou un utilisateur est choisi), *Aussi sans mode ni utilisateur* (l’affiche toujours), *Position* (grille de 9 ; dans l'économiseur musical sans le centre, réservé à la pochette), *Placement* (*Sur le bord*/*Dans l'image*), *Taille* et *Toucher* (*Choix* : liste des modes et utilisateurs, *Défiler*, *Rien*). Dans l’écran de veille, *Dans l'image* fait du cercle une case de la disposition (ne cache rien), *Sur le bord* le place tout près du bord de l’écran et laisse la case libre. Dans l'économiseur musical (vue *« Lecture en cours »*, désactivé par défaut), l’horloge, la météo, la pochette et les badges en direct laissent la place au cercle. Avec *Badge*, *Position*, *Placement* et *Taille* ne s’appliquent pas. Dans la zone Écran de veille, les lignes *Contenus › Mode et utilisateur* et *Lecture › Grande vue › Mode et utilisateur* montrent seulement l’état ; *Modifier* ouvre ici le bon onglet. **Appliquer à** copie les réglages de l’onglet ouvert vers un autre onglet ou vers *Les deux* ; si la position copiée est le centre, l’économiseur musical garde la sienne. Nécessite l’app 3.4.10b1 ou plus récente (les apps plus anciennes utilisent partout *Afficher en*, *Affiche* et *Aussi sans mode ni utilisateur* de l’onglet *Tableau de bord*).
3. **Basculer** (carte avec tous les moyens) : carte *Actuelle* › *Utilisateur* (aussi *Vue d’ensemble › Actuelle › Utilisateur actif*), entité *Utilisateur* de l'écran, action `hapanel.set_person` (`person` : nom ou ID, `none` = aucun utilisateur), sur l'écran via le symbole ou une touche/un geste « Changer d'utilisateur ».

Passer à un utilisateur avec **plus de droits** (accès aux réglages) demande le PIN des réglages.

Dans un mode ou un utilisateur, les zones montrent toutes les lignes comme d'habitude ; ce qu'il ne peut pas changer est **verrouillé** (pâle, avec 🔒 après le nom ; son info-bulle indique *S'applique dans chaque mode, modifiable dans Standard.* ou *S'applique à tous les utilisateurs, modifiable dans Standard.*). La carte *Autres réglages* liste les valeurs que le mode ou l’utilisateur change et qui n’ont pas de ligne sur la page. Dans la fenêtre d'un mode, une seule section est ouverte à la fois. Dans l’écran de veille, *Horloge*, *Lecture* et *Agenda & tâches* se présentent comme en Standard ; *Modifier* ouvre la même fenêtre avec le style d’horloge, les lecteurs, les calendriers et les listes du mode ou de l’utilisateur, le reste y est verrouillé. Si vous modifiez en *Standard* une ligne qu’un mode ou un utilisateur règle, la modification s’applique tout de suite et reste ensuite comme Standard ; une note sous la ligne indique ce que règle le mode ou l’utilisateur actif.

</details>

<a id="more"></a>
<details>
<summary>Ce que montrent les lignes</summary>

![Réglages du mode Sommeil](../images/wiki/modes-layer.fr.jpg)

1. **Barre** : vous modifiez ce mode ; **Terminé** le quitte.
2. **●** et *Par défaut : …* : le mode fixe ici sa propre valeur.
3. **🔒** sur une zone ou une ligne : aucun mode ne change cela.

| La ligne montre | Signification |
|---|---|
| ● et *Standard : …* | le mode fixe sa propre valeur ; en dessous, la valeur Standard |
| rien sous le nom | aucun mode ne peut changer ce réglage ; un changement s’applique partout |

Les réglages de mode sans ligne propre dans une zone (p. ex. *Notifications en sourdine*, ou ceux de l’écran de veille tant qu’il est désactivé en Standard) se règlent dans la fenêtre du mode sous *Différent de Standard* (le cocher).

</details>

<details>
<summary>Ce qu’un mode peut changer</summary>

| Zone | Réglages |
|---|---|
| Tableau de bord et apparence | tableau de bord, barre de titre, zoom, thème, clair/sombre, bouton retour, zone tactile agrandie |
| Écran | écran de veille après, extinction, réveil au toucher/à l’approche/par notification, présence, après le réveil, luminosité fixe/automatique, luminosité, luminosité en veille |
| Écran de veille | activé/désactivé, fond, météo animée, source des photos, changement d’image, page de tableau de bord, horloge, lecteur |
| Minuteur | notification/bordure lumineuse à la fin, sonne sur, sonnerie, durée, volume, sonner seulement si quelqu’un est là |
| Activités en direct et badges | direct activé/désactivé, afficher comme, seulement si quelqu’un est là, notifications en sourdine |
| Assistant vocal | en pause, mot d’activation et second mot, sensibilité, sons, signal visuel, sortie haut-parleur et volume |
| Thermostat | fonctionnement (programme, confort, éco …), température de confort |
| Système | accès aux réglages |

Boutons et gestes sont les mêmes dans tous les modes.

**Voix en pause** au lieu de *assistant vocal désactivé* : l’écran n’écoute pas, ne joue aucun son et n’affiche aucune lueur, mais le satellite et l’appareil ESPHome restent en place, la reprise ne demande aucune configuration. Annonces et minuteurs continuent. *Ne pas déranger* et *Sommeil* l’utilisent.

**Les minuteurs sonnent dans tous les modes**, comme un réveil : un minuteur terminé sonne et réveille l’écran même notifications en sourdine, comme réglé sous *Sonne sur*. Par défaut, *Ne pas déranger* et *Sommeil* n’y changent rien. Dans la carte *Minuteur · Sonnerie*, un mode peut régler autrement **Sonne sur** (*Nulle part* : écran et haut-parleur muets, la notification s’affiche quand même ; *Panneau* : le haut-parleur reste muet ; *Haut-parleur* ; *Les deux*), **Sonnerie**, **Durée de la sonnerie** et **Volume de la sonnerie**, p. ex. *Sommeil* : plus bas et court. Dans un mode, ces lignes ont le même aspect que dans *Standard*, avec ● et ↺. À la fin du mode, *Standard* s’applique de nouveau.

</details>
