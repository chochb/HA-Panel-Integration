# Installation

Installez l’intégration une fois ; chaque panneau est ensuite configuré par un assistant dans Home Assistant.

![Assistant de configuration](../images/wiki/install-wizard.svg)

## Mise en place

1. Paramètres › **Marketplace** (HA 2026.11+) ou **HACS** › ajoutez le dépôt `https://github.com/chochb/HA-Panel-Integration`, installez **HA Panel**, redémarrez Home Assistant.
2. Paramètres › Appareils et services › **Ajouter une intégration** › *HA Panel*. La page **HA Panel** apparaît dans la barre latérale.
3. Activez une fois **adb par Wi-Fi** sur le panneau (voir plus bas).
4. Le panneau apparaît sous Paramètres › Appareils et services › **Découverts**. Cliquez sur **Ajouter** (ou *Ajouter un appareil* › adresse IP).
5. Suivez l’assistant : ce que HA Panel remplace → adb → tableau de bord → fonctions → entités Shelly → autotest.

> [!TIP]
> Les Shelly Wall Display déjà présents dans l’intégration Shelly sont découverts tout seuls. Choisissez **Reprendre** dans l’assistant : vos automatisations gardent les mêmes ID d’entité.

## Cas typiques

| Si … | alors … |
|---|---|
| c’est un Shelly Wall Display de l’intégration Shelly | il apparaît sous *Découverts* |
| c’est un NSPanel Pro ou une tablette | *Ajouter un appareil* › adresse IP, ou installez l’app vous-même |
| vous avez installé l’app et saisi l’adresse de HA | le panneau attend son approbation sous *Découverts* |
| le port 5555 ne répond pas | l’assistant affiche le guide adb de ce modèle |
| le panneau demande « Autoriser le débogage USB ? » | cochez **Toujours autoriser depuis cet ordinateur** et touchez **Autoriser** |
| l’autotest montre des points rouges | corrigez-les et cliquez **Vérifier à nouveau** (aussi plus tard sous *Système › Diagnostic*) |

<details>
<summary>Prérequis</summary>

- Home Assistant 2025.1 ou plus récent (Marketplace à partir de 2026.11, avant HACS)
- N'importe quel appareil Android 7.0 ou plus récent sur le même réseau, p. ex. une tablette ou un panneau mural.
  Prise en charge matérielle supplémentaire pour Shelly Wall Display (X1, X1i, X2, X2i, XL) et Sonoff NSPanel Pro (Gen1, Gen2)
- adb par Wi-Fi activé une fois ; sur certains appareils il faut un ordinateur avec `adb` et un câble USB

</details>

<details>
<summary>adb sur un Shelly Wall Display</summary>

1. Panneau : **Paramètres › Général › A propos de l'appareil**. Touchez les lignes **Version firmware** (F) et **Révision matérielle** (H) :
   - à partir du firmware 2.8.4, tous les modèles (y compris 2.8.7) : `H F H H F F F F`, 2 s max. entre les appuis. Si le mode débogage est déjà actif, la même séquence le désactive.
   - firmware jusqu’à 2.8.3 : `F H F F H F H H`
2. Les **Developer Options** Shelly s’ouvrent (en anglais uniquement), ensuite aussi sous **Paramètres › Developer Options**. Touchez **Open Android settings** › **Options pour les développeurs** › **Débogage USB** activé.
3. À partir du firmware 2.8.5 : activez **Enable ADB** dans les Developer Options Shelly (adb par Wi-Fi, port 5555). Firmware plus ancien : branchez un ordinateur en USB,
   lancez `adb devices` (confirmez sur le panneau) et `adb tcpip 5555`, débranchez. Le port 5555 reste ouvert après redémarrage.
   Libellés du firmware 2.8.7 ; les menus Shelly suivent la langue du panneau, les Developer Options Shelly sont toujours en anglais.

**Firmware 2.8.6 :** des utilisateurs ont signalé que la séquence n’ouvrait pas les options développeur ([ShellyElevate #125](https://github.com/RapierXbox/ShellyElevate/issues/125)). Dans 2.8.7, le déverrouillage est identique à 2.8.5 : mettez à jour vers 2.8.7 et tapez la séquence ci-dessus.

</details>

<details>
<summary>Firmware 2.8.6, 2.8.7 et adb</summary>

- Du firmware 2.8.4 à 2.8.7, le déverrouillage ci-dessus fonctionne sur tous les modèles ; 2.8.7 contient la même séquence que 2.8.5.
- Pour **2.8.6**, une séquence inopérante a été signalée. En 2.8.6 : mettez à jour vers 2.8.7.
- adb est resté actif lors des mises à jour jusqu’à 2.8.5 (pas encore confirmé pour les suivantes). L’assistant lit le firmware et n’affiche un conseil qu’en 2.8.6 ;
  tant que HA Panel n’est pas installé, un avis de réparation prévient quand l’intégration Shelly propose 2.8.6.

</details>

<details>
<summary>adb sur un NSPanel Pro, une tablette ou un autre panneau</summary>

- **NSPanel Pro :** voir [NSPanel Pro](NSPanel-Pro.md). Il accepte adb sans demande.
- **Tablettes :** Paramètres Android › À propos › touchez 7 fois **Numéro de build** › Options pour les développeurs › **Débogage USB** activé.
  Android 11+ : **Débogage sans fil** activé ; plus ancien : une fois en USB, `adb devices`, confirmer, `adb tcpip 5555`.
  Certains panneaux ont déjà adb sur le port 5555.
- **Sans adb :** installez `hapanel.apk` vous-même et saisissez l’adresse de Home Assistant dans l’app. Le panneau attend
  alors son approbation sous *Découverts*. Les mises à jour et la maintenance à distance ont quand même besoin d’adb.

</details>

<details>
<summary>Ce que fait l’assistant, étape par étape</summary>

1. **Carte du modèle :** ce que HA Panel remplace sur ce modèle, ce qui reste, le retour en arrière.
2. **adb :** vérifie le port 5555 et se connecte avec la clé adb propre à l’intégration (confirmer sur le panneau, jusqu’à 60 s).
3. **Tableau de bord :** proposition = nom de la pièce du panneau.
4. **Installation :** l’app devient l’écran d’accueil ; utilisateur HA, jeton et clé sont créés (pas d’approbation supplémentaire).
5. **Fonctions :** réglages d’usine pour le type de modèle (approche, écran de veille, automatisme batterie, thermostat local).
   Tout se modifie plus tard dans la barre latérale.
6. **Entités Shelly** (Shelly seulement) : **Reprendre** (recommandé : les entités HA Panel prennent les anciens ID,
   les entités Shelly reçoivent `_shelly`, l’entrée Shelly est désactivée), **En parallèle** ou **Seulement désactiver**.
7. **Autotest :** connexion, version de l’app, accès, adb, écran d’accueil, tableau de bord, écran, horloge, température,
   relais et présence. Les points rouges disent quoi faire.

Le type d’appareil décide de ce qui est proposé : relais, boutons et Stargate sur Shelly, veille Android coupée et droit
de verrouillage sur le NSPanel Pro, batterie et caméra sur les tablettes.

</details>

<details>
<summary>La page HA Panel dans la barre latérale</summary>

Choisissez le panneau en haut. À gauche se trouve la liste des rubriques dans les groupes *Affichage*, *Fonctions* et *Appareil*, chacune avec un état court ; à droite, la rubrique choisie. Sur téléphone, la liste apparaît d’abord, puis la rubrique avec une flèche de retour. Les réglages verrouillés affichent leur raison et mènent à la cause avec *Modifier* ; la *Vue d’ensemble* les rassemble sous *Remarques* ; le nombre à côté de *Vue d’ensemble* les compte. *Ignorer* ne compte plus une remarque acceptée volontairement (le réglage reste), *Afficher à nouveau* rétablit les remarques ignorées. Chaque rubrique est une colonne de cartes (p. ex. *Délais*, *Réveil*) ; seuls les grands groupes s’ouvrent en sous-page depuis une liste, la ligne de chemin au-dessus ramène en arrière. Le champ de recherche dans l’en-tête (sur téléphone au-dessus de la liste des rubriques) trouve chaque réglage avec sa rubrique. Sur ordinateur et tablette, les écrans sont des onglets dans l’en-tête ; ce qui ne tient plus passe, depuis la droite, dans le menu *Plus*. L’ordre se change en faisant glisser un onglet (à la souris, ou appui long sur tablette) ou avec les flèches de *Modifier l’ordre …* dans *Plus*. Sur téléphone, l’écran se choisit avec la pastille de l’en-tête ; les flèches de cette liste changent l’ordre. Connexion, versions et constats se trouvent dans la carte d’état de la *Vue d’ensemble*. Le titre de la page porte l’aide, le choix du mode et, à droite, l’icône ↺ de réinitialisation ; l’interrupteur principal est la première ligne de la première carte. Avant un changement qui empêche autre chose de fonctionner, la page demande confirmation. La rubrique *Modes* liste tous les modes. Une section peut être liée directement, p. ex. `/hapanel#screen`. Des
pastilles d’état montrent la connexion, les versions et la charge. *?* explique la page ; l’icône de livre ouvre ce
wiki ; l’icône d’info d’une carte ouvre l’aide détaillée. ↺ dans le titre ouvre une fenêtre où vous choisissez les cartes de la zone à réinitialiser. L’icône de copie dans l’en-tête de chaque section (aussi sur les tuiles et sous-pages ; la première section d’une zone s’appelle *Général*) copie des réglages vers d’autres écrans (dans la fenêtre, choisissez d’abord les réglages, puis les écrans cibles) : ce que vous avez modifié dans cette section pendant la session est présélectionné et peut être décoché, tous les autres réglages de la section peuvent être ajoutés. Avant la copie, chaque écran est vérifié : ce qui casserait quelque chose (plus rien ne réveille l’écran, vue d’un autre tableau de bord) n’est jamais copié ; ce qui serait sans effet ou propre à la pièce est proposé avec une case. *Annuler* rétablit l’état précédent pendant 10 minutes. Après une modification manuelle, une barre propose de l’appliquer aux écrans qui avaient la même valeur (écrans en pastilles, toucher pour retirer ou ajouter) ; *Système › Vue › Proposer d’appliquer ailleurs* le désactive.

</details>

<details>
<summary>Source de l’app et mises à jour</summary>

Intégration › **Configurer** › **Source des mises à jour de l’app** :

```
https://github.com/chochb/HA-Panel/releases/latest/download
```

Toutes les 15 minutes, l’intégration lit `hapanel.json` (version, SHA-256, notes) et télécharge `hapanel.apk` s’il est
nouveau. La version précédente est conservée (`hapanel-prev.apk`) pour revenir en arrière. Les APK par architecture
(`abis`) sont utilisés quand ils correspondent. Laissez le champ vide pour placer vous-même `hapanel.apk` et
`hapanel.json` dans `/config/hapanel/`.

Les nouvelles versions de l’app apparaissent comme `update.<display>_app` ; l’installation conserve accès, clé et
réglages. Les mises à jour de l’intégration passent par le Marketplace (ou HACS). Voir aussi [Canal bêta](Beta-Channel.md).

</details>
