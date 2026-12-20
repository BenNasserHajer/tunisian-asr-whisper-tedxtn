# Données

## Source
- **TEDxTN** (Bougares et al., ArabicNLP 2025) : CSV uniquement (`audio_filename`, `start_time`, `end_time`, `transcription`, traduction anglaise dans `*.en.csv`).
- **Audio non distribué** (CC BY-NC-ND 4.0) : fourni ici via des datasets Kaggle (108 fichiers). Sinon : URL YouTube de l'article ou recherche par titre (`yt-dlp`).
- Partitions officielles conservées : **talks entiers, locuteurs disjoints**.

## Statistiques (texte seul)

| Split | Talks | Segments | Heures | Mots | Vocabulaire |
|---|---:|---:|---:|---:|---:|
| Train | 97 | 15 703 | 22,67 | 205 752 | 30 307 |
| Validation | 5 | 731 | 1,13 | 11 249 | 3 448 |
| Test | 6 | 842 | 1,24 | 11 833 | 3 630 |

Mêmes talks et mêmes segments en validation et test que l'article ; +77 segments en train (15 703 contre 15 626). Segments < 1 s : 1 063 ; > 25 s : 47.

## Profil linguistique (script comme proxy de la langue)

| Split | FOR (latin) | MIXED | TUN (arabe) | CMI proxy | CMI article |
|---|---:|---:|---:|---:|---:|
| Train | 5,4 % | 46,4 % | 48,2 % | 11,13 | 20,66 |
| Validation | 2,9 % | 69,9 % | 27,2 % | 16,62 | 24,37 |
| Test | 9,0 % | 65,4 % | 25,5 % | 15,97 | 33,09 |

- Tokens train : 78,6 % arabes, 21,4 % latins. Hésitations : 3,25 % des tokens. Hapax : 56,1 % du vocabulaire.
- Mots les plus fréquents : `في` (6 116), `آ` (4 855), `ال` (3 123), `اللي` (2 640) ; latins : `de` (1 181), `les` (1 071), `donc` (1 070).
- **Le test est bien plus mixte que le train** → décalage de distribution.
- 294 formes ont plusieurs graphies (`آنا` 1 293 / `أنا` 20 / `انا` 13).

## Contrôles anti-fuite
- Aucun talk commun entre splits.
- 21 segments de test (2,5 %) ont un texte identique à un segment du train, aucun avec ≥ 5 mots.
- OOV (tokens) test vs train : 9,63 %.

## Filtrage et audio
- Filtre : durée ∈ [0,3 s ; 30 s], texte non vide → 29 segments retirés (28 durée, 1 vide).
- **Audio complet** : les 108 talks sont présents, 17 247 segments sur 17 247 ont un audio.

| Split | Segments utilisés |
|---|---:|
| Train | **15 676** (22,63 h) |
| Validation | **731** |
| Test | **840** |

- Contrôle auditif sur 3 segments de test (inspection manuelle prévue dans le notebook).
- Cibles d'entraînement : médiane 30 tokens, p99 141, max 221.

## Prétraitement
- Audio : mono 16 kHz, log-mel 80 bandes calculé **à la volée**.
- Texte d'entraînement : **brut**, sans normalisation. La normalisation ne sert qu'à l'évaluation.
