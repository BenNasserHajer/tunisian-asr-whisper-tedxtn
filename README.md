# Traitement automatique de la parole tunisienne — corpus TEDxTN

Projet commun GenAI / NLP.
Groupe : Hajer Ibn Nasser - Sahar Saidani - Sourour Ben Miled 
Classe : IGL5

Ce projet traite la parole en dialecte tunisien à partir du corpus **TEDxTN** (Bougares et al., 2025) :

1. **ASR** : audio tunisien → transcription tunisienne (Whisper-small, zero-shot vs fine-tuné).
2. **Speech-to-Text Translation** : audio tunisien → anglais (approche directe vs pipeline ASR → NLLB).
3. **Extension 1 (optionnelle)** : normalisation orthographique du tunisien (règles).

4. **Extension 2 (optionnelle)** : identification de variantes régionales approchées du tunisien à partir du texte (TF-IDF + régression logistique, validation croisée groupée par talk).

## Organisation du dossier

```
.
├── README.md
├── requirements.txt
├── tedxtn_utils.py                  # fonctions communes aux 3 notebooks (chargement, métriques, analyse d'erreurs)
├── download_tedxtn_audio.py         # téléchargement de l'audio (108 talks) -> WAV 16 kHz mono
├── 01_Tunisian_ASR.ipynb            # Partie A (obligatoire)
├── 02_Speech_to_Text_Translation.ipynb   # Partie B (obligatoire)
├── 03_Text_Normalization.ipynb      # Extension 1 (optionnelle)
├── 04_Dialect_Identification.ipynb  # Extension 2 (optionnelle)
└── results/                         # CSV de résultats (voir ci-dessous)
```

Les notebooks créent `tedxtn_project_data/` (audio, cache Hugging Face, checkpoints, sorties). Ce dossier n'est **pas** livré.

## Ordre d'exécution

| Ordre | Notebook | Dépend de |
|---|---|---|
| 1 | `01_Tunisian_ASR.ipynb` | audio + `tedxtn_utils.py`. Produit `outputs/asr_results.csv`, `outputs/asr_test_predictions.csv` et le modèle `whisper-small-tedxtn-asr/best` |
| 2 | `02_Speech_to_Text_Translation.ipynb` | audio + `tedxtn_utils.py` ; `asr_test_predictions.csv` et le modèle ASR du notebook 01 (pour le pipeline S3/S4). Produit `outputs/st_results.csv`, `outputs/st_test_predictions.csv` |
| 3 | `03_Text_Normalization.ipynb` | `tedxtn_utils.py` ; `asr_test_predictions.csv` du notebook 01 (évaluation extrinsèque, optionnel). Produit `outputs/transcriptions_normalized.csv` |

Les notebooks 01 et 02 sont indépendants pour l'entraînement, mais 02 réutilise les sorties de 01 pour le pipeline en deux étapes.

## Dépendances

- Python 3.10+, GPU conseillé pour 01 et 02 (testé sur **Kaggle, GPU T4**). Le notebook 03 tourne sur CPU.
- Paquets : voir `requirements.txt` (`transformers>=4.46`, `datasets>=2.20`, `accelerate`, `soundfile`, `librosa`, `yt-dlp`, `sacrebleu`, `rapidfuzz`, `sentencepiece`, `huggingface_hub`, `matplotlib`, `seaborn`, `pandas`, `tqdm`, `scikit-learn`). COMET est optionnel (`unbabel-comet`, désactivé par défaut : `USE_COMET=False`).
- Outil système : **ffmpeg** (`apt-get install ffmpeg` sous Linux/Colab, `winget install Gyan.FFmpeg` sous Windows).

```bash
pip install -r requirements.txt
```

## Récupération des données

### Corpus textuel (CSV, traductions)
Téléchargé automatiquement par les notebooks depuis Hugging Face : <https://huggingface.co/datasets/fbougares/TEDxTN>.

### Audio
L'audio n'est **pas** redistribué avec ce dossier (volume important et licence CC BY-NC-ND 4.0). Il se récupère depuis YouTube avec le script fourni, qui télécharge les 108 talks listés dans `TEDxTN_URLS.txt` (dépôt Hugging Face), les convertit en WAV 16 kHz mono et vérifie leurs durées par rapport aux segments annotés.

Prérequis : `yt-dlp` et `ffmpeg` dans le PATH.

```bash
python download_tedxtn_audio.py --limit 2     # test rapide sur 2 talks
python download_tedxtn_audio.py               # tout télécharger (reprend là où il s'est arrêté)
python download_tedxtn_audio.py --cookies-from-browser chrome   # si YouTube demande de se connecter
```

Résultat : `tedxtn_project_data/audio/<audio_filename>.wav`, `tedxtn_project_data/youtube_urls.csv` et, en cas d'échec, `tedxtn_project_data/failed.csv` (corriger l'URL puis relancer). Les notebooks peuvent aussi appeler `U.ensure_audio`, qui télécharge l'audio manquant.

### Modèles
- Modèles de base : `openai/whisper-small` et `facebook/nllb-200-distilled-600M` (téléchargés automatiquement depuis Hugging Face).
- Modèles fine-tunés (poids non inclus) : à régénérer en exécutant les notebooks 01 (ASR) et 02 (traduction).

## Reproduction

### Sur Kaggle (configuration utilisée pour les résultats rapportés)
1. Créer un dataset Kaggle avec les WAV (`tedxtn-audio/audio`) et un autre avec `tedxtn_utils.py` (`tedxtn-code`).
2. Dans les notebooks, la cellule « Environnement d'exécution » copie ces fichiers depuis `/kaggle/input/...`. Adapter les chemins à votre compte.
3. Pour le notebook 02 (pipeline) et le notebook 03 (évaluation extrinsèque), ajouter en entrée la sortie du notebook 01 (`asr_test_predictions.csv`, et le modèle ASR `best` pour 02).

### Sur Colab ou en local
1. Placer `tedxtn_utils.py` à côté des notebooks.
2. Lancer `download_tedxtn_audio.py` (ou déposer les WAV dans `tedxtn_project_data/audio/`).
3. **Ne pas exécuter** la cellule de copie `/kaggle/input/...` au début des notebooks.
4. Exécuter 01, puis 02, puis 03.

Paramètres utiles : `QUICK_MODE = True` (test de fumée en quelques minutes), `MODEL_NAME` (whisper-medium / large-v3), `RUN_AUGMENT_ABLATION` (notebook 01, désactivé), `USE_COMET` (notebook 02, désactivé).


Durée indicative sur GPU T4 : environ 1 h 30 à 2 h pour le fine-tuning ASR (3 époques, whisper-small). Le notebook 02 prend environ 2 h sur la même configuration.


## Résultats principaux (test)

| Tâche | Système | Résultat |
|---|---|---|
| ASR | Whisper-small zero-shot | WER 102,1 % / CER 73,8 % |
| ASR | Whisper-small fine-tuné | **WER 35,9 % / CER 17,5 %** |
| ST (EN) | E2E zero-shot (S1) | BLEU 5,96 / chrF++ 24,8 |
| ST (EN) | **E2E fine-tuné (S2)** | **BLEU 19,92 / chrF++ 43,4** |
| ST (EN) | Pipeline ASR adapté + NLLB (S4) | BLEU 8,60 / chrF++ 31,2 |
| ST (EN) | Oracle (transcription humaine + NLLB, O1) | BLEU 12,13 / chrF++ 37,1 |

Les tableaux complets (validation, IC95 %, MER, WER orthographique) sont dans `results/asr_results.csv` et `results/st_results.csv`, et dans les sorties des notebooks.

**Extension 2 (identification de variantes, texte)** : sur 7 classes régionales approchées (62 talks), le meilleur modèle (TF-IDF caractères + LR) atteint une F1 macro de 0,182 (accuracy 22,0 %), contre 0,131 ± 0,010 pour des étiquettes permutées au hasard (p = 0,032) : un signal faible, non fiable pour identifier un dialecte.

## Limites principales
- Whisper-small, environ 3 époques (l'article : jusqu'à large-v3, 80 époques) : scores absolus inférieurs à l'article, seules les comparaisons relatives sont valides.
- Une seule langue cible (anglais), un seul tirage aléatoire, peu de locuteurs en test (forte variance).
- Catégories d'erreurs détectées par heuristiques, non annotées par des humains.
- Ablation d'augmentation audio non exécutée.
- Normalisation à base de règles uniquement ; évaluation manuelle sur 40 segments : 95,0 % ok, 2,5 % sous-normalisation, 2,5 % sur-normalisation.
- Identification de variantes : les classes correspondent au lieu de l'événement TEDx (aucune annotation dialectale ni identifiant de locuteur dans les CSV) ; peu de talks par classe (4 à 19) ; un signal en partie thématique.
## Références
- Bougares et al. (2025), *TEDxTN*, ArabicNLP. <https://aclanthology.org/2025.arabicnlp-main.22.pdf>
- Corpus : <https://huggingface.co/datasets/fbougares/TEDxTN>
- Radford et al. (2023), *Whisper* ; NLLB Team (2022), *No Language Left Behind* ; Post (2018), *sacreBLEU*.
