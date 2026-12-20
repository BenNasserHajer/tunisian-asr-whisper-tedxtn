# Résultats

## Tableau principal (validation croisée groupée par talk, 62 talks, 9 974 segments)

| Modèle | Accuracy | Précision (macro) | Rappel (macro) | F1 (macro) | F1 macro par pli | Accuracy (talk) |
|---|---:|---:|---:|---:|---|---:|
| Majoritaire | 0,126 | 0,036 | 0,081 | 0,049 | 0,030 ± 0,016 | 0,129 |
| TF-IDF mots + LR | 0,217 | 0,177 | 0,175 | 0,175 | 0,151 ± 0,013 | 0,435 |
| **TF-IDF caractères + LR** | **0,220** | **0,183** | **0,181** | **0,182** | 0,155 ± 0,014 | 0,435 |

Hasard uniforme sur 7 classes : 14,3 % d'accuracy.

## Test de permutation (modèle à mots)

| Mesure | Valeur |
|---|---:|
| F1 macro réelle | 0,175 |
| F1 macro permutée | 0,131 ± 0,010 (min 0,106 ; max 0,151) |
| p-valeur empirique | **0,032** (30 permutations) |

Écart avec la moyenne permutée : environ **4 points de F1 macro**.

## Ablations (modèle à mots, sauf mention)

| Variante | Segments | Accuracy | F1 macro | F1 par pli | Accuracy (talk) |
|---|---:|---:|---:|---|---:|
| Référence (`basic`) | 9 974 | 0,217 | 0,175 | 0,151 ± 0,013 | 0,435 |
| Orthographe unifiée (`ortho`) | 9 974 | 0,215 | 0,174 | 0,150 ± 0,013 | 0,403 |
| Sans noms de lieux | 9 968 | 0,217 | 0,175 | 0,151 ± 0,012 | 0,435 |
| Mots-outils seuls (300) | 7 525 | 0,203 | 0,176 | 0,159 ± 0,032 | 0,306 |
| Caractères, sans noms de lieux | 9 968 | 0,217 | 0,179 | 0,153 ± 0,014 | 0,403 |

Tous les écarts de F1 sont ≤ 0,005, inférieurs à l'écart-type entre plis.

## Par classe (meilleur modèle : caractères)

| Classe | Précision | Rappel | F1 | Support |
|---|---:|---:|---:|---:|
| Carthage | 0,366 | 0,344 | 0,354 | 2 447 |
| Ariana | 0,278 | 0,243 | 0,259 | 2 082 |
| Jendouba | 0,236 | 0,220 | 0,228 | 1 738 |
| Djerba | 0,160 | 0,190 | 0,174 | 1 300 |
| Nabeul | 0,095 | 0,111 | 0,102 | 731 |
| Sfax | 0,075 | 0,083 | 0,079 | 906 |
| Tunis (BebDiwen) | 0,073 | 0,079 | 0,076 | 770 |
| *Macro* | 0,183 | 0,181 | 0,182 | 9 974 |

## Par talk (meilleur modèle)

Précision au niveau du talk : **0,435 (27/62 talks)**.

| Classe réelle | Talks | Bien classés | % segments corrects (moyen) |
|---|---:|---:|---:|
| Carthage | 19 | 15 | 32,3 |
| Ariana | 10 | 6 | 24,0 |
| Djerba | 9 | 3 | 19,2 |
| Jendouba | 10 | 3 | 21,1 |
| Nabeul | 4 | 0 | 11,0 |
| Sfax | 5 | 0 | 8,0 |
| Tunis (BebDiwen) | 5 | 0 | 8,0 |

## Lecture
- Le modèle **dépasse nettement la classe majoritaire** et le hasard uniforme, mais ~4 segments sur 5 restent mal classés.
- La **F1 par pli (0,151)** est plus basse que la F1 des prédictions réunies (0,175) : chaque pli ne contient que 4 ou 5 des 7 classes et les classes absentes comptent pour zéro. La F1 réunie et la permutation sont les mesures de référence.
- Mots et caractères donnent des scores quasi identiques (0,175 contre 0,182).

## Synthèse
| Question | Verdict |
|---|---|
| Existe-t-il des étiquettes dialectales dans TEDxTN ? | **Non** : seul le lieu de l'événement est disponible |
| Le texte prédit-il le lieu mieux que le hasard ? | **Oui, faiblement** : F1 0,175 contre 0,131, p = 0,032 |
| Le signal vient-il des noms de villes ? | **Non** : sans noms de lieux, F1 inchangée |
| Le signal est-il dialectal ? | **Non démontré** : thèmes, orateurs et style possibles |
| Identification fiable d'une variante régionale ? | **Non** |
