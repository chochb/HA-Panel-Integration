# Présence

Un panneau peut savoir si quelqu’un est dans la pièce, et n’afficher alors **les activités en direct et les badges que si quelqu’un est là**.

![Fonctionnement de la présence](../images/wiki/presence-flow.svg)

## Mise en place

1. Ouvrez **HA Panel** dans la barre latérale, choisissez le panneau, section **Système › Présence**, et activez-la.
2. Sous **Capteurs**, choisissez des capteurs de présence ou de mouvement, des personnes, des appareils ou une pièce entière.
3. Réglez **Absent après** (5 min par défaut ; les détecteurs de mouvement décrochent souvent brièvement).
4. Facultatif : sous **Écran › Présence**, choisissez ce que fait l’écran quand quelqu’un arrive ou part.

> [!TIP]
> Les automatisations peuvent envoyer les activités en direct à **tous** les panneaux. Chaque panneau décide lui-même s’il les affiche.

## Cas typiques

| Si … | alors … |
|---|---|
| personne n’est dans la pièce | les activités en direct continuent de manière invisible |
| quelqu’un entre | elles apparaissent aussitôt (barre, badge, écran de veille) |
| personne pendant *Absent après* | écran de veille ou écran éteint (*En cas d'absence*) |
| quelqu’un est là | l’écran reste allumé (*Présence* : écran de veille ou tableau de bord) |

<!-- help:sensors -->
<a id="sensors"></a>

## Présence

![Présence](../images/wiki/help/presence.fr.svg)

Quelqu'un est présent dès qu'un des détecteurs choisis se déclenche : détecteur de mouvement, de présence ou d'occupation (activé) ou une personne (à la maison). Pièces, étages, appareils et étiquettes comptent avec tous les détecteurs correspondants ; on peut en exclure.

Plus personne signifie : tous les détecteurs éteints pendant plus que « Absent après ». Les détecteurs de mouvement retombent souvent brièvement, d'où le délai.

Ce qui se passe alors se règle à deux endroits : Fonctions › Badges en direct (« seulement en présence ») et Écran › En présence.

<!-- /help:sensors -->

<details>
<summary>Tous les réglages</summary>

| Où (barre latérale *HA Panel* › panneau) | Réglage | Signification |
|---|---|---|
| *Système* › **Présence** | marche/arrêt | interrupteur dans l’en-tête de la carte |
| | Capteurs | le sélecteur de cibles de Home Assistant : entités (`binary_sensor` de présence/mouvement/occupation, `person`, `device_tracker`, `input_boolean`, `switch`, `zone`), appareils, pièces, étages ou étiquettes. Appareils, pièces, étages et étiquettes comptent avec leurs capteurs de présence, d’occupation et de mouvement (et les personnes qui y sont ; les trackers réseau et les entrées d’une pièce ne comptent pas). **Exclure une cible** retire des capteurs. Quelqu’un est là si l’un d’eux est `on` / `home` / `occupied` / `detected` / supérieur à 0 |
| | Absent après | durée sans détection (5 min par défaut) |
| *Fonctions* › **Badges en direct** | Activités en direct et badges seulement en cas de présence | activé (par défaut) : sans présence, les activités continuent de manière invisible et apparaissent dès que quelqu’un est là |
| *Écran* › **Présence** | En cas d'absence | rien (par défaut) / écran de veille / écran éteint (après *Absent après*) |
| | Présence | rien (par défaut) / écran de veille / tableau de bord : réveille l’écran et l’y maintient tant que quelqu’un est là |

</details>

<details>
<summary>Règles</summary>

- Tant qu’aucun capteur n’a répondu, le panneau compte comme *présent* (rien n’est masqué).
- Allumer l’écran à la main (toucher, HA) lève le verrou de présence jusqu’à ce que l’écran s’éteigne.
- Les actions d’écran utilisent le [contrôle de l’écran](Screen.md) normal ; sur les panneaux sans contrôle du rétroéclairage, l’écran de veille est quitté directement.
- Depuis l’app 2.47 / l’intégration 2.4.0.

</details>
