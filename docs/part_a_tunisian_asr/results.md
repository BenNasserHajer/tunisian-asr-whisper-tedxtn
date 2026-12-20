# Résultats

Source : sorties enregistrées dans `01_Tunisian_ASR_FINAL.ipynb` (étapes 14, 17, 19, 20, 21, 21b, 29) et tableaux consolidés dans [`tables/`](tables/). Scores en pourcentage ; `WER norm.` = normalisation `basic` (score principal).

## 1. Résultats principaux

### Validation (546 segments avec audio)

| Système | WER norm. | CER | MER | WER ortho | WER raw | IC95 % segments |
|---|---:|---:|---:|---:|---:|---|
| Zero-shot standard | 96,60 | 67,11 | 89,56 | — | — | — |
| Zero-shot protégé, arabe (retenue) | 89,48 | 60,90 | 88,72 | 88,89 | 89,76 | [88,3 ; 90,6] |
| Fine-tuné, greedy | 40,18 | 18,79 | 38,24 | 39,91 | 40,18 | [37,3 ; 43,9] |
| **Fine-tuné, décodage robuste** | **37,61** | **16,73** | 36,51 | 37,34 | 37,62 | [36,0 ; 39,3] |

### Test (840 segments)

| Système | WER norm. | CER | MER | WER ortho | WER raw | IC95 % segments | IC95 % talks |
|---|---:|---:|---:|---:|---:|---|---|
| Zero-shot protégé, arabe | 91,80 | 65,71 | 90,70 | 91,37 | 91,97 | [90,8 ; 92,8] | [86,5 ; 97,6] |
| Fine-tuné, greedy | 62,47 | 35,62 | 52,13 | 62,17 | 62,47 | [56,0 ; 70,4] | [30,2 ; 121,2] |
| **Fine-tuné, décodage robuste** | **47,46** | **26,96** | 45,15 | 47,13 | 47,46 | [44,8 ; 50,2] | [30,0 ; 71,9] |
| Whisper-medium (exploratoire) | 54,92 | 30,91 | 52,55 | 54,52 | — | [52,5 ; 57,3] | — |

![Comparaison WER/CER](figures/comparaison_wer_cer.png)

Gains sur le test (zero-shot → fine-tuné robuste) : **WER −44,3 points (−48 % relatif)**, CER −38,8 points (−59 % relatif).

Référence article (Whisper-small fine-tuné, test, 80 époques) : WER 27,78 / CER 13,38 ; meilleur système (w2v-BERT 2.0) : 21,37 / 8,34. Les chiffres ne sont pas directement comparables (protocole, normalisation, nombre d'époques, audio disponible).

## 2. Sélection du décodage (validation)

Source : [`tables/decodage_validation.csv`](tables/decodage_validation.csv).

| Configuration | WER | CER | MER |
|---|---:|---:|---:|
| **beams=4, no_repeat=4 + collapse** | **37,61** | 16,73 | 36,51 |
| beams=4, no_repeat=4 | 37,62 | 16,74 | 36,52 |
| beams=1, no_repeat=0 + collapse | 38,29 | 17,83 | 37,11 |
| beams=1, no_repeat=4 + collapse | 39,74 | 18,02 | 38,45 |
| beams=1, no_repeat=4 | 39,76 | 18,03 | 38,46 |
| beams=1, no_repeat=0 (greedy) | 40,18 | 18,79 | 38,24 |

Seules les deux configurations à 4 faisceaux (37,61 et 37,62) respectent la tolérance de 0,5 point ; à protection égale, la règle retient celle qui cumule le plus de protections, ici avec nettoyage des boucles.

Sur la validation, l'apport du décodage robuste reste modeste (−2,6 points). Sur le test il est de **−15,0 points**, parce que le greedy produit des boucles sur un talk précis (voir §5).

## 3. Décomposition des erreurs (test)

Source : [`tables/decomposition_sdi.csv`](tables/decomposition_sdi.csv).

| Système | Substitutions | Suppressions | Insertions | Total | WER |
|---|---:|---:|---:|---:|---:|
| Zero-shot | 7 091 (59,9) | 3 626 (30,6) | 144 (1,2) | 10 861 | 91,8 |
| Fine-tuné robuste | 4 395 (37,1) | 614 (5,2) | 606 (5,1) | 5 615 | 47,5 |

(Entre parenthèses : points de WER sur 11 831 mots de référence.)

![Décomposition](figures/decomposition_erreurs.png)

Lecture :
- Le zero-shot **omet** près d'un mot sur trois (30,6 points) : la cause exacte n'est pas analysée (arrêt prématuré, texte rendu dans une autre langue, etc.).
- Le fine-tuning réduit surtout les suppressions (−25,4 points) et les substitutions (−22,8 points).
- Les **insertions augmentent** (1,2 → 5,1) : le modèle adapté transcrit davantage, donc se trompe aussi davantage en ajoutant des mots, y compris des hésitations.

## 4. Courbe d'apprentissage (small)

![Courbe d'apprentissage](figures/courbe_apprentissage.png)

Valeurs du WER/CER de validation (300 segments fixes, lues sur la courbe, ±0,5) : [`tables/courbe_apprentissage.csv`](tables/courbe_apprentissage.csv).

| Pas | WER val ≈ | CER val ≈ |
|---:|---:|---:|
| 500 | 51,3 | 24,2 |
| 1 000 | 43,5 | 20,4 |
| 1 500 | 42,8 | 19,9 |
| 2 000 | 40,5 | 18,5 |
| 2 500 | 40,8 | 19,5 |
| 3 000 | 40,2 | 18,8 |

La perte d'entraînement passe d'environ 4,5 à environ 0,5–0,7. Le WER de validation chute vite puis plafonne après ≈ 2 000 pas ; avec 300 segments, les différences de ±0,5 point entre pas voisins ne sont pas significatives.

## 5. Variabilité par talk (test)

Source : [`tables/wer_par_talk_test.csv`](tables/wer_par_talk_test.csv).

| Talk | Mots | Zero-shot | FT greedy | **FT robuste** |
|---|---:|---:|---:|---:|
| Pink_Banana… Raya Ben Guiza | 2 139 | 96,1 | 20,8 | **21,0** |
| Be_the_woman… Sarah Arbi | 1 690 | 81,4 | 25,7 | **27,1** |
| What_I_can_do_in_Tunisia… Rabii Ben Brahim | 2 237 | 86,1 | 34,6 | **34,5** |
| The_invisible_war_of_leadership… Achref Aouadi | 2 276 | 89,0 | 48,0 | **46,7** |
| La_Reconversion_Vers_La_Passion… Teyssir Ksouri | 2 127 | 97,4 | 66,0 | **62,0** |
| **TEDx_Ooreedo_Nizar** | 1 362 | 103,3 | 238,0 | **114,0** |

![WER par talk](figures/wer_par_talk_test.png)

- Le fine-tuné bat le zero-shot sur **5 talks sur 6** ; gain moyen par talk **43,7 points**, IC95 % par talks [24,2 ; 60,6].
- Le talk `TEDx_Ooreedo_Nizar` est le seul où le fine-tuning **dégrade** (−10,7 points). En greedy, il compte 1 898 insertions (139 % des mots de référence) et 21 segments en boucle ; le décodage robuste supprime les boucles mais laisse 114 % de WER dont 1 156 substitutions pour 1 362 mots de référence.
- **Analyse de sensibilité** (le test officiel n'est pas modifié) : sans ce talk, le WER du fine-tuné greedy est de **39,6 %** et celui du modèle robuste d'environ **38,8 %** (4 062 erreurs / 10 469 mots).

## 6. Par type de segment (test)

Source : [`tables/wer_par_type_segment.csv`](tables/wer_par_type_segment.csv).

| Type | Part des segments | Zero-shot | FT greedy | FT robuste |
|---|---:|---:|---:|---:|
| FOR (tout latin) | 9,0 % | 102,4 | 60,5 | **39,0** |
| MIXED | 65,4 % | 92,2 | 65,3 | **48,2** |
| TUN (tout arabe) | 25,5 % | 86,2 | 49,6 | **46,8** |

![WER par type](figures/wer_par_type_segment.png)

Le zero-shot est le pire sur le français pur (102,4 %) : Whisper-small, avec arabe forcé, semble rendre le français en arabe ou halluciner (cf. catégorie `script_mismatch`, 22,2 % des erreurs zero-shot). Après adaptation, le français pur devient le type le mieux reconnu (39,0 %), alors que le tunisien arabe (46,8 %) et les segments mixtes (48,2 %) restent plus difficiles.

## 7. Par durée de segment

Le WER baisse avec la durée du segment pour le modèle final : d'environ 62 % pour les segments de moins de 2 s à environ 39 % au-delà de 10 s (valeurs lues sur la figure du notebook). Les segments courts offrent peu de contexte et sont plus sensibles aux hésitations et aux mots isolés.

## 8. Incertitude

Source : [`tables/ic_bootstrap_test.csv`](tables/ic_bootstrap_test.csv).

| Système | WER | IC95 % segments (largeur) | IC95 % talks (largeur) |
|---|---:|---|---|
| Zero-shot | 91,80 | [90,8 ; 92,8] (1,96) | [86,5 ; 97,6] (11,14) |
| Fine-tuné greedy | 62,47 | [56,0 ; 70,4] (14,40) | [30,2 ; 121,2] (90,98) |
| Fine-tuné robuste | 47,46 | [44,8 ; 50,2] (5,34) | [30,0 ; 71,9] (41,83) |

![IC](figures/ic_segments_vs_talks.png)

L'IC par segments est trop étroit : avec 6 talks, l'IC par talks (6 à 8 fois plus large) est le plus réaliste, mais reste approximatif.

## 9. Small contre medium

Source : [`tables/medium_vs_small.csv`](tables/medium_vs_small.csv).

| Système | Segments train | Pas | WER test | CER test |
|---|---:|---:|---:|---:|
| Small fine-tuné, robuste | 13 596 | 3 000 | **47,46** | **26,96** |
| Medium fine-tuné, robuste | 1 000 | 125 | 54,92 | 30,91 |

Medium n'a vu qu'environ 2 000 exemples (125 pas × 16) contre ≈ 48 000 pour small : cette comparaison **ne dit rien de la capacité relative des deux modèles**. Elle montre seulement qu'un modèle plus grand adapté très brièvement (54,9 %) reste meilleur que small en greedy complet (62,5 %) mais moins bon que small avec décodage robuste (47,5 %).

## 10. Synthèse

- Le fine-tuning de small divise le WER par ≈ 1,9 (91,8 → 47,5) et le CER par ≈ 2,4 (65,7 → 27,0).
- L'écart WER / WER ortho n'est que de 0,3 point : l'orthographe non standard n'est pas le facteur dominant.
- La performance dépend fortement du talk (21 % à 62 % hors anomalie) et le test, à 6 talks, laisse une incertitude importante.
- Le talk `TEDx_Ooreedo_Nizar` pèse ≈ 8,7 points sur le WER global.
- Le modèle reste loin de l'article (27,8 % de WER) : entraînement plus court, 87 % des données d'entraînement disponibles, une seule graine.
