# Analyse des erreurs et des biais

## Matrice de confusion (modèle caractères, segments)

Lignes = classe réelle, colonnes = classe prédite (ordre : Ariana, Carthage, Djerba, Jendouba, Nabeul, Sfax, Tunis).

| Réel \ Prédit | Ariana | Carthage | Djerba | Jendouba | Nabeul | Sfax | Tunis |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Ariana** | 505 | 393 | 383 | 295 | 151 | 202 | 153 |
| **Carthage** | 343 | **841** | 328 | 310 | 147 | 255 | 223 |
| **Djerba** | 268 | 201 | 247 | 248 | 146 | 130 | 60 |
| **Jendouba** | 296 | 321 | 255 | 382 | 134 | 153 | 197 |
| **Nabeul** | 112 | 111 | 134 | 124 | 81 | 103 | 66 |
| **Sfax** | 155 | 233 | 133 | 117 | 121 | 75 | 72 |
| **Tunis** | 137 | 200 | 65 | 144 | 77 | 86 | 61 |

Rappels (diagonale normalisée) : Carthage 0,34, Ariana 0,24, Jendouba 0,22, Djerba 0,19, Nabeul 0,11, Sfax 0,08, Tunis 0,08. **La diagonale est faible pour toutes les classes.**

## Lecture
- **`Carthage` sert de classe par défaut** : c'est la plus grande (19 talks) et son parler (Tunis, avec beaucoup de français) est le plus « générique ». 26 % des segments de `Sfax` et de `Tunis (BebDiwen)` lui sont attribués.
- **Les petites classes (4–5 talks) ne sont jamais reconnues au niveau du talk** : 0/4 `Nabeul`, 0/5 `Sfax`, 0/5 `Tunis (BebDiwen)`.
- Les prédictions de `Ariana`, `Djerba` et `Jendouba` sont dispersées sur toutes les classes.

## Talks mal classés (échantillon, % de segments corrects le plus bas)

| Talk | Réel | Prédit | Segments | % corrects |
|---|---|---|---:|---:|
| `Protecting_Nature_Made_Me_Successful_Eya_Essif_TEDxBebDiwen` | Tunis (BebDiwen) | Ariana | 185 | 2,2 |
| `In_search_of_my_way_Mehdi_Cherif_TEDxSfax` | Sfax | Djerba | 128 | 2,3 |
| `Transformez_Vous_Adam_Jabeur_TEDxBebDiwen` | Tunis (BebDiwen) | Carthage | 118 | 2,5 |
| `A_language_that_can_change_your_mind_Manel_Bergaoui_TEDxSfax` | Sfax | Carthage | 180 | 3,9 |
| `Tumultes_retour_sur_le_parcours_..._Nadia_Bousetta_TEDxSfax` | Sfax | Carthage | 218 | 4,1 |
| `Life_of_a_Rubiks_Cube_in_Tunisia_..._TEDxPiloteAriana` | Ariana | Jendouba | 134 | 6,0 |
| `Crois_en_toi_et_tout_le_reste_suivra_Jaafer_Guesmi_TEDxNabeul` | Nabeul | Djerba | 164 | 6,7 |
| `Halit_fik_Ainaya_Slam_Performance_..._TEDxJendoubaVille` | Jendouba | Djerba | 65 | 9,2 |

Les talks sont souvent classés presque entièrement dans une **mauvaise** classe (2–10 % de segments corrects) : le modèle capte surtout le thème ou le style du talk, pas un parler régional.

## Mots les plus discriminants (modèle mots, ajusté sur toutes les données)

| Classe | Mots (extraits) |
|---|---|
| Ariana | `visa`, `الإنسان`, `التلميذ`, `المستقبل`, `cube` |
| Carthage | `qui`, `la`, `nous`, `on`, `الشيعة`, `سارة`, `بن` |
| Djerba | `جميلات`, `توحشت`, `l'hormone`, `بوها`, `معناها` |
| Jendouba | `carthage`, `hannibal`, `العبد`, `mindset`, `اليوم` |
| Nabeul | `فهمتني`, `pc`, `قتله`, `الطيور`, `قال`, `casting` |
| Sfax | `sourd`, `العربي`, `البلاد العربي`, `كذلك`, `مهدي` |
| Tunis (BebDiwen) | `vakay`, `chef`, `tunivision`, `صفاقس`, `marketing` |

## Biais identifiés
- **Thématique** : `carthage` / `hannibal` pour `Jendouba` (un talk sur Carthage), `cube` pour `Ariana` (talk sur le Rubik's cube), `صفاقس` pour `Tunis (BebDiwen)` (un talk consacré à Sfax).
- **Orateurs** : prénoms d'orateurs parmi les mots discriminants (`سارة`, `مهدي`).
- **Langue** : les mots français (`qui`, `la`, `nous`, `on`) caractérisent `Carthage` : style francisé plutôt que dialecte.
- **Ablations** : masquer les villes ou ne garder que les mots-outils ne change pas la F1 ; le signal résiduel peut donc venir du **style de l'orateur ou de l'édition** (mots fréquents).

## Limites de l'analyse
Mots discriminants lus sur un modèle ajusté sur toutes les données (non évalués hors échantillon) ; pas d'annotation humaine ni de lexique dialectal de référence pour juger ce qui est réellement régional.
