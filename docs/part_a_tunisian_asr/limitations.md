# Limites et pistes d'amélioration

## 1. Limites

### Données
- **Audio incomplet** : 12 talks sur 108 sans audio valide (10 erreurs de téléchargement, 2 WAV trop courts). Le train passe de 15 676 à 13 596 segments (≈ 87 %) et la validation de 731 à 546. Les résultats ne sont pas ceux d'un entraînement sur l'intégralité du train.
- **Appariement audio/transcription non garanti** : l'audio est récupéré depuis YouTube, parfois par recherche de titre. Le contrôle de durée ne détecte pas tous les défauts ; le talk `TEDx_Ooreedo_Nizar` est une anomalie probable (114 % de WER, hypothèses sans rapport avec la référence).
- **Corpus restreint** : 22,7 h d'entraînement, 11 villes, 130 locuteurs (chiffres de l'article, non recalculés) ; le corpus ne représente pas tout le tunisien.
- **Test petit et hétérogène** : 6 talks, forte variance entre conférences (21 % à 62 % hors anomalie) ; le test est plus mixte que le train (65 % de segments MIXED contre 46 %).

### Évaluation
- **IC par segments trop étroit** ; l'IC par talks du modèle final ([30,0 ; 71,9]) est plus réaliste mais approximatif avec 6 unités.
- **Une seule graine** : la variance entre entraînements n'est pas mesurée.
- **Sélection de checkpoint** sur 300 segments de validation : écarts de ±0,5 point non significatifs.
- **Références sans orthographe standard** : le WER mêle erreurs acoustiques et écarts de convention (`متع`/`متاع`, `هذايا`/`هذيا`) ; 18 % des erreurs sont des désaccords de script latin/arabe, non acoustiques.
- **Catégories d'erreurs heuristiques** : alignement automatique, sans annotation humaine ; non recalculées hors du talk anormal.
- **Valeurs de la courbe d'apprentissage** lues sur le graphique (±0,5), les journaux bruts restant sur Drive.

### Modèle et calcul
- **Entraînement court** : 3 000 pas (≈ 3,5 époques) contre 80 époques dans l'article ; la perte d'entraînement baisse encore à la fin.
- **Whisper-small uniquement** pour le run principal ; pas de comparaison avec CTC (wav2vec2, MMS, w2v-BERT 2.0), modèle le plus performant de l'article.
- **Medium sous-doté** : 1 000 segments, 125 pas ; la comparaison avec small n'est pas équitable.
- **Pas de modèle de langage** externe ni de post-correction dialectale.
- **Hallucinations** : réduites par le décodage robuste, pas supprimées (segments à 175–240 % de WER).
- **Cache de features** en float16 : arrondi léger par rapport au calcul à la volée.

### Reproductibilité
- Notebook orienté Colab/Drive ; audio et poids non versionnés ; dépendance à `tedxtn_utils.py`.
- Les nombres des sorties sauvegardées viennent d'une exécution donnée et peuvent différer d'une relance (WAV disponibles, versions de bibliothèques).

## 2. Pistes d'amélioration (non réalisées)

1. **Vérifier à l'écoute le WAV de `TEDx_Ooreedo_Nizar`**, le retélécharger si nécessaire, et recalculer toutes les métriques du test.
2. **Récupérer les 12 talks manquants** (URL explicites de l'article, `yt-dlp` en local) pour entraîner sur 100 % du train et valider sur 731 segments.
3. **Entraîner plus longtemps** (plus d'époques, arrêt anticipé sur la validation complète).
4. **Modèles plus grands ou autres architectures** : Whisper-medium / large-v3 avec LoRA ou 8 bits ; encodeurs auto-supervisés avec tête CTC (w2v-BERT 2.0).
5. **Modèle de langage n-gramme ou neuronal** sur du texte tunisien, couplé aux faisceaux.
6. **Évaluation insensible à l'alphabet** (translittération latin ↔ arabe avant le WER) et normalisation CODA* (extension 1).
7. **Plusieurs graines** pour rapporter moyenne et écart-type.
8. **Ablation d'augmentation audio** (vitesse ×0,9/1,0/1,1, bruit SNR 10–30 dB) : le code existe, désactivé par défaut.
9. **Annotation manuelle d'un échantillon d'erreurs** pour valider les catégories automatiques.
10. **Pré-entraînement continu** sur d'autres corpus tunisiens (TARIC, TunSwitch, LinTo) si les licences le permettent.
