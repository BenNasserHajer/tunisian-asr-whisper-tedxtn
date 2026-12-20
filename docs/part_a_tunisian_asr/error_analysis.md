# Analyse des erreurs

## 1. Périmètre

Analyse sur le **test** (840 segments, 11 831 mots de référence), à partir des prédictions du modèle final (small fine-tuné, décodage robuste) et de la baseline zero-shot. Les catégories sont obtenues par alignement de Levenshtein mot à mot puis classification automatique (`U.categorize_substitution`) : ce sont des **indices**, pas une annotation humaine.

| Catégorie | Signification | Nature |
|---|---|---|
| `script_mismatch` | même mot écrit en arabe vs latin (`fumoir` ↔ `الفيمور`) | forme, pas acoustique |
| `orthographic_variant` | identiques après unification des graphies | forme |
| `hesitation` / `hesitation_deletion` | `euh`, `آ`, `إم`… substitués ou omis | oralité |
| `intra_word_cs` | clitique arabe + base latine (`passionال`) | alternance intra-mot |
| `foreign_spelling` / `foreign_other` | mots latins proches / différents | mots empruntés |
| `phonetic_near_miss` | mots arabes proches (CER mot ≤ 0,34) | prononciation / variation dialectale |
| `lexical_substitution` | autre erreur lexicale | lexique |
| `deletion` / `insertion` | mots omis / ajoutés | — |

## 2. Décomposition globale

Modèle final : **5 615 erreurs / 11 831 mots** = 47,46 % → 4 395 substitutions, 614 suppressions, 606 insertions. Zero-shot : 10 861 erreurs (91,8 %). Voir [`results.md`](results.md) §3.

## 3. Catégories d'erreurs

Source : [`tables/erreurs_categories.csv`](tables/erreurs_categories.csv).

| Catégorie | Zero-shot (n) | Zero-shot (%) | Fine-tuné (n) | Fine-tuné (%) |
|---|---:|---:|---:|---:|
| lexical_substitution | 3 875 | 35,7 | 1 837 | 32,7 |
| script_mismatch | 2 411 | 22,2 | 1 014 | 18,1 |
| phonetic_near_miss | 519 | 4,8 | 791 | 14,1 |
| insertion | 144 | 1,3 | 606 | 10,8 |
| deletion | 3 516 | 32,4 | 592 | 10,5 |
| foreign_other | 48 | 0,4 | 448 | 8,0 |
| foreign_spelling | 0 | 0,0 | 170 | 3,0 |
| hesitation | 211 | 1,9 | 93 | 1,7 |
| orthographic_variant | 25 | 0,2 | 32 | 0,6 |
| hesitation_deletion | 110 | 1,0 | 22 | 0,4 |
| intra_word_cs | 2 | 0,0 | 10 | 0,2 |

![Catégories](figures/categories_erreurs.png)

Lecture :
- **Lexique** (32,7 %) : première source d'erreurs après adaptation ; beaucoup relèvent de formes dialectales proches ou de petits mots grammaticaux.
- **Script** (18,1 %) : le son est souvent reconnu mais écrit dans l'autre alphabet. Cette erreur est liée à la convention d'annotation, pas à l'acoustique.
- **Quasi-homophones dialectaux** (14,1 %) : la catégorie qui progresse le plus avec le fine-tuning (4,8 → 14,1 %). Le modèle trouve le bon mot dialectal à une graphie près ; c'est un indice de progrès sur le lexique, pas de dégradation.
- **Orthographe pure** : seulement 0,6 % des erreurs (32 cas) ; le WER ortho gagne 0,3 point seulement.
- **Hésitations** : 322 hésitations en référence (test), 22 omises, 46 ajoutées.
- **Alternance intra-mot** : très rare (10 cas), mais difficile à reproduire.

## 4. Confusions fréquentes (fine-tuné)

Source : [`tables/confusions_frequentes.csv`](tables/confusions_frequentes.csv). Format : référence → hypothèse (n).

| Catégorie | Exemples |
|---|---|
| script_mismatch | `de` → `نعمل` (4), `les` → `آنا` (3), `de` → `شنوا` (3), `le` → `ال` (3), `l'alpha` → `اللفار` (2) |
| orthographic_variant | `أ` → `آ` (10), `آ` → `أ` (4), `وآلا` → `وإلا` (2) |
| phonetic_near_miss | `متع` → `متاع` (11), `هذايا` → `هذيا` (7), `أذيا` → `هذيا` (5), `ولا` → `وللا` (4), `موش` → `مش` (4), `هاذوما` → `هذوما` (4) |
| lexical_substitution | `لي` → `اللي` (19), `اللي` → `لي` (16), `كل` → `الكل` (6), `تو` → `توا` (5) |

Mots les plus omis : `ال` (21), `في` (18), `آ` (14), `de` (10), `لي` (10), `chef` (9). Mots les plus ajoutés : `آ` (23), `ال` (19), `ما` (18), `أ` (13), `بش` (11), `آنا` (10).

Plusieurs confusions reflètent l'absence d'orthographe unique (`متع` / `متاع`, `هذايا` / `هذيا`, `موش` / `مش`, `لي` / `اللي`) : la référence et l'hypothèse sont des graphies plausibles d'une même forme.

## 5. Scripts et langue

- Profil des caractères (test) : référence **62,0 % arabe, 36,8 % latin, 1,1 % autre** ; hypothèse fine-tunée **67,2 % arabe, 31,9 % latin, 0,9 % autre**. Le modèle écrit un peu trop en arabe et pas assez en latin : le français est parfois rendu en caractères arabes.
- Token de langue : sur 200 segments de validation, `P(ar)` moyenne = 1,000 et 100 % de `<|ar|>` en top-1. Ce diagnostic n'est pas informatif puisque l'arabe est forcé au décodage.

## 6. Anomalie : le talk `TEDx_Ooreedo_Nizar`

| Système | WER | Substitutions | Suppressions | Insertions | Segments en boucle |
|---|---:|---:|---:|---:|---:|
| Zero-shot | 103,3 | — | — | — | — |
| Fine-tuné greedy | 238,0 | 1 251 | 93 | 1 898 | 21 |
| Fine-tuné robuste | 114,0 | 1 156 | 199 | 198 | 0 |

Observations :
- Sur un talk de 1 362 mots, **les trois systèmes dépassent 100 %** ; c'est le seul talk où le fine-tuning ne bat pas le zero-shot.
- Exemples (greedy) : référence `الحكاية بدات آ en la veille du onze septemebre deux mille un` → hypothèse `وإنت إنت إنت إنت …` (répétition) ; référence `ya y avait des` → hypothèse `or have a source of data آ` ; référence `bon` → hypothèse `çao آ`.
- Les hypothèses sont fluides mais **sans rapport lexical avec la référence** : dans une phrase de test en français (`y avait des musulmans qui faisaient la prière`) le modèle produit une phrase anglaise cohérente (`c'est could be image could be a video could be whatever so we have`).

**Hypothèse la plus probable : un défaut d'appariement entre l'audio et les annotations pour ce talk** (vidéo YouTube trouvée par recherche de titre, ou décalage temporel). Elle n'est pas confirmée par l'écoute et doit être vérifiée avant de conclure sur le modèle. Effets :
- le talk pèse 8,7 points du WER final (47,46 % → ≈ 38,8 % sans lui, soit 4 062 erreurs sur 10 469 mots) ;
- il explique la quasi-totalité de l'écart entre greedy et décodage robuste sur le test (−15,0 points contre −2,6 sur la validation).

Aucun segment n'est retiré du test officiel : l'analyse est une analyse de sensibilité.

## 7. Exemples qualitatifs

### Transcriptions parfaites (WER segment = 0 %)

| Segment | Référence = hypothèse |
|---|---|
| `test_000838` | `je pense pas que صعيب هذايا c'est un choix` |
| `test_000840` | `donc ال choix متاعكم إنتوما` |
| `test_000087` | `و le monde entier ماشي في ال direction هذيا` |

Le modèle gère bien l'alternance codique quand le segment est court et net.

### Erreurs modérées

| Segment | Type | WER seg. | Référence | Hypothèse |
|---|---|---:|---|---|
| `test_000120` | TUN | 37 % | `وراو معنتها كي آ كي ترجع تويكا هوما يحبوا يوليوا … نخدموا في القفة` | `راهو معنتها آ كي آ كي ترجع تويكا هوما يحبوا يوديوا … خبوا بالطفة` |
| `test_000197` | MIXED | 80 % | `قال لي هو راهو c'est bien مسكين الله يرحمه هو` | `قال لي مرات شابي هكا كنت كنتية بالسكيز متاعي أخلاف` |

Dans le premier cas, la plupart des erreurs sont des formes dialectales voisines (`وراو`/`راهو`, `يوليوا`/`يوديوا`) ; dans le second, le segment mixte est largement mal compris.

### Pires segments

| Segment | Type | WER seg. | Référence | Hypothèse |
|---|---|---:|---|---|
| `test_000562` | MIXED | 240 % | `خدمت chauffeur livreur électricien courcier` | `مشينا مع بعضنا في الناس الكل …` |
| `test_000579` | MIXED | 212 % | `tunisiana هي وقتها كانوا حاجة …` | `آم is this a dog or not …` |
| `test_000621` | MIXED | 207 % | `donc je dois le faire adhérer …` | `كيف كيف آ كيف آ آ أ آ أ …` (répétitions) |
| `test_000566` | FOR | 175 % | `y avait des musulmans qui faisaient la prière` | `c'est could be image could be a video …` |
| `test_000564` | FOR | 175 % | `ya y avait des` | `or have a source of data آ` |

Le segment `test_000564` appartient à `TEDx_Ooreedo_Nizar` (confirmé par l'étape 18). La sortie conservée n'indique pas le talk des autres segments, mais leur contenu (`tunisiana`, marque d'opérateur) et la proximité des identifiants (000562 à 000579) suggèrent que la plupart des pires segments viennent du même talk anormal (§6).

### Erreur trompeuse

`test_000638` (FOR) : référence `il rate l'occasion de respirer de l'air frais` → hypothèse `آنا نعرف شنوا بش إنحب نعمل شنوا` : phrase en français rendue par une phrase tunisienne fluide mais sans rapport (hallucination).

## 8. Catégories de difficultés propres au tunisien

| Difficulté | Constat dans nos chiffres |
|---|---|
| Variations lexicales | `lexical_substitution` 32,7 % des erreurs ; `لي`/`اللي`, `كل`/`الكل`, `تو`/`توا` |
| Prononciation et formes dialectales | `phonetic_near_miss` 14,1 % ; `متع`/`متاع`, `هذايا`/`هذيا`, `موش`/`مش` |
| Oralité | 322 hésitations en référence ; 22 omises, 46 ajoutées ; 3,25 % des tokens du train |
| Mots empruntés | `foreign_other` 8,0 % + `foreign_spelling` 3,0 % ; segments mixtes à 48,2 % de WER |
| Variations orthographiques / script | `script_mismatch` 18,1 % ; `orthographic_variant` 0,6 % ; WER − WER ortho = 0,3 pt |
| Hallucinations | segments à 175–240 % de WER, hypothèses en anglais, répétitions |

## 9. Limites de l'analyse

- Catégories automatiques, sans annotation humaine ; une « variante orthographique » peut rester discutable.
- Exemples choisis par WER de segment (meilleurs, aléatoires, pires), non un échantillon annoté formellement.
- Anomalie du talk `TEDx_Ooreedo_Nizar` non résolue ; les statistiques d'erreurs l'incluent (1 553 des 5 615 erreurs), donc les catégories d'erreurs (notamment insertions et substitutions lexicales) sont probablement gonflées par ce talk ; elles n'ont pas été recalculées hors de ce talk.
