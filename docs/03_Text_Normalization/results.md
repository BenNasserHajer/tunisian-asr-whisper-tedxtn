# Résultats

## 1. Variation orthographique (corpus brut)

| Phénomène | Forme A | Forme B |
|---|---:|---:|
| Alif `ا` vs `أ إ آ` | 110 023 | 27 657 (20,1 %) |
| `ي` vs `ى` | 64 710 | 4 525 (6,5 %) |
| `و` vs `ؤ` | 45 066 | 232 (0,5 %) |
| `ق` vs `ڨ گ` | 13 412 | 0 |
| Allongements | — | 69 |
| Diacritiques, tatwîl | — | 0 |

Au total, **314 mots (1,0 % du vocabulaire)** ont au moins deux graphies : l'orthographe est déjà assez homogène, ce qui limite le gain attendu. (La ligne `ة` vs `ه` ne mesure pas une variation : `ه` est une lettre courante.)

## 2. Évaluation intrinsèque (train)

| Niveau | Vocabulaire | Hapax | OOV test (tokens) | OOV test (types) |
|---|---:|---:|---:|---:|
| L0 | 30 309 | 56,09 % | 9,63 % | 25,26 % |
| L1 | 30 307 | 56,09 % | 9,63 % | 25,26 % |
| L2 | 29 958 | 55,89 % | 9,45 % | 24,96 % |
| L3 | 29 953 | 55,90 % | 9,71 % | 24,99 % |
| L4 | 29 953 | 55,90 % | 9,71 % | 24,99 % |

- Le vocabulaire baisse de 1,2 % seulement.
- L'OOV remonte en L3 : les hésitations (≈ 3,3 % des tokens) sont très fréquentes donc bien couvertes ; les retirer réduit le dénominateur.
- 0,28 % des segments deviennent vides après L3.

## 3. Évaluation extrinsèque : WER de l'ASR selon le niveau

| Système | L1 | L2 | L3 | L4 |
|---|---:|---:|---:|---:|
| Zero-shot | 102,15 | 101,72 | 102,10 | 102,11 |
| Fine-tuné | 35,92 | 35,62 | 35,94 | 35,96 |

La part du WER due à l'orthographe est ≈ **0,3 point** et disparaît en L3. C'est une **borne haute** : la fusion de formes baisse mécaniquement le WER. Le WER de L4 n'est pas comparable (tokenisation différente).

## 4. Analyse manuelle (40 segments : 15 TUN + 25 MIXED, graine 7)

| Jugement | % | Sens |
|---|---:|---|
| `ok` | **95,0** | normalisation correcte |
| `under` | 2,5 | variante non unifiée (fragments d'hésitation `ي`, `م`) |
| `over` | 2,5 | fusion abusive (`وحدة` « une » → `وحده` « seul ») |

Le brouillon d'annotation est à confirmer par le groupe ; échantillon petit, une seule lecture.
