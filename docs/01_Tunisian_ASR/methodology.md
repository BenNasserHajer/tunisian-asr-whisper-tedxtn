# Méthodologie

## Systèmes comparés

| Système | Adaptation | Décodage |
|---|---|---|
| **Zero-shot** (baseline) | aucune | langue `arabic` forcée, tâche `transcribe`, `max_new_tokens=128`, greedy |
| **Fine-tuné** | fine-tuning complet de Whisper-small | mêmes réglages, greedy (`NUM_BEAMS=1`) |

Pas de décodage par faisceaux, pas de modèle de langage externe (comme l'article, pour une comparaison équitable).

## Pourquoi Whisper-small (≈ 244 M paramètres)
- Encodeur-décodeur multilingue pré-entraîné sur 680 000 h, écrit directement en deux scripts (utile pour le code-switching).
- L'article : 27,8 % (small) contre 25,2 % (large-v3), soit −2,6 points pour 6× plus de paramètres ; small tient sur un T4.
- Utilisable aussi pour la traduction (Partie B) avec le même modèle.

## Hyperparamètres

| Paramètre | Valeur |
|---|---|
| Données | 15 676 segments (22,63 h), cibles brutes |
| Batch | 8 × 2 accumulation = **16** |
| LR / warm-up | 1e-5 / 300 pas, décroissance linéaire |
| Pas | **3 000** (≈ 3 époques) |
| Précision | fp16 + gradient checkpointing |
| Évaluation / sauvegarde | tous les 500 pas |
| Meilleur modèle | `load_best_model_at_end`, métrique WER de validation |
| Génération en évaluation | `generation_max_length=128` |
| Checkpoints conservés | 2 |
| GPU | Tesla T4 (Kaggle) |

LR plus élevé = risque d'oubli catastrophique du pré-entraînement.

## Évaluation
- **Métriques** : WER, CER, MER (en %).
- **Normalisations** : `basic` (principale : casse, ponctuation, diacritiques, chiffres), `ortho` (+ unification `أإآ→ا`, `ى→ي`, `ة→ه`, `ڨ→ق`, allongements), `raw` (espaces seulement).
- **IC95 %** : bootstrap par segments, 1 000 rééchantillonnages.
- **Sous-groupes** : type de segment (TUN / MIXED / FOR), talk, durée (0–2, 2–4, 4–6, 6–10, 10–30 s).
- **Erreurs** : alignement de Levenshtein mot à mot, 11 catégories automatiques.

## Garde-fous
- Test jamais utilisé pour décider (sélection du checkpoint sur la validation).
- Mêmes segments pour tous les systèmes.
- Une seule graine.

## Hypothèses testées
- **H1** : zero-shot inutilisable (WER ≥ 80 %), le fine-tuning réduit fortement l'erreur.
- **H2** : une part significative des erreurs restantes est orthographique / de script.
- **H3** : WER plus élevé sur segments tunisiens purs et mixtes que sur segments étrangers.
