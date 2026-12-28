# M3 Cards

HA Panel dessine en natif les **67 cartes et le badge** de [M3 Cards](https://github.com/j0sp0r/m3-cards) : le même YAML que dans le navigateur, sans WebView.

![Quatre vues avec des cartes M3 sur un Shelly Wall Display XL : accueil, énergie, état et appareils](../images/screens/m3-overview-light.jpg)

## Mise en place

1. Installez M3 Cards comme d’habitude dans Home Assistant (HACS/Marketplace). Le navigateur et l’éditeur en ont toujours besoin.
2. Construisez votre tableau de bord avec des cartes `custom:m3-…` dans l’éditeur HA.
3. Attribuez le tableau de bord au panneau. C’est tout.

> [!TIP]
> Clair et sombre suivent le mode du thème du panneau ; `color`, `accent` et les couleurs d’état viennent de la configuration de la carte, comme dans le navigateur.

## Ce qui diffère sur le panneau

| Si … | alors … |
|---|---|
| une carte cherche elle-même ses entités (batterie, ouvertures, fuite …) | elle interroge Home Assistant directement, même pour des entités utilisées nulle part ailleurs |
| une carte affiche de l’énergie | elle utilise les mêmes statistiques journalières que le tableau Énergie de HA |
| vous utilisez la barre de navigation | elle s’ancre au bord de l’écran et garde de la place pour la dernière carte |
| vous touchez le hash d’une carte popup | elle s’ouvre comme un pop-up Bubble Card |
| vous touchez la carte de recherche | la recherche d’entités de l’app s’ouvre |

<details>
<summary>Cartes prises en charge</summary>

| Groupe | Cartes |
|---|---|
| Bases | light, button, chip buttons, heading, cover, cover mini, climate, climate mini, **badge** (`m3-badge`) |
| Heure et météo | clock (tiles, shapes, lockscreen, scallop, ring), time (presets, compact, wheel), weather |
| Pièce et média | room, media (full, compact, mini, volume only) |
| État et aides | gauge, group, progress, battery, counter, status, timer, availability, popup, search |
| Énergie | power list, top consumers, power summary, tariff, dynamic tariff, cost, energy, energy flow, energy usage, solar battery, supply, multi graph |
| Sécurité et présence | alarm, lock, openings, leak, occupancy, presence, check-in |
| Climat et lumière | heating, humidifier, climate overview, lights overview |
| Maison et appareils | updates, to-do, calendar, waste collection, NAS / system monitor, router, router diagnostics, network devices, vacuum, vacuum maintenance, camera, doorbell, appliance, remote, 3D printer, vehicle, aquarium, plants, pet, public transport departures |
| Détail et navigation | detail view, navigation bar (footer, floating, segmented, sheet, header) |

</details>

<details>
<summary>Limites connues</summary>

- Carte climat : les styles `expressive` et `active_fill` sont dessinés comme le style standard.
- Carte média : la médiathèque ouvre le navigateur de médias de l’app au lieu du panneau intégré.
- Carte pièce : pas encore d’image de bannière ni de puces d’aperçu.
- Vue des lumières : toucher une lumière ouvre la boîte de dialogue plus d’infos.
- Les filtres d’étiquettes (`labels`) sont ignorés pour l’instant.
- Carte de recherche : recherche d’entités seulement, pas d’Assist.
- Barre de navigation : un `path` relatif est considéré actif sur chaque vue.

Quelque chose diffère du navigateur ? Ouvrez un [ticket](https://github.com/chochb/HA-Panel/issues/new) avec le YAML de
la carte et une capture des deux.

</details>

<details>
<summary>Remerciements</summary>

Design, options et comportement des cartes : [j0sp0r/m3-cards](https://github.com/j0sp0r/m3-cards). HA Panel ne fait que
les redessiner en natif ; signalez les problèmes propres au panneau à HA Panel, pas à M3 Cards.

</details>
