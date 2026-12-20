# Méthodologie

## Données
- TEDxTN : chaque segment = triplet (audio, transcription tunisienne, traduction anglaise). Anglais = seule langue cible disponible.
- Splits officiels (talks disjoints). Après filtrage (durée ∈ [0,3 s ; 30 s], textes non vides) : **train 15 666 (22,63 h), validation 730, test 839**.
- Traductions **libres** (naturelles, disfluences conservées) : ratio médian cible/source ≈ 1,2.
- Audio et sorties ASR réutilisés du notebook 01 (`asr_test_predictions.csv`, 840 segments).

## Systèmes

**E2E (S1, S2)** : Whisper-small en tâche `translate`, langue déclarée `arabic` (le tunisien n'existe pas dans Whisper).
S2 : fine-tuning complet, cibles = traductions anglaises précédées de `<|ar|><|translate|>`.

| Hyperparamètre S2 | Valeur |
|---|---|
| Batch | 8 × 2 accumulation = 16 |
| LR / warm-up | 1e-5 / 300 pas |
| Pas | 3 000, évaluation tous les 500 |
| Précision | fp16 + gradient checkpointing |
| Meilleur checkpoint | **BLEU de validation** |
| Décodage | `max_new_tokens=128`, 1 faisceau |

**Pipeline (S3, S4)** : ASR (Whisper) → **NLLB-200-distilled-600M** (`aeb_Arab` → `eng_Latn`), NLLB non adapté.
**Oracle (O1)** : transcription humaine → NLLB. Donne la borne supérieure de l'étape MT et isole la perte due à l'ASR.

## Métriques
- **BLEU** (sacreBLEU, 13a, casse conservée) et **BLEU sans ponctuation** (protocole de l'article).
- **chrF++** : plus robuste sur segments courts et morphologie.
- **COMET** : prévu, non exécuté.
- **Bootstrap apparié** (Koehn, 2004, 300 rééchantillonnages) : différence significative si l'IC95 % de l'écart exclut 0.

## Hypothèses testées
- H1 : le zero-shot E2E est faible, le fine-tuning apporte un gain important.
- H2 : le pipeline est limité par les erreurs ASR (écart oracle − pipeline).
- H3 : l'E2E adapté est compétitif avec le pipeline.
