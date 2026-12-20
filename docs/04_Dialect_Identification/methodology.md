# Méthodologie

## Modèles comparés

| Modèle | Représentation | Rôle |
|---|---|---|
| **Majoritaire** | — | Plancher : prédit toujours la classe la plus fréquente de l'entraînement |
| **TF-IDF mots + LR** | mots, unigrammes + bigrammes (`min_df=2`, `sublinear_tf`) | Modèle lexical : vocabulaire dialectal |
| **TF-IDF caractères + LR** | `char_wb` 2–5 grammes (`min_df=3`, 150 000 traits max) | Robuste à l'orthographe non standard et à la morphologie |

Régression logistique : `C=3,0`, `max_iter=300`, **`class_weight="balanced"`** (classes déséquilibrées de 4 à 19 talks).

## Protocole anti-fuite
- `StratifiedGroupKFold` à **5 plis**, graine 42, **talk comme groupe** : un talk n'est jamais à la fois en entraînement et en test d'un même pli.
- Pas d'identifiant de locuteur : le talk est le meilleur proxy du locuteur (un talk ≈ un locuteur).
- Le vectoriseur TF-IDF est **ajusté sur le seul entraînement de chaque pli** (`Pipeline`).
- Contrôle explicite par assertion (aucun talk partagé).

## Évaluation
- **Prédictions out-of-fold** concaténées sur tous les plis, puis : accuracy, précision / rappel / F1 macro, rapport par classe, matrice de confusion (effectifs et rappel).
- **F1 macro par pli** (moyenne ± écart-type) pour mesurer l'instabilité.
- **Précision au niveau du talk** : la classe d'un talk est l'argmax de la moyenne des probabilités de ses segments.

## Niveau de hasard empirique : test de permutation
- Les étiquettes sont **permutées au hasard entre talks** (chaque talk garde une étiquette unique), puis la même validation croisée est rejouée.
- **30 permutations** ; p-valeur empirique = (1 + nombre de permutations ≥ score réel) / (1 + 30). Minimum atteignable : 1/31 ≈ 0,032.
- Le modèle réel n'est pertinent que s'il dépasse nettement cette distribution.

## Biais de contenu et ablations
Deux biais feraient « réussir » le classifieur sans identifier un dialecte :
1. **Noms de lieux** cités dans le talk (`جربة`, `صفاقس`, `Djerba`…) → ablation « sans noms de lieux ».
2. **Sujets propres à un événement** (thème de l'édition, anecdotes d'un orateur) → ablation « mots-outils seuls » (300 mots les plus fréquents) ; la séparation par talk limite la fuite mais pas le biais thématique.

Ablations réalisées : `basic` (référence), `ortho`, sans noms de lieux, mots-outils seuls, caractères sans noms de lieux.

## Paramètres
`SEED=42`, `N_FOLDS=5`, `N_PERM=30`, `MIN_TOKENS=3` ; `QUICK_MODE=True` réduit à 3 plis et 5 permutations (test de fumée, résultats non comparables).

## Garde-fous
- Aucun score isolé : toujours comparé au majoritaire et à la distribution permutée.
- Mêmes plis pour tous les modèles (sauf ablations qui refiltrent les segments trop courts).
- Une seule graine, un seul découpage.
