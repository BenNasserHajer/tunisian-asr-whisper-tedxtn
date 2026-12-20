# Analyse des erreurs

## Détecteurs heuristiques (`U.mt_error_flags`)

| Drapeau | Définition |
|---|---|
| `repetition_hallucination` | n-grammes répétés (diversité lexicale < 50 % sur ≥ 8 mots) |
| `under_translation` / `over_generation` | sortie < 60 % / > 160 % de la longueur de la référence |
| `arabic_script_leak` | script arabe resté dans la sortie anglaise |
| `french_not_translated` | ≥ 2 mots-outils français non traduits |
| `disfluency_mismatch` | excès d'hésitations par rapport à la référence |
| `empty_output` | sortie vide |

## % de segments concernés (test)

| Drapeau | S1 | S2 | S3 | S4 | O1 |
|---|---:|---:|---:|---:|---:|
| aucun drapeau | 73,2 | **92,5** | 71,3 | 75,2 | 80,1 |
| under_translation | 14,5 | 2,5 | 12,5 | 3,3 | 1,4 |
| over_generation | 10,6 | 3,6 | 14,3 | 8,5 | 6,6 |
| repetition_hallucination | 7,9 | 0,4 | 11,3 | 2,4 | 1,7 |
| french_not_translated | 0,0 | 0,1 | 0,0 | **13,3** | 12,4 |
| disfluency_mismatch | 0,0 | 1,1 | 0,0 | 0,0 | 0,0 |

## Constats
- **Le fine-tuning supprime presque les répétitions** (7,9 → 0,4 %) et les sorties tronquées (14,5 → 2,5 %).
- **Code-switching** : le pipeline laisse du français non traduit (13,3 %), et l'oracle aussi (12,4 %) → ce n'est **pas une erreur ASR** : NLLB, avec une source déclarée `aeb_Arab`, recopie le français. L'E2E (Whisper) le traduit nativement.
- **Références libres** : « What happened is that we went » (réf. et S2) vs « What happened to me when we walked » (S4 et O1) — traduction acceptable mais sanctionnée par BLEU.
- « Aucun drapeau » ne garantit pas une traduction correcte (erreurs sémantiques possibles).

## Exemples (extraits)
- **#758 (TUN, WER ASR 0 %)** : S2 = référence exacte (chrF++ 100) ; S4/O1 = traduction littérale différente (chrF++ 46).
- **#142 (WER ASR 307 %)** : le pipeline répète « Good good good… », l'E2E donne une traduction partielle plausible.
