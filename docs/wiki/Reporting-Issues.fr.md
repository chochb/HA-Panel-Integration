# Signaler un problème

Quelque chose ne fonctionne pas ? Un seul fichier nous dit presque tout. Joignez-le à chaque rapport de bug.

## 1. Télécharger les diagnostics

Paramètres › Appareils et services › HA Panel › votre écran › ⋮ › **Télécharger les diagnostics**.

Raccourci : barre latérale HA Panel › écran › Système › Autotest › **Télécharger les diagnostics** ou **Signaler un problème** (ouvre le formulaire avec vos versions).

Le fichier contient les versions, les réglages de l'écran, l'autotest, l'historique (ce qui a allumé ou éteint l'écran et pourquoi), les constats du tableau de bord, le journal de l'app (500 dernières lignes), les rapports de plantage avec trace (app 3.1 ou plus récente), l'état de l'écran et du matériel et le rapport matériel.

Il ne contient **aucune** adresse IP ou MAC, adresse e-mail, nom d'hôte, clé, jeton ni le nom de l'écran. Jetez-y quand même un œil avant de l'envoyer.

Écran hors ligne ? Le fichier contient quand même le dernier rapport de l'app reçu par Home Assistant.

## Plantage, mode sans échec, cartes d’erreur

À partir de l’app 3.3.4 avec l’intégration 3.1.3, les problèmes de l’écran apparaissent sous *Paramètres › Réparations* :

- **HA Panel a planté** – l’app s’est fermée de façon inattendue. La réparation indique l’erreur et la ligne de code.
- **HA Panel en mode sans échec** – l’app a planté trois fois en cinq minutes en affichant le tableau de bord et démarre maintenant sans lui, l’écran reste connecté. Dès que vous modifiez le tableau de bord dans Home Assistant ou en choisissez un autre pour l’écran, il est rechargé ; *Recharger le tableau de bord* sur l’écran fait de même.
- **Carte(s) non affichable(s)** – une carte a échoué ; elle affiche une carte d’erreur, le reste du tableau de bord fonctionne.

Pour les trois : joignez les diagnostics et le **YAML du tableau de bord** (tableau de bord › ⋮ › Modifier › ⋮ › Éditeur de configuration brute ; retirez ce qui est privé) – cela nous permet de reproduire le plantage sur nos écrans de test.

## La mémoire ne cesse d'augmenter

Depuis l'app 3.4.5b6, l'écran surveille sa propre mémoire. Si la mémoire après un nettoyage atteint trois fois la valeur après le démarrage (et au moins 48 Mo de plus), il compte sur l'écran quels types d'objets la remplissent et garde un **rapport mémoire** : noms de classes avec nombre et taille, plus quelques compteurs internes. Aucun texte, entité ni contenu de tableau de bord ; l'instantané servant au comptage est supprimé aussitôt. Un rapport de comparaison est pris 15 minutes après le démarrage. Un rapport met l'app en pause 1 à 3 secondes, au plus toutes les 6 heures.

Les rapports se trouvent dans les diagnostics (`memory_reports`) et dans le journal de l'app (lignes avec *Speicherbericht*). Si l'écran ralentit ou redémarre après quelques heures, téléchargez les diagnostics **avant** de redémarrer l'app.

## 2. Facultatif : journal de débogage

Seulement si nous le demandons, ou pour un problème d'installation ou côté Home Assistant : Paramètres › Appareils et services › HA Panel › ⋮ › **Activer la journalisation de débogage**, reproduire le problème, puis **Désactiver la journalisation de débogage**. Home Assistant télécharge le journal. Avec l'intégration 3.0.1b8 et l'app 3.1b7, les écrans passent en même temps en journalisation détaillée : leur journal, les valeurs des capteurs et les changements de luminosité arrivent dans le même fichier.

> [!WARNING]
> Ce journal vient de Home Assistant et n'est **pas** anonymisé par HA Panel. Recherchez-y les adresses IP et les noms avant de l'envoyer.

## 3. Ouvrir le ticket

[Nouveau rapport de bug](https://github.com/chochb/HA-Panel-Integration/issues/new?template=bug_report.yml) : ce que vous avez fait, ce que vous attendiez, ce qui s'est passé, puis déposez les fichiers.

## Conseils

- Notez l'heure : l'historique et le journal sont horodatés.
- Pour un problème d'affichage, une photo ou une capture aide beaucoup.
