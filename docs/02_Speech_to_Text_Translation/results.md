# Résultats

## Scores (test, 839 segments)

| Id | Système | BLEU | BLEU sans ponct. | chrF++ | Ratio longueur |
|---|---|---:|---:|---:|---:|
| S1 | E2E zero-shot | 5,96 | 7,45 | 24,83 | 1,20 |
| **S2** | **E2E fine-tuné** | **19,92** | **19,90** | **43,40** | 1,06 |
| S3 | Pipeline zero-shot | 2,03 | 2,25 | 17,20 | 1,49 |
| S4 | Pipeline ASR adapté + NLLB | 8,60 | 9,15 | 31,19 | 1,19 |
| O1 | Oracle | 12,13 | 13,21 | 37,12 | 1,17 |

Article (BLEU sans ponct.) : small zero-shot 5,70 ; small fine-tuné 18,53 ; large-v3 fine-tuné 25,68. Le test diffère légèrement (839 vs 842 segments).

## Significativité (bootstrap apparié, Δ BLEU)

| Comparaison | Δ BLEU | IC95 % | Verdict |
|---|---:|---|---|
| S2 vs S1 (adaptation E2E) | +14,00 | [12,94 ; 15,29] | significatif |
| S4 vs S3 (ASR adapté) | +6,58 | [5,67 ; 7,48] | significatif |
| S2 vs S4 (E2E vs pipeline) | +11,35 | [10,23 ; 12,66] | significatif |
| O1 vs S4 (perte due à l'ASR) | +3,54 | [2,46 ; 4,67] | significatif |

## Par type de segment (chrF++)

| Type | n | O1 | S1 | S2 | S3 | S4 |
|---|---:|---:|---:|---:|---:|---:|
| FOR | 74 | 51,8 | 55,3 | 60,7 | 18,1 | 45,1 |
| MIXED | 551 | 37,3 | 24,5 | 44,1 | 17,0 | 31,4 |
| TUN | 214 | 33,0 | 18,7 | 36,1 | 17,9 | 27,0 |

Sur le français pur, S1 (zero-shot) fait mieux que l'oracle : Whisper gère le français nativement.

## Propagation des erreurs ASR (chrF++ selon le WER du segment)

| WER ASR | n | O1 | S4 | S2 |
|---|---:|---:|---:|---:|
| 0 % | 81 | 51,4 | 51,4 | 66,5 |
| (0, 15] | 109 | 39,8 | 38,9 | 54,2 |
| (15, 30] | 199 | 36,5 | 33,8 | 47,0 |
| (30, 50] | 215 | 38,0 | 29,5 | 39,2 |
| > 50 % | 235 | 33,9 | 20,1 | 29,7 |

## Interprétation

- **Zero-shot : l'E2E bat le pipeline** (7,45 vs 2,25) : l'ASR zero-shot (WER > 100 %) produit des boucles que NLLB traduit fidèlement (11,3 % des segments de S3).
- **Coût de l'ASR** : 4,1 BLEU (O1 vs S4). Mais O1 (13,2) reste très inférieur à S2 (19,9) : **l'essentiel de l'écart E2E/pipeline ne vient pas de l'ASR**.
- **Réserve sur H3** : même sur les 81 segments à WER 0 %, S2 obtient 66,5 chrF++ contre 51,4 pour le pipeline. L'avantage de S2 reflète surtout l'**adaptation au domaine et au style des références**, pas l'avantage intrinsèque de l'approche directe.
- **Toutes les tranches** : l'E2E reste meilleur, mais n'est pas immunisé (segment #142 : le pipeline répète « Good good good… »).
