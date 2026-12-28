# HOMEii Music Flow

HA Panel dessine la carte [HOMEii Music Flow](https://github.com/r11a/homeii-music-flow) (`custom:homeii-music-flow`, `custom:homeii-music-mobile`) en natif, sans WebView. Comme l'original, elle passe par le **HOMEii Flow Engine** pour parler à Music Assistant.

## Configuration

1. Installer la carte et l'intégration **HOMEii Flow Engine** dans Home Assistant comme d'habitude (HACS/Marketplace). Le panneau a besoin du moteur.
2. Ajouter la carte au tableau de bord dans l'éditeur HA.
3. Attribuer le tableau de bord au panneau. Terminé.

## Ce qui fonctionne en natif

| Domaine | Natif |
|---|---|
| Lecteur | pochette, titre, progression, précédent/lecture/suivant, volume, muet, boutons ± (`mobile_volume_step_buttons`), molette de volume (toucher le pourcentage, `volume_wheel`) |
| Raccourcis radio | jusqu'à 5 radios favorites de Music Assistant au-dessus de la barre du bas (`radio_shortcuts_enabled`, activé par défaut) ; chaque écran garde ses propres stations épinglées (appui long sur un raccourci ou menu d’une station, jusqu’à 5) – la carte garde ses stations épinglées dans le navigateur, illisible pour un écran mural. Avec `shortcut_scope: user` ou `global` (carte 6.3.1, Engine 1.3.1), l'écran utilise la même liste épinglée que la carte dans le navigateur ; les épingles partagées exigent un compte administrateur. |
| Éventail d'actions | aléatoire, répétition, favori, file d'attente, lecteurs, groupe, transfert; avec `mobile_quick_actions` aussi minuterie, paroles (Music Assistant, avec `lrclib_lyrics_enabled` aussi lrclib.net), Queue Flow (pochettes de la file, toucher pour y aller), radio du titre, historique |
| File d'attente | lire, lire ensuite, monter/descendre, retirer, vider |
| Lecteurs | choisir un lecteur, volume, muet, déplacer la file ici, rejoindre/quitter/dissoudre un groupe |
| Bibliothèque | playlists, artistes, albums, titres, radio, podcasts, filtre favoris (`mobile_library_tabs`) ; ouvrir album, playlist, artiste |
| Recherche | résultats groupés par type |
| Chaque élément | lire maintenant, lire ensuite, ajouter à la file, remplacer la file, lancer la radio, favori |

## Pas (encore) natif

Si l'un de ces extras est **activé** dans la carte, le panneau affiche un problème *partiellement pris en charge* dans **Paramètres › Réparations**. Chaque problème peut être ignoré séparément.

| Option | Extra |
|---|---|
| `screensaver_enabled` | écran de veille propre à la carte (utiliser [l'écran de veille HA Panel](Screensaver.fr.md)) |
| `ambient_light_enabled` | lumière d'ambiance selon la pochette |
| `voice_assistant_enabled` | assistant vocal et dictée dans la carte |
| `power_button_enabled`, `aux_button_2…4_enabled` | bouton marche/arrêt et boutons supplémentaires |
| `hotel_mode`, `night_mode` | mode hôtel, mode nuit |
| `mobile_home_shortcut`, `mobile_show_up_next`, `mobile_cover_flow` | raccourci accueil, aperçu « à suivre », cover flow |

Non prévu : annonces (TTS) et Sendspin (navigateur comme lecteur). Toutes les autres options de l'original fonctionnent ou n'ont aucun effet sur un panneau mural ; la liste complète se trouve dans [Cartes prises en charge](Cards.fr.md).

<details>
<summary>Crédits</summary>

Design, options et moteur de la carte : [r11a/homeii-music-flow](https://github.com/r11a/homeii-music-flow). HA Panel ne fait que la redessiner en natif ; signalez les problèmes propres au panneau à HA Panel, pas à HOMEii.

</details>
