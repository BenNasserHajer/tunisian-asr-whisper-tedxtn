# 04 — Identification des variantes du dialecte tunisien (Extension 2)

Prédiction d'une **variante régionale approchée** (lieu de l'événement TEDx) à partir de la **transcription**, sur le corpus **TEDxTN** (`fbougares/TEDxTN`). Texte uniquement, sans GPU ni audio.
Notebook source : `04_Dialect_Identification.ipynb` (dernière version). Tous les chiffres viennent des sorties enregistrées dans le notebook.

## Contenu du dossier

| Fichier | Rôle |
|---|---|
| **README.md** (ce fichier) | Vue d'ensemble, résultats clés, conclusions |
| [dataset.md](dataset.md) | Annotations disponibles, définition des classes, effectifs, plis |
| [methodology.md](methodology.md) | Modèles, protocole anti-fuite, permutation, ablations |
| [results.md](results.md) | Tableaux de résultats, par classe, par talk, hypothèses |
| [error_analysis.md](error_analysis.md) | Confusions, talks mal classés, mots discriminants, biais |
| [limitations.md](limitations.md) | Limites, pistes d'amélioration, reproduction |

## Problème

- **Entrée** : transcription d'un segment TEDx (texte brut du corpus). **Sortie** : une des 7 classes régionales.
- **Difficulté centrale** : TEDxTN **n'est pas un corpus d'identification de dialectes**. Les CSV ne contiennent ni région du locuteur, ni identifiant de locuteur, ni étiquette dialectale. La seule information géographique est le **nom de l'événement TEDx** dans `audio_filename` (`..._TEDxSfax`, `..._TEDxDjerba`…).
- Les classes sont donc des **variantes régionales approchées**, pas une vérité terrain dialectale.

## Approche

1. Recherche explicite d'une colonne dialecte / région / locuteur : **aucune**.
2. Classes extraites du motif `TEDx<Lieu>` : 7 villes, **62 talks sur 108**, **9 974 segments** (≥ 3 mots).
3. Validation croisée **à 5 plis, groupée par talk** (`StratifiedGroupKFold`), sans fuite de talk.
4. Modèles : majoritaire, TF-IDF mots + régression logistique, TF-IDF caractères + régression logistique.
5. **Test de permutation** (30 tirages) pour le niveau de hasard empirique, puis **ablations** (noms de lieux, orthographe, mots-outils).

## Résultats clés

| Mesure | Mots | Caractères | Référence |
|---|---:|---:|---|
| Accuracy (segments) | 21,7 % | 22,0 % | 12,6 % (majoritaire), 14,3 % (hasard uniforme) |
| F1 macro (prédictions réunies) | 0,175 | 0,182 | 0,049 (majoritaire), 0,131 ± 0,010 (étiquettes permutées) |
| Accuracy au niveau du talk | 43,5 % | 43,5 % | 12,9 % (majoritaire) |

- Test de permutation : **p = 0,032** (minimum atteignable avec 30 permutations : 1/31).
- Accuracy par talk portée par `Carthage` (15/19) et `Ariana` (6/10) ; **0/14** pour `Nabeul`, `Sfax` et `Tunis (BebDiwen)`.

## À retenir

- **Signal faible, au-dessus du hasard mais loin d'une identification fiable** : ~4 segments sur 5 mal classés ; écart avec la permutation d'environ 4 points de F1 macro.
- **Les ablations ne changent rien** (écarts ≤ 0,005) : le signal ne repose ni sur les noms de villes ni sur le vocabulaire thématique rare. Cela **ne prouve pas** qu'il soit dialectal (style d'orateur, édition de l'événement).
- **Les mots discriminants restent thématiques** (`carthage`, `hannibal`, `cube`, noms d'orateurs).
- **Résultat négatif documenté** : l'étiquette « lieu de l'événement » est un mauvais proxy du dialecte ; 4 à 19 talks par classe sont trop peu ; un texte aux orthographes harmonisées perd des indices phonétiques.
- Ce résultat ne dit **pas** que les variantes du tunisien sont indiscernables.
- Entrée possible : sortie du [notebook 03](../03_Text_Normalization/README.md) (`transcriptions_normalized.csv`) en repli si Hugging Face est inaccessible.
