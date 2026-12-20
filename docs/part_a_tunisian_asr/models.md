# Modèles

## 1. Modèle principal : Whisper-small (`openai/whisper-small`)

- **Type :** Transformer encodeur-décodeur parole → texte.
- **Taille :** ≈ 244 M paramètres.
- **Pré-entraînement :** 680 000 h de parole multilingue faiblement supervisée (Radford et al., 2022).
- **Pourquoi ce choix :**
  - support multilingue natif, arabe compris ;
  - sortie en scripts mixtes (arabe + latin), adaptée à l'alternance codique tunisien/français ;
  - taille compatible avec un GPU T4 grâce à la précision mixte et au gradient checkpointing ;
  - Whisper-small figure parmi les modèles évalués par l'article TEDxTN, ce qui permet une comparaison de référence (27,78 % de WER / 13,38 % de CER sur le test à 80 époques ; meilleur système de l'article : w2v-BERT 2.0, 21,37 % / 8,34 %).

## 2. Configurations de décodage

| Réglage | Valeur |
|---|---|
| Langue / tâche | `arabic` / `transcribe` |
| `max_new_tokens` | 128 |
| `no_repeat_ngram_size` | 4 (variantes protégées) |
| Faisceaux (`num_beams`) | 1 (greedy) ou 4 (robuste) |
| Taille de batch d'inférence | 8 (greedy), 4 (faisceaux) |
| Nettoyage des boucles (`U.collapse_loops`) | oui pour le décodage robuste |

Décodage **retenu sur validation** : `beams=4, no_repeat=4 + collapse`.

## 3. Hyperparamètres du fine-tuning de small

| Paramètre | Valeur |
|---|---|
| Modèle de base | `openai/whisper-small` |
| Données d'entraînement | 13 596 segments avec audio (19,77 h) |
| Cibles | transcription brute (script et graphie du corpus) |
| Micro-batch × accumulation | 8 × 2 → **batch effectif 16** |
| Learning rate | 1e-5 |
| Warm-up | 300 pas |
| Pas maximum | **3 000** (≈ 3,5 époques : 3 000 × 16 / 13 596) |
| Précision | fp16 |
| Gradient checkpointing | oui (`use_reentrant=False`) |
| Évaluation / sauvegarde | tous les 500 pas |
| Jeu de suivi | 300 segments de validation fixes (graine fixe) |
| Génération en évaluation | `generation_max_length=128` |
| Sélection du meilleur modèle | `load_best_model_at_end`, métrique `wer` |
| Checkpoints conservés | 2 |
| Journalisation | tous les 25 pas |
| Graine | `U.SEED` (fixe) |
| GPU | Tesla T4 |

Features : log-mel 80 bandes, calculées à la volée ou mises en cache (étape 14b, float16, disque local de Colab).

## 4. Extension : Whisper-medium (`openai/whisper-medium`)

- **Taille :** ≈ 769 M paramètres.
- **But :** vérifier si un modèle plus grand améliore le WER à budget réduit, sur le **même test complet** que small.
- **Configuration exécutée :**

| Paramètre | Valeur |
|---|---|
| Sous-échantillon d'entraînement | 1 000 segments (tirage reproductible) |
| Sous-échantillon de validation | 150 segments |
| Poids | float32 (fp16 incompatible avec l'entraînement en précision mixte) |
| Optimiseur | Adafactor |
| Micro-batch × accumulation | 1 × 16 |
| Learning rate / warm-up | 1e-5 / 50 pas |
| Pas | **125** (≈ 2 passes sur les 1 000 segments) |
| Précision / checkpointing | fp16 / gradient checkpointing |
| Évaluation / sauvegarde | tous les 100 pas |
| Durée d'entraînement | 1 h 00 min 28 s |

- **Suivi de validation :** pas 100 → WER 51,33 / CER 24,73 (loss 0,8075) ; pas 125 → WER 56,34 / CER 27,30 (loss 0,7904). Le meilleur checkpoint selon le WER est celui du pas 100 (`load_best_model_at_end=True`).
- **Résultat test :** WER 54,92 / CER 30,91 (voir [`results.md`](results.md)).

## 5. Artefacts (hors dossier)

| Artefact | Emplacement Drive |
|---|---|
| Meilleur checkpoint small | `outputs/whisper-small-tedxtn-asr/best/` |
| Journal d'entraînement small | `outputs/whisper-small-tedxtn-asr/log_history.json` |
| Checkpoint medium | `outputs/whisper-medium-tedxtn-asr/best/` |
| Prédictions test | `outputs/asr_test_predictions.csv`, `asr_small_greedy_test_cache.csv`, `asr_medium_test_predictions.csv` |
| Métriques | `outputs/asr_results.csv`, `asr_test_summary.csv`, `asr_test_bootstrap_talk.csv` |

Les poids ne sont pas versionnés ici ; voir [`reproducibility.md`](reproducibility.md).
