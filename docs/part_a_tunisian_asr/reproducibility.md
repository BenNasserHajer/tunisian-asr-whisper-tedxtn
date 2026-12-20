# Reproductibilité

## 1. Environnement observé

- **Plateforme :** Google Colab, GPU **Tesla T4**.
- **Bibliothèques :** `transformers ≥ 4.46`, `datasets ≥ 2.20`, `accelerate`, `soundfile`, `librosa`, `sacrebleu`, `rapidfuzz`, `huggingface_hub`, `matplotlib`, `seaborn`, `pandas`, `tqdm`, `torch`, `yt-dlp` (+ `ffmpeg`).
- Les versions exactes dépendent de l'image Colab au moment de l'exécution.
- **Fichier d'aide :** `tedxtn_utils.py` (chargement du corpus, normaliseurs, `ensure_audio`, `load_whisper`, `whisper_generate`, métriques, analyse d'erreurs) doit se trouver **dans le même dossier que le notebook**.

## 2. Données nécessaires

| Élément | Source |
|---|---|
| CSV TEDxTN | `fbougares/TEDxTN` via `huggingface_hub` (téléchargés par `U.load_tedxtn`) |
| Audio | Non distribué ; URL YouTube fournies par l'article, ou recherche par titre (`yt-dlp`) ; à déposer en `AUDIO_DIR/<audio_filename>.wav` (16 kHz mono) |
| `youtube_urls.csv` | `audio_filename,url` ; gabarit généré automatiquement |

Le dossier de travail est `tedxtn_project_data*` sur Google Drive (celui qui contient le plus de WAV est choisi automatiquement).

## 3. Structure attendue

```text
MyDrive/tedxtn_project_data/
  audio/                       # un WAV 16 kHz mono par talk
  hf_cache/                    # cache des CSV
  youtube_urls.csv
  audio_report.csv             # statut/couverture par talk
  outputs/
    whisper-small-tedxtn-asr/  # checkpoints, best/, log_history.json
    whisper-medium-tedxtn-asr/
    asr_results.csv, asr_test_summary.csv, asr_test_bootstrap_talk.csv
    asr_test_predictions.csv, asr_small_greedy_test_cache.csv, asr_medium_test_predictions.csv
/content/feat_cache/           # cache de features float16 (local, effacé au redémarrage)
```

## 4. Exécution

Les cellules partagent des variables et se lancent **dans l'ordre** (étapes 01 à 33). Chaque cellule de code indique « Quand l'exécuter » en première ligne.

| Objectif | Étapes |
|---|---|
| Premier passage complet | 01 → 30 (étapes optionnelles sautables, sauf 08 avant 09) |
| Réévaluer sans réentraîner | 02, 03, 04, 05, 10, 11, 13, 14, 15, 17, 18, 19, 20, 21, 21b, 22, puis 25 |
| Reprendre un entraînement interrompu | 02 → 14, 14b, puis 15 (reprise du dernier `checkpoint-N` tant que `N < MAX_STEPS`) |
| Tester medium | 02 → 14 (et 19), `RUN_MEDIUM=True`, puis 28 → 30 |
| Lecture des graphiques d'exploration | 02 → 09 |
| Démonstrations | `RUN_DEMO = True`, puis 31 → 33 |

Paramètres clés (étape 03) : `MODEL_NAME="openai/whisper-small"`, `BATCH=8`, `GRAD_ACC=2`, `LR=1e-5`, `WARMUP_STEPS=300`, `MAX_STEPS=3000`, `EVAL_EVERY=500`, `DEV_TRACK_N=300`, `MIN_DUR=0.3`, `MAX_DUR=30.0`, `NUM_BEAMS=1` (le décodage robuste est sélectionné sur validation), `MEDIUM_TRAIN_N=1000`, `MEDIUM_DEV_N=150`, `MEDIUM_STEPS=125`, `QUICK_MODE=False` (le mode rapide donne des résultats non comparables).

## 5. Artefacts produits (hors dossier, sur Drive)

Checkpoints small et medium, journaux d'entraînement, prédictions du test, tableaux de métriques et IC. Les **CSV de `OUTPUT_DIR` font foi** : les métriques sont toujours recalculées avec le code de la session, seules les hypothèses sont relues depuis le cache (si le fichier est plus récent que les poids et couvre exactement les mêmes segments).

## 6. Régénérer les tables et figures de cette documentation

Les tableaux de `tables/` reprennent les sorties du notebook. Les figures `courbe_apprentissage.png`, `distributions_corpus.png` et `profil_linguistique.png` sont extraites du notebook ; les autres sont régénérées par un script matplotlib à partir des métriques rapportées :

```bash
pip install matplotlib
python make_assets.py   # écrit tables/*.csv et figures/*.png
```

## 7. Limites de reproductibilité

- Dépendance à Colab/Drive et à des chemins absolus.
- Poids fine-tunés et audio non inclus ; l'audio TEDxTN doit être obtenu séparément (licence CC BY-NC-ND 4.0).
- Les résultats rapportés viennent d'une exécution unique (une graine) ; une relance avec un autre jeu de WAV valides peut les modifier, notamment si l'audio du talk `TEDx_Ooreedo_Nizar` est corrigé.
