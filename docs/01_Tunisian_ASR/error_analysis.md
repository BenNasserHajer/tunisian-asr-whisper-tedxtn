# Analyse des erreurs

Test, 4 250 erreurs sur 11 831 mots. Catégories **automatiques** (alignement Levenshtein), pas une annotation humaine.

## Catégories

| Catégorie | Sens | Zero-shot (n) | Zero-shot % | Fine-tuné (n) | Fine-tuné % |
|---|---|---:|---:|---:|---:|
| `lexical_substitution` | autre erreur lexicale | 4 075 | 33,7 | 1 475 | **34,7** |
| `phonetic_near_miss` | forme dialectale proche | 522 | 4,3 | 765 | **18,0** |
| `script_mismatch` | même mot, mauvais alphabet | 2 678 | 22,2 | 496 | 11,7 |
| `insertion` | mots ajoutés | 1 467 | 12,1 | 473 | 11,1 |
| `deletion` | mots omis | 2 949 | 24,4 | 433 | 10,2 |
| `foreign_other` | emprunt latin différent | 41 | 0,3 | 312 | 7,3 |
| `foreign_spelling` | emprunt latin proche | 0 | 0,0 | 173 | 4,1 |
| `hesitation` | `euh`, `آ`… substitués | 226 | 1,9 | 57 | 1,3 |
| `orthographic_variant` | graphie seule | 27 | 0,2 | 34 | 0,8 |
| `hesitation_deletion` | hésitation omise | 99 | 0,8 | 27 | 0,6 |
| `intra_word_cs` | clitique arabe + base latine | 1 | 0,0 | 5 | 0,1 |

## Lecture
- **Lexique (34,7 %)** : dominé par des mots-outils (`لي`↔`اللي`, `ال`↔`ل`), en partie liés à la segmentation et à la convention d'écriture (hypothèse non testée).
- **Quasi-erreurs phonétiques (18,0 %)** : variantes dialectales d'une même forme (`متع`/`متاع`, `هذايا`/`هذيا`, `موش`/`مش`) ; reflètent l'absence d'orthographe standard. Seule catégorie qui progresse (4,3 → 18,0 %).
- **Erreurs de forme (12,5 %)** : `script_mismatch` 11,7 % + variantes orthographiques 0,8 %.
- **Mots empruntés (11,4 %)** : le modèle écrit souvent une graphie française approchante mais différente de la référence.
- **Oralité** : hésitations = 1,9 % des erreurs pour 3,3 % des tokens d'entraînement → bien apprises.
- **Alternance intra-mot** : 5 cas seulement (`hormone` → `monحضية`).
- **Insertions** : `باهي` est le mot le plus inséré (29 cas).

## Confusions fréquentes (référence → hypothèse)
- `script_mismatch` : `tunisiana`→`تونيزيانة` (4), `le`→`ال` (3), `fou`→`فو` (3).
- `orthographic_variant` : `أ`→`آ` (13), `آ`→`أ` (5), `إ`→`أ` (4).
- `phonetic_near_miss` : `متع`→`متاع` (7), `هذايا`→`هذيا` (7), `هاذوما`→`هذوما` (5), `موش`→`مش` (4).
- `lexical_substitution` : `لي`→`اللي` (23), `اللي`→`لي` (18), `كل`→`الكل` (5).
- Mots omis : `ال` (27), `آ` (14), `لي` (10). Mots insérés : `باهي` (29), `ال` (24), `ماهو` (24).

## Exemples (test)
- **Parfaits** : `je pense pas que صعيب هذايا c'est un choix` ; `كانوا آ كانوا يخدموا معانا des gens de plusieurs nationalités فهمتني`.
- **Modérés** : `mais راهو عنا حاجات ياسر مزيانة…` → `mais راو عنا حاجات ياسر بيزيانة…` (WER 27 %) ; `هاو بش نحكي لكم عالبرسلونة` → `أو بش نحكي لكم عالبرسة تونس` (60 %).
- **Pires** : `l'hormone اللي يخلينا نمنعوا finalement` → `le monde اللي خذينا نمنعه إلى المن` (120 %) ; segment #142 (notebook 02) à 307 % de WER, `باهي` répété.
- **Zero-shot** : boucle de répétition type `وأنه يكون مهم في تحديثكم اليوم` répétée, sans rapport avec la référence.

## Limites de l'analyse
Catégories heuristiques (écriture, distance de caractères), sans annotation humaine ; elles ne remplacent pas une évaluation manuelle.
