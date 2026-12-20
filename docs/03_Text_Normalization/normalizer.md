# Normalisateur

## Conventions retenues

| Décision | Choix | Justification |
|---|---|---|
| Cible | **Tunisien normalisé**, pas arabe standard | Pas de lexique dialecte→MSA ; la conversion détruit l'information dialectale (`برشا` → `كثيرا`) |
| Script | arabe pour l'arabe, latin pour les emprunts (convention de l'article) | Changer de script exige un translittérateur |
| Lettres | unification des variantes | Pas de valeur distinctive dans la transcription |
| Oralité | hésitations supprimées, allongements réduits | Pas de contenu lexical, codage incohérent |
| Code-switching (L4) | séparation clitique / base latine | Lexique latin cohérent |

Il n'existe pas de forme « correcte » unique : ce sont des **choix utiles à une tâche**, pas une vérité linguistique.

## Table d'unification des lettres (`LETTER_MAP`)

| Règle | Détail |
|---|---|
| `أ إ آ ٱ → ا` | variantes de l'alif / hamza initiale |
| `ى → ي` | alif maqsûra → ya |
| `ة → ه` | **risque de collision** |
| `ؤ → و`, `ئ → ي` | hamza sur support (`ئ→ي` aussi risquée) |
| `ڨ گ → ق` | /g/ dialectal (sans effet ici : `ڨ` absent du corpus) |
| `ڤ → ف`, `پ → ب`, `چ → ج` | lettres d'emprunt |

## Autres règles
- **L1** : NFKC, minuscules, suppression des diacritiques et du tatwîl, chiffres arabo-indiens → ASCII, ponctuation, espaces.
- **L2** : réduction des allongements (≥ 3 lettres identiques).
- **L3** : hésitations arabes (`آ`, `إم`…) et latines (`euh`, `uh`, `um`, `hum`, `hmm`, `ah`, `eh`) ; réduction des répétitions immédiates en option (**désactivée**, peut effacer des répétitions voulues).
- **L4** : sépare le clitique arabe de la base latine aux frontières de script.

Chaque règle est une fonction pure `str → str`, activable séparément ; tests unitaires inclus.
