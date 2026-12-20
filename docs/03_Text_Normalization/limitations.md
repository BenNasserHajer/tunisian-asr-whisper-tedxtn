# Limites et pistes

## Collisions (sur-normalisation)
- **45 clés** fusionnent au moins deux formes fréquentes (≥ 5 occurrences) ; **366 formes** de surface (1,1 %) disparaissent par fusion. La plupart sont saines (`أنا`/`آنا`/`انا`, `على`/`علي`).
- **`ة→ه`** : 49 clés mélangent une forme en `ة` et une en `ه`, dont 3 avec deux graphies fréquentes. Vraies collisions : `وحدة`/`وحده` (29 occurrences), `صاحبة`/`صاحبه`, `وجهة`/`وجهه`, `متاعة`/`متاعه`.
- **`ئ→ي`** : `فيه` (383) fusionné avec `فئة`, `بيه` avec `بيئية`.
- Règles conservées par défaut car l'effet global est marginal ; pour les retirer, supprimer `"ة": "ه"` (et éventuellement `"ئ": "ي"`) de `LETTER_MAP` et relancer les §4 à §6.

## Limites
- **Pas d'orthographe de référence** : conventions défendables mais arbitraires (garder `ڨ` serait aussi valable).
- **Règles aveugles au lexique** : pas de désambiguïsation des homographes, pas de translittération des emprunts (`fumoir` ≠ `فيمور`).
- **Évaluation indirecte** : vocabulaire et WER ne prouvent pas la qualité linguistique ; annotation manuelle sur 40 segments seulement, un seul annotateur (pas de kappa).
- **Un seul corpus** (TEDxTN) : généralisation incertaine (réseaux sociaux, SMS).
- Les WER des §3 viennent d'un `asr_test_predictions.csv` dont les valeurs (35,9 % / 102,1 %) diffèrent du [rapport du notebook 01](../01_Tunisian_ASR/results.md) (47,46 % / 91,80 %) : à vérifier.

## Pistes
- Modèle seq2seq (ByT5 / mT5) entraîné sur paires *(graphie observée → forme CODA\*)* annotées.
- Lexique de translittération arabe ↔ latin pour un **WER insensible au script**.
- Normalisation des clitiques (`ماهوش`, `مانيش`) ; conversion vers l'arabe standard pour traduction / recherche d'information.

## Références
- Habash et al. (2018), *CODA\**, LREC. Zribi et al. (2014), *CODA-TUN*, LREC.
- Bougares et al. (2025), *TEDxTN*, ArabicNLP.
