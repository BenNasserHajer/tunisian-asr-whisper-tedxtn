# Limites et pistes

## Limites
- **Comparaison favorable à l'E2E par construction** : NLLB non adapté (S5 non exécuté), l'E2E fine-tuné sur TEDxTN. C'est la principale réserve.
- **Une seule langue cible** (anglais).
- **Test restreint** : 839 segments, 6 talks ; ne pas sur-interpréter des écarts d'un point de BLEU.
- **Budget limité** : Whisper-small, ~3 époques (l'article : large-v3, 80 époques) → seules les comparaisons relatives sont valides.
- **Références uniques et libres** : BLEU pénalise les paraphrases ; détecteurs d'erreurs heuristiques ; COMET non calculé.
- Pipeline avec une seule hypothèse ASR (pas de n-best).
- **Incohérence à signaler** : le notebook affiche un WER ASR de 35,9 % (fine-tuné) et 102,1 % (zero-shot) pour `asr_test_predictions.csv`, alors que le [rapport du notebook 01](../01_Tunisian_ASR/results.md) donne 47,46 % et 91,80 %. Les sorties ASR utilisées ici viennent probablement d'une autre exécution ou configuration de décodage ; à vérifier avant de croiser les deux parties.

## Pistes (non réalisées)
- Exécuter **S5** (NLLB fine-tuné) pour une comparaison équitable ; calculer COMET.
- Whisper medium / large-v3 ; encodeur w2v-BERT-2.0 + décodeur NLLB.
- Augmentation par pseudo-étiquettes (traduction des transcriptions) et distillation pipeline → E2E.
- Faisceaux plus larges, post-édition des disfluences, évaluation humaine ciblée sur le code-switching.

## Références
- Bougares et al. (2025), *TEDxTN*, ArabicNLP.
- Radford et al. (2022), *Whisper*. NLLB Team (2022), arXiv:2207.04672.
- Post (2018), sacreBLEU. Popović (2017), chrF++. Koehn (2004), bootstrap.
