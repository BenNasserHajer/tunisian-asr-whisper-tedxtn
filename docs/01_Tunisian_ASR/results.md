# Résultats

## Tableau principal

| Système | Split | WER | IC95 % | CER | MER | WER ortho | WER raw | Segments |
|---|---|---:|---|---:|---:|---:|---:|---:|
| Zero-shot | validation | 97,37 | [94,2 ; 100,9] | 68,13 | 89,38 | 96,82 | 97,95 | 731 |
| Zero-shot | test | 102,15 | [98,7 ; 106,0] | 73,75 | 90,88 | 101,72 | 102,66 | 840 |
| Fine-tuné | validation | 36,16 | [34,1 ; 39,0] | 16,28 | 34,76 | 35,91 | 36,16 | 731 |
| **Fine-tuné** | **test** | **35,92** | [34,1 ; 37,9] | **17,55** | 34,54 | 35,62 | 35,92 | 840 |

- **Test : WER 102,1 → 35,9 (−66,2 pts, −65 % relatif) ; CER 73,8 → 17,5.**
- Les IC95 % ne se recouvrent pas ([98,7 ; 106,0] contre [34,1 ; 37,9]).
- Écart validation / test du modèle adapté faible (36,2 vs 35,9) : pas de signe de surapprentissage.
- Le zero-shot dépasse 100 % car il produit des boucles de répétition : les insertions s'ajoutent aux substitutions.
- Écart « orthographe » : WER − WER ortho = **0,3 point** (35,9 → 35,6).

## Comparaison avec l'article

| | WER | CER |
|---|---:|---:|
| Notre Whisper-small fine-tuné | 35,9 | 17,5 |
| Article, Whisper-small fine-tuné | 27,78 | 13,38 |
| Article, meilleur (w2v-BERT 2.0) | 21,37 | 8,34 |

Notre score est plus élevé. Explication probable : ≈ 3 époques contre 80 (non vérifiée par une expérience dédiée).

## Décomposition des erreurs (fine-tuné, test)

4 250 erreurs pour 11 831 mots de référence : **3 317 substitutions, 460 suppressions, 473 insertions**.

## Par type de segment (test)

| Type | Segments | Mots | Zero-shot | **Fine-tuné** | Article (w2v-BERT) |
|---|---:|---:|---:|---:|---:|
| FOR (tout latin) | 75 | 638 | 124,1 | **15,0** | 13,93 |
| MIXED | 551 | 9 282 | 103,9 | **35,6** | 21,31 |
| TUN (tout arabe) | 214 | 1 911 | 86,1 | **44,7** | 24,16 |

Même ordre que l'article (FOR < MIXED < TUN), écarts plus marqués. Les segments mixtes ne sont pas pires que les tunisiens purs, probablement car une partie de leurs mots (français) est bien reconnue — hypothèse non testée (`script_mismatch` ne pèse que 11,7 %).
Les WER par talk et par durée sont tracés dans le notebook (§7), sans valeurs chiffrées dans les sorties ; à lire avec prudence (6 talks, ~7 locuteurs).

## Synthèse des hypothèses

| Hypothèse | Verdict |
|---|---|
| H1 fine-tuning | **Confirmée** : 102,1 → 35,9 |
| H2 erreurs de forme | **Partielle** : 12,5 % des erreurs, WER ortho −0,3 pt seulement (la normalisation ne neutralise pas le script arabe/latin) |
| H3 types de segments | Ordre confirmé : FOR 15,0 < MIXED 35,6 < TUN 44,7 |
