# Expériences

## Inventaire

| ID | Expérience | Section notebook | Statut | Preuve |
|---|---|---|---|---|
| E0 | Exploration du corpus, profil linguistique, contrôle anti-fuite | §2, étapes 04–09 | Exécuté | `dataset_stats.csv`, `types_segments.csv` |
| E1 | Baselines zero-shot : standard / protégée arabe / protégée langue auto (validation) | §5, étape 14 | Exécuté | `metrics_principales.csv` |
| E2 | Baseline retenue appliquée au test | §5, étape 14 | Exécuté | `metrics_principales.csv` |
| E3 | Fine-tuning Whisper-small, 3 000 pas | §6, étapes 14b–16 | Exécuté (modèle sur Drive réutilisé à la dernière exécution) | `courbe_apprentissage.png` |
| E4 | Sélection du décodage sur validation (6 configurations) | §7, étape 19 | Exécuté | `decodage_validation.csv` |
| E5 | Évaluation finale sur test, IC par segments et par talks | §7, étapes 17–21b | Exécuté | `ic_bootstrap_test.csv` |
| E6 | Analyse d'erreurs : talks, catégories, confusions, exemples | §8, étapes 18, 22–25 | Exécuté | `erreurs_categories.csv`, `confusions_frequentes.csv` |
| E7 | Diagnostic scripts, hésitations, token de langue | §10, étape 27 | Exécuté | voir `error_analysis.md` |
| E8 | Extension Whisper-medium (1 000 seg., 125 pas) | §11, étapes 28–30 | Exécuté (exploratoire) | `medium_vs_small.csv` |
| E9 | Ablation d'augmentation audio (vitesse, bruit) | §9, étape 26 | **Non exécutée** (`RUN_AUGMENT_ABLATION=False`) | — |
| E10 | Démonstrations (segment aléatoire, micro) | §12, étapes 31–33 | **Désactivées** (`RUN_DEMO=False`) | — |

## Détails

### E1–E2 — Baselines zero-shot

- **Validation (546 segments)** : standard 96,60 % de WER ; protégée arabe 89,48 % ; protégée langue auto 89,48 % (identique).
- **Retenue :** zero-shot protégé, arabe (WER val 89,48 / CER 60,90).
- **Test :** WER 91,80 / CER 65,71 / MER 90,70.
- La variante standard n'a été évaluée que sur la validation.

### E3 — Fine-tuning

- Données : 13 596 segments ; 3 000 pas ; batch effectif 16.
- La perte d'entraînement passe d'environ 4,5 à environ 0,5–0,7 ; le WER de validation (300 segments) passe d'environ 51 % (pas 500) à environ 40 % (pas 2 000–3 000) avec un palier après 2 000 pas.
- À la dernière exécution, le dossier `best/` existait déjà : l'entraînement n'a pas été relancé et la durée n'est donc pas disponible dans la sortie conservée.

### E4 — Sélection du décodage

Six configurations évaluées sur la validation ; écart de 0,5 point toléré, protection maximale préférée → `beams=4, no_repeat=4 + collapse` (WER val 37,61). Voir [`results.md`](results.md).

### E5 — Évaluation finale

- Test évalué **une seule fois** pour le décodage retenu.
- WER 62,47 (greedy) → 47,46 (robuste) ; CER 35,62 → 26,96.
- IC par talks calculé pour les trois systèmes.

### E8 — Extension Whisper-medium

- L'entraînement aboutit grâce aux réglages mémoire (poids float32, Adafactor, micro-batch 1, gradient checkpointing).
- Résultat test : 54,92 % de WER ; budget très inférieur à celui de small (1 000 segments, 125 pas), donc **comparaison non équitable**.

## Ce qui n'a pas été exécuté

- Ablation d'augmentation audio.
- Entraînement complet de Whisper-medium / large-v3.
- Comparaison avec wav2vec2 / MMS / w2v-BERT 2.0 (CTC).
- Modèle de langue ou post-correction.
- Plusieurs graines.
- Évaluation de la baseline standard sur le test.
- Reprise des talks sans audio valide (12 talks).
