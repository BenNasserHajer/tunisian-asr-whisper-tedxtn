# Partie A — Reconnaissance automatique de la parole tunisienne (ASR)

## 1. Titre et vue d'ensemble

**Projet :** Traitement automatique de la parole tunisienne (GenAI / NLP)
**Partie :** A — Automatic Speech Recognition (ASR)
**Corpus :** TEDxTN (`fbougares/TEDxTN`)
**Notebook principal :** `01_Tunisian_ASR.ipynb` (version exécutée : `01_Tunisian_ASR_FINAL.ipynb`)
**Date de documentation :** 2026-12-20

Ce rapport documente le système ASR développé pour transcrire la parole en dialecte tunisien avec alternance codique (arabe, français, anglais) à partir de TEDxTN. Il couvre les données, le prétraitement, les baselines zero-shot, le fine-tuning de Whisper-small, l'extension Whisper-medium, les résultats (WER, CER, MER, intervalles de confiance), l'analyse d'erreurs, les limites et la reproductibilité. **Tous les chiffres proviennent des sorties enregistrées dans le notebook exécuté.**

## 2. Résumé

Nous mesurons ce que le fine-tuning apporte à Whisper-small sur TEDxTN, en conservant les partitions officielles par talks. Une baseline zero-shot protégée (arabe forcé, anti-répétition) obtient **91,8 % de WER normalisé** sur le test ; un fine-tuning de 3 000 pas (batch effectif 16, GPU T4) ramène le WER à **62,5 %** en décodage greedy, puis à **47,5 %** (CER 27,0 %) avec un décodage robuste (recherche par faisceaux, interdiction de répétition, nettoyage des boucles) **choisi sur la validation uniquement**. L'écart le plus marqué vient de la suppression des omissions (30,6 → 5,2 points de WER) et de la réduction des substitutions (59,9 → 37,1).

Deux résultats doivent être lus avec précaution. (i) Le talk `TEDx_Ooreedo_Nizar` reste à 114 % de WER (21 segments en boucle en greedy, hypothèses en anglais sans rapport avec la référence) : c'est une anomalie, très probablement un défaut d'appariement audio/transcription (hypothèse non encore vérifiée à l'écoute) ; ce talk pèse 8,7 points sur le WER global : sans lui, le modèle final est à environ **38,8 %** (calcul de sensibilité, le test officiel n'est pas modifié). (ii) Le test ne comptant que 6 talks, l'IC95 % par talks du modèle final est large ([30,0 ; 71,9]). Une extension exploratoire Whisper-medium (1 000 segments, 125 pas) atteint 54,9 % de WER, sans surpasser small dans ce budget.

## 3. Introduction

Le tunisien (derja) est un dialecte peu doté, sans orthographe standard, où l'arabe se mêle au français et à l'anglais dans une même phrase. TEDxTN fournit des segments de conférences TEDx avec transcriptions écrites selon une convention qui note l'arabe en script arabe et les mots étrangers en script latin. Une comparaison automatique peut donc compter comme erreur un mot compris mais écrit dans un autre alphabet ou une autre graphie.

Whisper, modèle encodeur-décodeur multilingue, produit nativement du texte en scripts mixtes et constitue une base naturelle pour un corpus de ce type.

## 4. Définition du problème

- **Entrée :** segment audio de conférence TEDx en dialecte tunisien (WAV 16 kHz mono).
- **Sortie :** transcription textuelle en tunisien, script mixte arabe/latin.
- **Objectif :** minimiser WER/CER sur les partitions officielles et comprendre *où* le modèle se trompe.

Difficultés principales : dialecte non standardisé, alternance codique, hésitations et répétitions, variabilité inter-locuteurs, faible volume de données, audio non redistribué (récupération depuis YouTube).

## 5. Objectifs et questions expérimentales

1. Charger et explorer TEDxTN, vérifier l'absence de fuite entre partitions.
2. Préparer un pipeline audio/texte reproductible.
3. Établir une baseline zero-shot et en tester les garde-fous de décodage.
4. Fine-tuner Whisper-small et comparer à la baseline.
5. Choisir le décodage sur la validation, évaluer le test une seule fois.
6. Analyser les erreurs (alphabet, orthographe, dialecte, hésitations, boucles).
7. Tester, à titre exploratoire, Whisper-medium sur le même test.

## 6. Description du jeu de données

Voir [dataset.md](dataset.md).

| Split | Talks | Segments | Heures | Mots | Segments avec audio |
|---|---:|---:|---:|---:|---:|
| Train | 97 | 15 703 | 22,67 | 205 752 | 13 596 |
| Validation | 5 | 731 | 1,13 | 11 249 | 546 |
| Test | 6 | 842 | 1,24 | 11 833 | 840 |

Les volumes recalculés correspondent à la Table 5 de l'article (écart de 77 segments seulement sur le train). L'audio n'étant pas distribué, 98 talks sur 108 ont pu être récupérés avec une couverture valide ; l'entraînement porte donc sur **13 596 segments (19,8 h)**. Le test (840 segments après filtrage de 2 segments) est complet.

![Profil linguistique](figures/profil_linguistique.png)

## 7. Alignement et prétraitement

- **Contrôle anti-fuite :** 0 talk commun entre partitions ; 21 segments de test (2,5 %) ont un texte identique à un segment du train, aucun de 5 mots ou plus ; OOV du test 9,63 %.
- **Filtrage :** durée hors [0,3 s ; 30 s] ou texte vide après normalisation → 29 segments retirés (27 train, 2 test) ; la validation est conservée entière.
- **Audio :** un WAV 16 kHz mono par talk, lu segment par segment ; log-mel 80 bandes, avec cache float16 optionnel.
- **Cibles d'entraînement :** transcriptions brutes (script et graphie du corpus conservés) ; la normalisation n'intervient que dans la métrique. Longueur des cibles : médiane 30 tokens, p99 141, max 221.
- **Trois niveaux de normalisation pour l'évaluation :** `basic` (principal), `ortho` (unification des graphies arabes), `raw`.

## 8. Méthodologie

Voir [methodology.md](methodology.md).

- **Baselines zero-shot :** standard, protégée (arabe forcé), protégée (langue auto).
- **Modèle adapté :** Whisper-small, fine-tuning complet, 3 000 pas, lr 1e-5, batch 8×2, fp16, gradient checkpointing, checkpoint sélectionné sur 300 segments de validation fixes.
- **Décodage :** six configurations comparées sur la validation ; règle fixée à l'avance (tolérance 0,5 point, protection maximale) ; application unique au test.
- **Métriques :** WER, CER, MER, WER orthographique et brut, IC95 % bootstrap par segments **et par talks**.

## 9. Modèles

Voir [models.md](models.md).

- **Modèle principal :** `openai/whisper-small` (244 M paramètres), compatible GPU T4.
- **Extension :** `openai/whisper-medium` (769 M) en float32, Adafactor, micro-batch 1 × accumulation 16, 125 pas sur 1 000 segments.

## 10. Expériences

Voir [experiments.md](experiments.md).

| ID | Expérience | Statut |
|---|---|---|
| E0 | Exploration du corpus, contrôle anti-fuite | Exécuté |
| E1 | Baselines zero-shot (standard / protégée arabe / langue auto) sur la validation | Exécuté |
| E2 | Baseline retenue sur le test | Exécuté |
| E3 | Fine-tuning Whisper-small (3 000 pas) | Exécuté |
| E4 | Sélection du décodage sur validation (6 configurations) | Exécuté |
| E5 | Évaluation finale sur le test + IC par talks | Exécuté |
| E6 | Analyse d'erreurs (catégories, confusions, exemples) | Exécuté |
| E7 | Extension Whisper-medium (125 pas) | Exécuté (exploratoire) |
| E8 | Ablation d'augmentation audio | Non exécutée (`RUN_AUGMENT_ABLATION=False`) |

## 11. Résultats

Voir [results.md](results.md) et [`tables/metrics_principales.csv`](tables/metrics_principales.csv).

| Système (test, 840 seg.) | WER norm. | CER | MER | IC95 % segments | IC95 % talks |
|---|---:|---:|---:|---|---|
| Zero-shot protégé (arabe) | 91,80 | 65,71 | 90,70 | [90,8 ; 92,8] | [86,5 ; 97,6] |
| Small fine-tuné, greedy | 62,47 | 35,62 | 52,13 | [56,0 ; 70,4] | [30,2 ; 121,2] |
| **Small fine-tuné, décodage robuste** | **47,46** | **26,96** | **45,15** | [44,8 ; 50,2] | [30,0 ; 71,9] |
| Medium fine-tuné (exploratoire) | 54,92 | 30,91 | 52,55 | [52,5 ; 57,3] | — |

Lecture :
- Le fine-tuning réduit le WER de **−44,3 points** (91,8 → 47,5 ; −48 % relatif) et le CER de −38,7 points.
- Le décodage robuste apporte à lui seul **−15 points** sur le test (62,5 → 47,5), contre −2,6 sur la validation (40,2 → 37,6) : l'essentiel du gain vient des boucles de `TEDx_Ooreedo_Nizar`.
- Le fine-tuné fait mieux que le zero-shot sur **5 talks sur 6** ; gain moyen par talk 43,7 points (IC95 % [24,2 ; 60,6]).
- Écart WER / WER orthographique : 0,3 point seulement → les variantes de graphie arabe ne sont pas la cause principale de l'erreur.

![Comparaison WER/CER](figures/comparaison_wer_cer.png)

## 12. Analyse des erreurs

Voir [error_analysis.md](error_analysis.md).

- Modèle final : **5 615 erreurs pour 11 831 mots** → 4 395 substitutions, 614 suppressions, 606 insertions.
- Catégories dominantes : substitutions lexicales 32,7 %, désaccords de script latin/arabe 18,1 %, quasi-homophones dialectaux 14,1 %, insertions 10,8 %, suppressions 10,5 %.
- Les segments entièrement latins (FOR) passent de 102,4 % à 39,0 % de WER ; les segments mixtes à 48,2 % et les segments entièrement arabes (TUN) à 46,8 %.
- Variabilité inter-talk : de 21,0 % à 114,0 % ; **anomalie** sur `TEDx_Ooreedo_Nizar`.

![WER par talk](figures/wer_par_talk_test.png)

## 13. Limites

Voir [limitations.md](limitations.md). En bref : entraînement court (≈ 3,5 époques contre 80 dans l'article), une seule graine, 6 talks de test, 12 talks sans audio valide (train et validation), talk de test probablement mal apparié, références sans orthographe standard, medium sous-doté en budget.

## 14. Reproductibilité

Voir [reproducibility.md](reproducibility.md). Notebook Colab/Drive avec `tedxtn_utils.py` ; checkpoints, prédictions et tableaux écrits sur Drive (`OUTPUT_DIR`) ; poids et audio non versionnés.

## 15. Conclusion

Whisper-small zero-shot est inutilisable en l'état sur TEDxTN (91,8 % de WER). Un fine-tuning de 3 000 pas, associé à un décodage choisi sur la validation, divise le WER par deux (47,5 %, CER 27,0 %), et le modèle reste bien plus précis sur les talks dont l'audio est sain (21 % à 62 % de WER). Le résultat est cependant tiré vers le haut par un talk anormal et reste loin de l'article (27,8 % de WER pour Whisper-small à 80 époques). La priorité pour la suite est de **vérifier l'audio du talk anormal**, puis d'allonger l'entraînement. Ce checkpoint est le composant ASR réutilisé par la Partie B.

## 16. Références

Voir [references.md](references.md).
