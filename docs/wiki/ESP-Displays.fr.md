# Écrans ESP (expérimental)

HA Panel fonctionne aussi sur les écrans tactiles ESP32. Ils reçoivent le firmware **HA Panel ESP** (ESPHome + LVGL) ; l'intégration traduit un tableau de bord existant en tuiles et l'envoie à l'écran. Il n'y a pas d'éditeur de tableau de bord séparé.

> [!WARNING]
> Développement précoce : testé uniquement sur un écran virtuel. Carte prévue : Guition ESP32-S3-4848S040 (480 × 480).

## Mise en place

1. Flasher le firmware HA Panel ESP et ajouter l'écran dans Home Assistant (ESPHome).
2. Appareil ESPHome › **Configurer** › activer **Autoriser l'appareil à effectuer des actions Home Assistant** (nécessaire pour les touches).
3. Barre latérale **HA Panel** › **Écrans ESP** › choisir **Tableau de bord** et **Vue** (*Toutes les vues* = chaque vue devient des pages à faire défiler).

## Ce qui est transféré

| Tableau de bord | Sur l'écran |
|---|---|
| Cartes tuile, entité, bouton, lumière, capteur … et cartes personnalisées avec `entity` | une tuile |
| Cartes entités et glance | une tuile par ligne, le titre comme en-tête |
| Carte en-tête | en-tête sur toute la largeur |
| Grille, pile verticale/horizontale, conditionnelle | leurs cartes |
| Tout le reste (markdown, graphiques, images …) | listé sous **Non transféré** |

Les lumières et interrupteurs basculent au toucher ; les lumières variables ont un curseur (deux colonnes). Scènes et scripts s'exécutent au toucher. Les autres entités affichent leur état. Les modifications du tableau de bord arrivent automatiquement sur l'écran.

## Ajuster pour l'écran ESP uniquement

Sous **Ajuster les tuiles**, par entité : **largeur**, **nom** ou **masquer**. Le tableau de bord reste inchangé. Les tuiles masquées sont listées sous **Masqué** (**Réafficher**). Toucher une tuile dans l'**Aperçu** mène à sa ligne.
