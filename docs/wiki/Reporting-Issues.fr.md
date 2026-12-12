# Signaler un problème

Quelque chose ne fonctionne pas ? Un seul fichier nous dit presque tout. Joignez-le à chaque rapport de bug.

## 1. Télécharger les diagnostics

Paramètres › Appareils et services › HA Panel › votre écran › ⋮ › **Télécharger les diagnostics**.

Raccourci : barre latérale HA Panel › écran › Système › Autotest › **Télécharger les diagnostics** ou **Signaler un problème** (ouvre le formulaire avec vos versions).

Le fichier contient les versions, les réglages de l'écran, l'autotest, l'historique (ce qui a allumé ou éteint l'écran et pourquoi), les constats du tableau de bord, le journal de l'app (500 dernières lignes), les rapports de plantage avec trace (app 3.1 ou plus récente), l'état de l'écran et du matériel et le rapport matériel.

Il ne contient **aucune** adresse IP ou MAC, adresse e-mail, nom d'hôte, clé, jeton ni le nom de l'écran. Jetez-y quand même un œil avant de l'envoyer.

Écran hors ligne ? Le fichier contient quand même le dernier rapport de l'app reçu par Home Assistant.

## 2. Facultatif : journal de débogage

Seulement si nous le demandons, ou pour un problème d'installation ou côté Home Assistant : Paramètres › Appareils et services › HA Panel › ⋮ › **Activer la journalisation de débogage**, reproduire le problème, puis **Désactiver la journalisation de débogage**. Home Assistant télécharge le journal. Avec l'intégration 3.0.1b8 et l'app 3.1b7, les écrans passent en même temps en journalisation détaillée : leur journal, les valeurs des capteurs et les changements de luminosité arrivent dans le même fichier.

> [!WARNING]
> Ce journal vient de Home Assistant et n'est **pas** anonymisé par HA Panel. Recherchez-y les adresses IP et les noms avant de l'envoyer.

## 3. Ouvrir le ticket

[Nouveau rapport de bug](https://github.com/chochb/HA-Panel-Integration/issues/new?template=bug_report.yml) : ce que vous avez fait, ce que vous attendiez, ce qui s'est passé, puis déposez les fichiers.

## Conseils

- Notez l'heure : l'historique et le journal sont horodatés.
- Pour un problème d'affichage, une photo ou une capture aide beaucoup.
