# 01 — ASR tunisien (Partie A)

Reconnaissance automatique de la parole tunisienne (dialecte + alternance codique arabe/français/anglais) sur le corpus **TEDxTN** (`fbougares/TEDxTN`), avec **Whisper-small**.
Notebook source : `01_Tunisian_ASR.ipynb` (dernière version). Tous les chiffres viennent des sorties enregistrées dans le notebook.

## Contenu du dossier

| Fichier | Rôle |
|---|---|
| **README.md** (ce fichier) | Vue d'ensemble, résultats clés, conclusions |
| [dataset.md](dataset.md) | Corpus, statistiques, profil linguistique, audio, anti-fuite |
| [methodology.md](methodology.md) | Systèmes, hyperparamètres, protocole d'évaluation |
| [results.md](results.md) | Tableaux de résultats, par type de segment, hypothèses |
| [error_analysis.md](error_analysis.md) | Catégories d'erreurs, confusions, exemples |
| [limitations.md](limitations.md) | Limites, pistes d'amélioration, reproduction |

## Problème

- **Entrée** : segment audio TEDx en tunisien (WAV 16 kHz mono). **Sortie** : texte en script mixte (arabe pour le tunisien, latin pour les emprunts).
- **Difficultés** : dialecte sans orthographe standard, code-switching, hésitations, peu de données (22,7 h), audio non redistribué.

## Approche

1. Baseline **zero-shot** de `whisper-small` (arabe forcé, tâche `transcribe`, greedy).
2. **Fine-tuning complet** de Whisper-small (3 000 pas, batch effectif 16, T4), meilleur checkpoint choisi sur le WER de validation.
3. Évaluation WER / CER / MER avec IC95 % (bootstrap), par type de segment.
4. Analyse d'erreurs (11 catégories automatiques).

## Résultats clés

| Système | Split | WER | IC95 % | CER |
|---|---|---:|---|---:|
| Zero-shot | validation | 97,4 | [94,2 ; 100,9] | 68,1 |
| Zero-shot | test | 102,1 | [98,7 ; 106,0] | 73,8 |
| Fine-tuné | validation | 36,2 | [34,1 ; 39,0] | 16,3 |
| **Fine-tuné** | **test (840 seg.)** | **35,9** | [34,1 ; 37,9] | **17,5** |

- Fine-tuning : **−66,2 points de WER** (−65 % relatif), CER 73,8 → 17,5.
- Pas de surapprentissage visible : 36,2 % (validation) contre 35,9 % (test).
- WER par type de segment (test) : **FOR 15,0 < MIXED 35,6 < TUN 44,7**.
- Référence de l'article : Whisper-small fine-tuné 27,78 % WER / 13,38 % CER (80 époques) ; meilleur modèle (w2v-BERT 2.0) 21,37 % / 8,34 %.

## À retenir

- **H1 confirmée** : le zero-shot dépasse 100 % de WER (boucles de répétition = insertions) ; le fine-tuning le ramène à 35,9 %.
- **H2 partiellement vérifiée** : seulement 12,5 % des erreurs sont de forme (script 11,7 %, orthographe 0,8 %) ; le WER « ortho » ne gagne que 0,3 point.
- **H3 vérifiée dans l'ordre, pas dans l'ampleur** : même classement que l'article, avec des écarts plus marqués ; le tunisien pur est le plus difficile.
- Les erreurs restantes sont surtout **lexicales (34,7 %)** et **phonétiques proches (18,0 %)**.
- L'écart avec l'article vient probablement du budget d'entraînement (≈ 3 époques contre 80), hypothèse non testée.
- Les prédictions de test sont réutilisées par [02](../02_Speech_to_Text_Translation/README.md) et [03](../03_Text_Normalization/README.md).
