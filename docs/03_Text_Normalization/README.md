# 03 — Normalisation textuelle du tunisien (Extension 1)

Normalisateur **à base de règles** pour les transcriptions TEDxTN (texte seul, sans GPU ni audio), avec conventions de type CODA\*, **sans conversion vers l'arabe standard**.
Notebook source : `03_Text_Normalization.ipynb`.

## Contenu du dossier

| Fichier | Rôle |
|---|---|
| **README.md** (ce fichier) | Vue d'ensemble et conclusions |
| [normalizer.md](normalizer.md) | Conventions, niveaux L0 → L4, règles et choix justifiés |
| [results.md](results.md) | Variation orthographique, évaluation intrinsèque, extrinsèque, manuelle |
| [limitations.md](limitations.md) | Collisions, limites, pistes |

## Idée
Le tunisien n'a pas d'orthographe officielle (`أ/إ/ا`, `ي/ى`, `ة/ه`, hésitations, allongements). Normaliser doit réduire la variation sans fusionner des mots distincts.

## Niveaux (cumulatifs)

| Niveau | Ajout |
|---|---|
| L0 | texte brut |
| L1 | technique : NFKC, minuscules, diacritiques, chiffres, ponctuation |
| L2 | unification des lettres + réduction des allongements |
| L3 | suppression des hésitations |
| L4 | séparation clitique arabe / base latine (`passionال` → `ال passion`) |

## Résultats clés

| Mesure | Résultat |
|---|---|
| Vocabulaire train | 30 307 → 29 958 (**−1,2 %**, L2) |
| OOV test (tokens) | 9,63 % → 9,45 % (L2) → 9,71 % (L3) |
| WER fine-tuné | 35,92 → 35,62 (L2) → 35,94 (L3) |
| Gain « orthographe » | ≈ **0,3 point**, disparaît en L3 |
| Collisions | 45 clés fusionnent ≥ 2 formes fréquentes ; 366 formes (1,1 %) fusionnées |
| Annotation manuelle (40 seg.) | **95 % ok**, 2,5 % under, 2,5 % over |

## Conclusion
Les effets sont **faibles** : TEDxTN est déjà orthographiquement homogène (314 mots, 1,0 % du vocabulaire, ont plusieurs graphies) et la difficulté de l'ASR est surtout lexicale et liée au choix du script, que ces règles ne traitent pas.
La règle `ة→ه` est une source avérée de sur-normalisation (`وحدة` « une » / `وحده` « seul »).
Export : `transcriptions_normalized.csv` (17 275 lignes, colonnes L2/L3/L4).
