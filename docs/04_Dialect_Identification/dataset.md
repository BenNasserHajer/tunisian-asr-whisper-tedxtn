# Données

## Source
- **TEDxTN** (Bougares et al., ArabicNLP 2025) : CSV uniquement (`audio_filename`, `start_time`, `end_time`, `transcription`). **Aucun audio** n'est utilisé dans ce notebook.
- Chargement depuis Hugging Face (`fbougares/TEDxTN`) ; **repli** sur `tedxtn_project_data/outputs/transcriptions_normalized.csv` (notebook 03) sans accès réseau.
- Partitions officielles : train 97 talks / 15 703 segments, validation 5 / 731, test 6 / 842.

## Annotations dialectales disponibles
Recherche des mots-clés `dialect`, `région`, `city`, `ville`, `speaker`, `locuteur`, `gender`, `genre`, `age` dans les colonnes : **aucune colonne trouvée**.
Colonnes présentes : `split`, `segment_id`, `audio_filename`, `start_time`, `end_time`, `transcription`, `duration`.
→ La seule information géographique exploitable est le nom d'événement dans `audio_filename`.

## Définition des classes (variantes régionales approchées)
Règle : motif `TEDx<Lieu>` (table `EVENT_PATTERNS`, modifiable). On ne garde que les événements **liés à une ville**.

| Motif | Classe |
|---|---|
| `TEDxCarthage`, `TEDxCarthageWomen` | Carthage |
| `TEDxDjerba` | Djerba |
| `TEDxSfax` | Sfax |
| `TEDxNabeul` | Nabeul |
| `TEDxJendoubaVille` | Jendouba |
| `TEDxPiloteAriana` | Ariana |
| `TEDxBebDiwen` | Tunis (BebDiwen) |

**Exclus** (46 talks sans classe) : universités et écoles (`ENIS`, `ENIT`, `ESPRIT`, `SupCom`, `INAT`, `ENSI`, `ENSTAB`, `TBS`, `IHECCarthage`…), événements thématiques ou sans lieu (`APBS`, `PashaStreet`, `El Ghazala Women`, `Ooredoo`…), et événements de un ou deux talks (`UniversityOfSousse`, `PolytechSousse`, `Thyna`).

## Effectifs par classe

| Classe | Talks train | val | test | **Talks** | Segments (bruts) | Segments utilisés |
|---|---:|---:|---:|---:|---:|---:|
| Carthage | 17 | 1 | 1 | **19** | 2 656 | 2 447 |
| Ariana | 9 | 1 | 0 | **10** | 2 352 | 2 082 |
| Jendouba | 9 | 0 | 1 | **10** | 1 894 | 1 738 |
| Djerba | 6 | 1 | 2 | **9** | 1 378 | 1 300 |
| Sfax | 5 | 0 | 0 | **5** | 1 014 | 906 |
| Tunis (BebDiwen) | 4 | 0 | 1 | **5** | 856 | 770 |
| Nabeul | 4 | 0 | 0 | **4** | 786 | 731 |
| **Total** | | | | **62** | 10 936 | **9 974** |

- **Constat** : les découpes officielles sont faites par talk mais **non stratifiées par événement** ; le test ne couvre qu'une partie des classes (Ariana, Sfax et Nabeul n'y ont aucun talk). D'où le choix d'une validation croisée sur toutes les données étiquetées.
- Filtre : segments de moins de `MIN_TOKENS = 3` mots ignorés.

## Plis de validation croisée (5 plis, groupés par talk)

| Pli | Talks test | Segments test | Classes dans le test |
|---:|---:|---:|---:|
| 0 | 11 | 1 876 | 5 |
| 1 | 13 | 2 597 | 4 |
| 2 | 12 | 1 973 | 5 |
| 3 | 13 | 1 727 | 5 |
| 4 | 13 | 1 801 | 5 |

Contrôle automatique : aucun talk n'est partagé entre entraînement et test dans les 5 plis.

## Prétraitement
- Texte : normalisation `basic` (casse, ponctuation, diacritiques ; orthographe non modifiée).
- Variantes d'ablation : `ortho` (orthographe unifiée), masquage des noms de lieux (`CITY_TOKENS`), 300 mots les plus fréquents seulement.
