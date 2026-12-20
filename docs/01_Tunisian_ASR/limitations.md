# Limites, pistes, reproduction

## Limites
- **Données** : ~22,7 h d'entraînement, 11 villes, 130 locuteurs ; peu de locuteurs en test (≈ 7) → forte variance.
- **Calcul** : Whisper-small, ≈ 3 époques (article : 80 époques, jusqu'à large-v3) ; **une seule graine**.
- **Annotation** : pas d'orthographe unique → le WER mêle erreurs acoustiques et écarts de convention ; catégories d'erreurs heuristiques.
- **Audio** : issu de YouTube (qualité variable) ; correspondance titre → vidéo à vérifier si la recherche automatique est utilisée.
- **Décalage train/test** : le test contient 65,4 % de segments mixtes (46,4 % en train) et 25,5 % de tunisien pur (48,2 % en train) → scores non comparables entre splits.
- **Hallucinations résiduelles** : boucles de répétition sur quelques segments difficiles, qui gonflent le WER (pas de pénalité de répétition ni de beam search).
- **Pas de modèle de langage externe.**
- **Ablation d'augmentation non réalisée** (`RUN_AUGMENT_ABLATION=False`) : seule la comparaison zero-shot / fine-tuné est évaluée.
- Pas de valeurs chiffrées pour le WER par talk et par durée (graphiques uniquement).

## Pistes (non réalisées)
1. Modèles plus grands (medium / large-v3) ou encodeurs auto-supervisés avec tête CTC (w2v-BERT 2.0).
2. Décodage par faisceaux, pénalité de répétition ; modèle de langage tunisien.
3. **Évaluation insensible au script** (translittération latin ↔ arabe avant le WER) et normalisation CODA* ([notebook 03](../03_Text_Normalization/README.md)).
4. Entraîner plus longtemps ; plusieurs graines.
5. Pré-entraînement continu sur d'autres corpus tunisiens (TARIC, TunSwitch, LinTo) ; augmentation audio (vitesse ×0,9/1,0/1,1, bruit SNR 10–30 dB).

## Reproduction
- **Environnement** : Kaggle, GPU Tesla T4 ; `transformers ≥ 4.46`, `datasets ≥ 2.20`, `accelerate`, `librosa`, `soundfile`, `sacrebleu`, `rapidfuzz`, `yt-dlp`, `ffmpeg`.
- **Fichier d'aide** `tedxtn_utils.py` à côté du notebook.
- **Audio** : `tedxtn_project_data/audio/<audio_filename>.wav` (16 kHz mono), ou `U.ensure_audio` (URL / recherche par titre).
- **Exécution** : cellules dans l'ordre ; `QUICK_MODE=True` pour un test de fumée (résultats non comparables).
- **Sorties** : `outputs/asr_results.csv`, `outputs/asr_test_predictions.csv` (réutilisé par les notebooks 02 et 03).
- Poids et audio non versionnés ; résultats issus d'une exécution unique.

## Références
- Bougares et al. (2025), *TEDxTN*, ArabicNLP — https://aclanthology.org/2025.arabicnlp-main.22
- Radford et al. (2022), *Whisper*, arXiv:2212.04356.
- Habash et al. (2018), *CODA\**, LREC. Talafha et al. (2023), arXiv:2306.02902.
