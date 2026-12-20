# Audit — Partie A (ASR tunisien)

## 1. Résumé

La Partie A est **implémentée et documentée** dans `01_Tunisian_ASR.ipynb` : exploration, contrôle anti-fuite, baselines zero-shot, fine-tuning de Whisper-small, sélection du décodage sur validation, évaluation avec IC par talks, analyse d'erreurs, extension medium. Les risques d'audit principaux sont (i) un talk de test probablement mal apparié, (ii) 12 talks sans audio valide, (iii) l'absence d'artefacts lourds (poids, prédictions) dans ce dossier.

## 2. Exigences du sujet vs preuves

| Exigence (Partie A) | Statut | Preuve | Commentaire |
|---|---|---|---|
| Explorer le corpus, identifier audio et transcriptions | Satisfait | Notebook §2–3, `dataset.md` | CSV + audio récupéré par talk, couverture contrôlée. |
| Caractéristiques : nombre, durées, longueurs, répartition, particularités | Satisfait | `dataset_stats.csv`, `types_segments.csv`, figures | Table 5 de l'article recalculée ; profil linguistique et vocabulaire. |
| Train / validation / test sans fuite | Satisfait | Étape 09, `dataset.md` §4 | 0 talk commun ; 21 segments de test (2,5 %) dont le texte existe dans le train. |
| Baseline | Satisfait | Étape 14, `results.md` §1 | Whisper-small zero-shot, trois configurations. |
| Fine-tuning d'un modèle moderne | Satisfait | Étapes 14b–16, `models.md` | Whisper-small, 3 000 pas ; medium exploratoire. |
| Comparaison baseline vs adapté | Satisfait | `results.md`, `comparaison_wer_cer.png` | 91,8 → 62,5 → 47,5 % de WER (test). |
| WER, CER et autres métriques | Satisfait | `metrics_principales.csv` | WER, CER, MER, WER ortho/raw, IC par segments et par talks. |
| Analyse des erreurs et difficultés propres au tunisien | Satisfait | `error_analysis.md` | 11 catégories, confusions, exemples, hésitations, scripts. |
| Augmentation audio (facultatif) | Non réalisé | Étape 26 désactivée | Code présent, non exécuté. |
| Notebook autonome (titre, objectifs, intro, méthodo, résultats, limites, conclusion, références) | Satisfait | Notebook §0–13 | |
| README et reproductibilité | Satisfait | `README.md`, `reproducibility.md` | Dépendance à Colab/Drive. |

## 3. Preuves disponibles

- **Code / notebook :** `01_Tunisian_ASR.ipynb` (exécuté) et `tedxtn_utils.py`.
- **Documentation :** ce dossier ; chiffres repris des sorties du notebook.
- **Figures :** trois extraites du notebook, les autres régénérées à partir des mêmes chiffres.
- **Sur Drive (non versionnés ici) :** poids, prédictions, `asr_results.csv`, `asr_test_summary.csv`, `asr_test_bootstrap_talk.csv`.

## 4. Écarts et risques

| Risque | Impact | Recommandation |
|---|---|---|
| Talk `TEDx_Ooreedo_Nizar` à 114 % de WER, hypothèses sans rapport | Surestimation de l'erreur du modèle (≈ +8,7 points) | Écouter le WAV, le retélécharger, recalculer le test. |
| 12 talks sans audio valide | Entraînement sur ≈ 87 % du train, validation sur 546 / 731 segments | Récupérer les talks manquants (URL de l'article). |
| Valeurs de la courbe d'apprentissage lues sur la figure | Précision ±0,5 | Relire `log_history.json` sur Drive. |
| Pas d'export des prédictions dans ce dossier | Audit moins direct | Joindre `asr_test_predictions.csv` si la taille le permet. |
| Poids non versionnés | Réexécution nécessaire | Publier le checkpoint ou un lien contrôlé. |
| Entraînement court, une graine | Performance sous-optimale, variance inconnue | Allonger l'entraînement, répéter les runs. |
| Cellules de démonstration et d'ablation non exécutées | Pas de preuve pour ces éléments | Les présenter comme « non exécutés ». |

## 5. Conclusion

La documentation permet de décrire et défendre le travail réalisé : données, méthode, résultats chiffrés, analyse critique et limites sont cohérents avec les sorties du notebook. Pour une validation sans ambiguïté, il reste à lever l'anomalie du talk `TEDx_Ooreedo_Nizar` et à joindre les artefacts de prédiction.
