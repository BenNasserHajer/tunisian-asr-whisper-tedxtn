# Partie A — ASR tunisien (TEDxTN)

Documentation technique de la **Partie A : reconnaissance automatique de la parole tunisienne (ASR)** sur le corpus TEDxTN. Elle s'appuie sur les résultats enregistrés dans `01_Tunisian_ASR.ipynb` (version exécutée `01_Tunisian_ASR_FINAL.ipynb`).

## Contenu

- [`doc.md`](doc.md) — **Livrable principal** : rapport technique complet et autonome.
- [`methodology.md`](methodology.md) — Protocole expérimental et d'évaluation.
- [`dataset.md`](dataset.md) — Corpus, statistiques, profil linguistique, audio, contrôles.
- [`models.md`](models.md) — Modèles, configurations et hyperparamètres.
- [`experiments.md`](experiments.md) — Inventaire des expériences et statut d'exécution.
- [`results.md`](results.md) — Résultats quantitatifs et interprétation.
- [`error_analysis.md`](error_analysis.md) — Catégories d'erreurs, confusions, exemples.
- [`limitations.md`](limitations.md) — Limites et pistes d'amélioration.
- [`reproducibility.md`](reproducibility.md) — Reproduire les expériences.
- [`references.md`](references.md) — Références.
- [`AUDIT.md`](AUDIT.md) — Exigences du sujet vs preuves disponibles.
- [`figures/`](figures/) — Graphiques (certains extraits du notebook, d'autres régénérés).
- [`tables/`](tables/) — Tableaux CSV des résultats.
- [`resume_part_a_fr.pdf`](resume_part_a_fr.pdf) — Résumé en français (PDF).

## Résultats en un coup d'œil (test, 840 segments)

| Système | WER norm. | CER |
|---|---:|---:|
| Whisper-small zero-shot protégé | 91,80 | 65,71 |
| Whisper-small fine-tuné, greedy | 62,47 | 35,62 |
| **Whisper-small fine-tuné, décodage robuste** | **47,46** | **26,96** |
| Whisper-medium fine-tuné (exploratoire, 125 pas) | 54,92 | 30,91 |

Anomalie documentée : le talk `TEDx_Ooreedo_Nizar` reste à 114 % de WER (audio probablement mal apparié) ; sans lui, le modèle final est à ≈ 38,8 %. Voir [`error_analysis.md`](error_analysis.md).

## Portée

1. **Baselines zero-shot** de `openai/whisper-small` (standard, protégée arabe, protégée langue auto).
2. **Fine-tuning** de Whisper-small sur TEDxTN, sélection du décodage sur la validation.
3. **Extension exploratoire** : fine-tuning court de Whisper-medium sur un sous-échantillon.
4. **Analyse d'erreurs** automatique et qualitative.

Aucun poids ni fichier audio n'est versionné dans ce dossier. Le checkpoint fine-tuné est réutilisé par la Partie B (`02_Speech_to_Text_Translation.ipynb`).
