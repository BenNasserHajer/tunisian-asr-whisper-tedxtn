# Méthodologie

## 1. Tâche

ASR du tunisien : transcrire un segment audio de conférence TEDx en texte tunisien (script mixte arabe/latin, selon la convention d'annotation du corpus).

- **Entrée :** segment `[start_time, end_time]` d'un talk, WAV 16 kHz mono.
- **Sortie :** transcription textuelle.
- **Corpus :** TEDxTN (`fbougares/TEDxTN`), partitions officielles.

## 2. Systèmes comparés

| Système | Modèle | Adaptation | Décodage | Rôle |
|---|---|---|---|---|
| zero-shot standard | `whisper-small` | aucune | génération Whisper par défaut | baseline non protégée (validation seulement) |
| **zero-shot protégé, arabe** | `whisper-small` | aucune | langue forcée `ar`, `max_new_tokens=128`, `no_repeat_ngram_size=4` | **baseline retenue** |
| zero-shot protégé, langue auto | `whisper-small` | aucune | mêmes garde-fous, langue détectée | comparaison |
| fine-tuné greedy | `whisper-small` | fine-tuning complet | greedy, 1 faisceau | modèle adapté de référence |
| **fine-tuné robuste** | `whisper-small` | fine-tuning complet | 4 faisceaux, `no_repeat_ngram_size=4`, nettoyage des boucles | **système final** |
| medium fine-tuné | `whisper-medium` | 125 pas, 1 000 segments | même réglage que small robuste | extension exploratoire |

## 3. Protocole de données

- **Partitions officielles conservées** : talks entiers, locuteurs disjoints ; le talk est l'unité de découpe (les identifiants de locuteurs ne sont pas dans les CSV).
- **Contrôles anti-fuite** : intersections de talks vides ; 21 segments de test (2,5 %) dont le texte exact existe dans le train, aucun de 5 mots ou plus ; assertion bloquante si une fuite par talk apparaît.
- **Filtrage** : durée dans [0,3 s ; 30 s] et texte non vide après normalisation → 29 segments retirés (27 train, 2 test). Validation : 731 conservés.
- **Disponibilité audio** : seuls les segments dont le WAV existe et couvre la durée annotée sont utilisés → train 13 596, validation 546, test 840.
- **Cibles** : transcription brute ; les cibles trop longues pour le décodeur Whisper sont retirées avant tokenisation.
- **Test jamais utilisé pour décider** : le choix du checkpoint et du décodage se fait sur la validation.

## 4. Protocole d'évaluation

- **Métriques** : WER, CER, MER ; scores en pourcentage.
- **Trois niveaux de normalisation** :

| Niveau | Contenu | Usage |
|---|---|---|
| `basic` (**principal**) | casse, ponctuation, diacritiques, chiffres | score cité, comparable à l'article |
| `ortho` | + `أإآ→ا`, `ى→ي`, `ة→ه`, `ڨ→ق`, allongements | mesure l'effet de l'orthographe non standard |
| `raw` | espaces seulement | borne stricte |

- **Intervalles de confiance** : bootstrap par segments (étape 20) et **par talks entiers** (étape 21b, 2 000 rééchantillonnages). L'IC par talks est celui à citer en priorité car les segments d'un même talk sont corrélés.
- **Sous-groupes** : type de segment (TUN / MIXED / FOR), talk, durée du segment.
- **Analyse d'erreurs** : alignement de Levenshtein mot à mot, classification automatique en 11 catégories.

## 5. Sélection du décodage

Six configurations sont évaluées **sur la validation** (greedy, anti-répétition, 4 faisceaux, avec ou sans nettoyage des boucles). Règle fixée à l'avance : parmi les configurations à moins de **0,5 point** du meilleur WER de validation, retenir celle qui cumule le plus de protections (faisceaux, interdiction de répéter, nettoyage) ; à protection égale, le WER le plus bas l'emporte. La configuration retenue (`beams=4, no_repeat=4 + collapse`, WER val 37,61) est ensuite appliquée **une seule fois** au test.

## 6. Contrôles d'équité

- Mêmes segments de test pour toutes les lignes comparées (identifiants de segments contrôlés avant le calcul des métriques).
- Métriques toujours recalculées avec le code de la session ; seules les hypothèses sont mises en cache.
- Medium décodé avec le réglage de small ; son budget d'entraînement réduit est explicitement signalé.

## 7. Limites méthodologiques

- Une seule graine : la variance entre entraînements n'est pas mesurée.
- Sélection du checkpoint sur 300 segments de validation.
- Catégories d'erreurs obtenues par heuristiques, sans annotation humaine.
- Pas d'ablation d'augmentation de données (cellule désactivée par défaut).
