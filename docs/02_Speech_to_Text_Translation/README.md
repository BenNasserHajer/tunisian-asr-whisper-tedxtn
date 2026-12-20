# 02 — Traduction de la parole tunisienne → anglais (Partie B)

Comparaison d'une approche **directe (end-to-end)** et d'un **pipeline ASR → MT** sur TEDxTN (audio tunisien ↔ traduction anglaise).
Notebook source : `02_Speech_to_Text_Translation.ipynb`.

## Contenu du dossier

| Fichier | Rôle |
|---|---|
| **README.md** (ce fichier) | Vue d'ensemble et conclusions |
| [methodology.md](methodology.md) | Données, systèmes S1–S4 + oracle, entraînement, métriques |
| [results.md](results.md) | Scores, significativité, ventilations, propagation des erreurs |
| [error_analysis.md](error_analysis.md) | Détecteurs d'erreurs, code-switching, exemples |
| [limitations.md](limitations.md) | Limites, réserves d'interprétation, pistes |

## Systèmes comparés

| Id | Système | Type |
|---|---|---|
| S1 | Whisper-small `translate`, zero-shot | E2E (baseline) |
| S2 | Whisper-small `translate`, fine-tuné TEDxTN | E2E |
| S3 | Whisper ASR zero-shot → NLLB-200 | Pipeline (baseline) |
| S4 | ASR fine-tuné (notebook 01) → NLLB-200 | Pipeline |
| O1 | Transcription **humaine** → NLLB-200 | Oracle (sans erreur ASR) |

S5 (NLLB fine-tuné) et COMET étaient prévus mais **non exécutés**.

## Résultats clés (test, 839 segments)

| Id | BLEU | BLEU sans ponct. | chrF++ |
|---|---:|---:|---:|
| S1 E2E zero-shot | 5,96 | 7,45 | 24,8 |
| **S2 E2E fine-tuné** | **19,92** | **19,90** | **43,4** |
| S3 Pipeline zero-shot | 2,03 | 2,25 | 17,2 |
| S4 Pipeline (ASR adapté + NLLB) | 8,60 | 9,15 | 31,2 |
| O1 Oracle | 12,13 | 13,21 | 37,1 |

Repère de l'article (BLEU sans ponctuation) : Whisper-small fine-tuné 18,53 ; large-v3 fine-tuné 25,68.

## Conclusions sur les hypothèses

- **H1 confirmée** : fine-tuning E2E = +12,4 BLEU (7,5 → 19,9), significatif.
- **H2 confirmée** : les erreurs ASR coûtent **4,1 BLEU** (oracle 13,2 vs pipeline 9,2), mais l'oracle reste très en dessous de l'E2E.
- **H3 : l'E2E est meilleur (+10,7 BLEU), avec une réserve** : NLLB n'a pas été adapté à TEDxTN alors que l'E2E l'a été → comparaison favorable à l'E2E par construction.
- **Code-switching** : le pipeline laisse du français non traduit dans 13,3 % des segments, l'E2E fine-tuné dans 0,1 %.
