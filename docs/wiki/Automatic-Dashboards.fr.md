# Tableaux de bord automatiques

Les tableaux de bord qui se construisent seuls (la **Vue d’ensemble** de HA, Pièces, simon42, Grafit et autres stratégies) fonctionnent aussi sur le panneau, sans navigateur.

![Comment naissent les tableaux de bord automatiques](../images/wiki/strategy-flow.svg)

## Mise en place

1. Installez le tableau de bord à stratégie comme d’habitude dans Home Assistant (p. ex. simon42 via HACS).
2. Ouvrez **HA Panel** › panneau › **Tableau de bord et apparence** › carte **Tableau de bord** et choisissez-le. La **Vue d’ensemble** est dans la liste.
3. C’est tout. L’intégration calcule les vues et les envoie au panneau.

> [!TIP]
> Les sous-pages liées à la vue actuelle sont construites à l’avance et s’ouvrent instantanément. Réglage sous *Tableau de bord et apparence › Performance*.

## Cas typiques

| Si … | alors … |
|---|---|
| vous ajoutez un appareil, une pièce ou une entité | le tableau de bord est recalculé en arrière-plan |
| rien n’a vraiment changé | le panneau ne recharge pas |
| vous touchez une tuile de pièce ou de résumé | la page s’ouvre temporairement ; balayez vers la droite ou touchez retour |
| une stratégie ne peut pas s’exécuter | son erreur s’affiche sur le panneau et dans le journal HA (`custom_components.hapanel.strategy`) |
| une carte de stratégie a des options que l’app ne dessine pas | elle est listée comme problème, sans réparation (les tableaux automatiques ne se modifient pas) |

<details>
<summary>Compatibilité</summary>

| Tableau de bord | Stratégie | État | Remarques |
|---|---|---|---|
| Vue d’ensemble (page d’accueil HA 2026.x) | `home` | ✅ | aussi le tableau `lovelace` par défaut sans configuration propre |
| Pièces | `areas` | ✅ | |
| Carte | `map` | ✅ | |
| Entités inutilisées / états d’origine | `original-states` | ✅ | |
| [simon42 Dashboard Strategy](https://github.com/TheRealSimon42/simon42-dashboard-strategy) | `custom:simon42-dashboard` | ✅ | cartes résumé, lumières, volets et climat en natif |
| [Grafit](https://github.com/dnlbbrg/grafit-cards) | `custom:grafit` | ✅ | cartes pièce, glance, maison, colonnes, média et touches en natif avec mises à jour en direct ; organiser les touches, feuilles et mode mural indisponibles |
| Sections automatiques | `common-controls`, `device`, `entities` | ✅ | stratégies de section et de vue dans des tableaux normaux |
| Autres stratégies personnalisées | `custom:…` | 🟡 en général | fonctionne si chargée comme ressource script classique ; pas encore les modules ES |

Merci de [signaler](https://github.com/chochb/HA-Panel-Integration/issues/new) les stratégies qui ne fonctionnent pas.

</details>

<details>
<summary>Fonctionnement</summary>

- L’intégration exécute le **code de stratégie** du tableau de bord dans un moteur JavaScript embarqué
  ([QuickJS](https://pypi.org/project/quickjs-ng/), ou V8 via [mini-racer](https://pypi.org/project/mini-racer/) sur les
  systèmes glibc) avec les droits de l’utilisateur HA du panneau. Rien n’est reconstruit ni deviné : le résultat est le
  même que dans le navigateur.
- Le résultat est mis en cache et recalculé après des changements de registre ou de tableau de bord et toutes les 15 minutes.
- Les cartes personnalisées d’une stratégie sont dessinées en natif quand HA Panel les connaît ; entités, tuiles, titres et
  textes viennent du code de la carte, l’app applique les états en direct.
- Les cartes Grafit placées à la main dans un tableau de bord normal (pièce, accueil, glance, média, touche, caméras) sont
  calculées de la même façon (intégration 3.1.3b2 et app 3.3.4b3 ou plus récentes) ; le reste du tableau reste tel qu’enregistré.
- Pages préchargées : *Automatique* (2, 4 ou 6 selon la mémoire) ou 0–16. Une page coûte environ 5 Mo ; le préchargement
  s’arrête à 60 % de mémoire de l’app.

</details>

<details>
<summary>Prérequis</summary>

- Intégration 2.0 / app 2.35 ou plus récente.
- `quickjs-ng` et `mini-racer` sont des dépendances de l’intégration ; Home Assistant les installe (x86-64, ARM64).
  Rien n’est téléchargé à l’exécution. Le premier calcul d’un grand tableau prend quelques secondes, les suivants viennent du cache.

</details>
