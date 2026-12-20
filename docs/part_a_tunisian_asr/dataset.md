# Jeu de données

## 1. Source

- **Corpus :** TEDxTN (`fbougares/TEDxTN`, Hugging Face).
- **Référence :** Bougares et al., *TEDxTN: A Three-way Speech Translation Corpus for Code-Switched Tunisian Arabic – English*, ArabicNLP 2025.
- **Contenu du dépôt :** uniquement des CSV (≈ 6 Mo) — un par partition, avec `audio_filename`, `start_time`, `end_time`, `transcription`, et la traduction anglaise dans les fichiers `*.en.csv`.
- **Audio non distribué** (licence CC BY-NC-ND 4.0). Les talks sont récupérés depuis YouTube à partir des URL fournies par l'article, avec repli par recherche de titre (`yt-dlp`).

## 2. Statistiques (corpus complet, texte seul)

| Split | Talks | Segments | Heures | Durée moy. (s) | Durée méd. (s) | Mots | Mots/seg. | Mots/s | Vocabulaire |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Train | 97 | 15 703 | 22,67 | 5,20 | 3,94 | 205 752 | 13,10 | 2,54 | 30 307 |
| Validation | 5 | 731 | 1,13 | 5,58 | 4,87 | 11 249 | 15,39 | 2,74 | 3 448 |
| Test | 6 | 842 | 1,24 | 5,32 | 4,43 | 11 833 | 14,05 | 2,63 | 3 630 |

Comparaison avec la Table 5 de l'article : mêmes nombres de talks ; segments identiques en validation (731) et test (842), +77 en train (15 703 contre 15 626) ; mots à ±1 près (notre tokenisation retire la ponctuation).

Segments très courts (< 1 s) : 1 063 ; très longs (> 25 s) : 47.

![Distributions](figures/distributions_corpus.png)

## 3. Profil linguistique

La convention d'annotation écrit l'arabe en script arabe et les mots étrangers en script latin ; l'écriture sert donc de *proxy* de la langue.

| Split | FOR (tout latin) | MIXED | TUN (tout arabe) | CMI proxy moy. | CMI article |
|---|---:|---:|---:|---:|---:|
| Train | 5,4 % | 46,4 % | 48,2 % | 11,13 | 20,66 |
| Validation | 2,9 % | 69,9 % | 27,2 % | 16,62 | 24,37 |
| Test | 9,0 % | 65,4 % | 25,5 % | 15,97 | 33,09 |

- Répartition des tokens (train) : **78,6 % arabe, 21,4 % latin**.
- Le CMI proxy est une borne basse du CMI de l'article (français et anglais ne sont pas séparés).
- Le test est nettement plus mixte que le train (65 % de segments MIXED contre 46 %) : c'est une difficulté de généralisation.

![Profil linguistique](figures/profil_linguistique.png)

### Vocabulaire (train)

- Mots arabes les plus fréquents : `في` (6 116), `آ` (4 855), `ال` (3 123), `اللي` (2 640), `ما` (2 506), `بش` (1 921), `برشا` (894).
- Mots latins les plus fréquents : `de` (1 181), `les` (1 071), `donc` (1 070), `un` (749), `c'est` (739).
- **Hésitations** (`آ`, `أ`, `إم`…) : 3,25 % des tokens.
- **Hapax** : 56,1 % du vocabulaire (30 307 formes).
- **Variantes graphiques** : 294 formes normalisées ont plusieurs graphies dans le train (ex. `آنا` 1 293 / `أنا` 20 / `انا` 13 ; `على` 1 611 / `علي` 43 ; `أ` 1 194 / `آ` 4 855 / `إ` 68).

## 4. Contrôles anti-fuite

| Contrôle | Résultat |
|---|---|
| Talks communs train ∩ validation | 0 |
| Talks communs train ∩ test | 0 |
| Talks communs validation ∩ test | 0 |
| Segments de test dont le texte exact est dans le train | 21 (2,5 %), dont ≥ 5 mots : 0 |
| OOV (tokens) test vs train | 9,63 % |

## 5. Filtrage

- Durée hors [0,3 s ; 30 s] : 28 segments ; texte vide après normalisation : 1.
- Total retiré : 29 (train 27, test 2). Conservés : train 15 676, validation 731, test 840.

## 6. Acquisition de l'audio et couverture

Ordre de priorité (`U.ensure_audio`) : WAV déjà présents → URL explicites (`youtube_urls.csv`) → recherche par titre avec contrôle automatique de couverture de durée (le WAV doit couvrir le dernier segment annoté).

| Indicateur | Valeur |
|---|---:|
| Talks attendus | 108 |
| WAV valides | 98 |
| Talks sans audio valide | 12 |
| Segments avec audio / après filtrage | 14 982 / 17 247 |
| Train avec audio | 13 596 (19,77 h) |
| Validation avec audio | 546 |
| Test avec audio | 840 |

Parmi les 12 talks invalides, 10 sont en erreur de téléchargement et 2 (`Le_Maghreb_TEDxCarthage_Nabil_Karoui`, `meta_communication_…`) ont un WAV présent mais de durée trop courte (≈ 216 s et ≈ 220 s pour des talks annotés jusqu'à ≈ 1 116 s et ≈ 938 s), donc écartés.

**Conséquence :** le fine-tuning s'appuie sur 13 596 des 15 703 segments d'entraînement (≈ 87 %) et la validation sur 546 des 731 segments. Le test, lui, est complet.

**Point de vigilance :** quand l'audio est retrouvé par titre, le talk peut ne pas être le bon. Le contrôle de durée ne détecte pas toutes les erreurs ; voir l'anomalie `TEDx_Ooreedo_Nizar` dans [`error_analysis.md`](error_analysis.md).

## 7. Prétraitement

- **Audio :** lecture par segment, conversion mono 16 kHz ; log-mel 80 bandes calculé à la volée ou mis en cache (float16, ≈ 7 Go pour ≈ 15 000 segments sur le disque local Colab).
- **Texte (évaluation) :** normalisation `basic` / `ortho` / `raw` décrites dans [`methodology.md`](methodology.md).
- **Texte (entraînement) :** aucune normalisation, afin que le modèle apprenne la convention du corpus.

## 8. Fichiers produits

- [`tables/dataset_stats.csv`](tables/dataset_stats.csv), [`tables/types_segments.csv`](tables/types_segments.csv), [`tables/couverture_audio.csv`](tables/couverture_audio.csv).
- Les CSV TEDxTN ne sont pas recopiés ici ; ils sont téléchargés depuis Hugging Face à l'exécution.
