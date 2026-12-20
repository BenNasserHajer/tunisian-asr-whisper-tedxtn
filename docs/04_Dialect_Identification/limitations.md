# Limites, pistes, reproduction

## Limites
- **Étiquettes indirectes** : la classe est le lieu de l'événement TEDx, pas l'origine ni le parler du locuteur. Un même orateur peut figurer dans deux classes (par exemple Sarah Arbi, à `TEDxCarthage` et `TEDxJendoubaVille` d'après les noms de fichiers).
- **Peu de talks par classe** (de 4 à 19) et **pas d'identifiant de locuteur** : le talk est un proxy ; un orateur présent dans plusieurs talks peut gonfler les scores.
- **Classes réduites** : 7 groupes de villes ; l'est, l'ouest et le sud profond (Gabès, Gafsa, Kairouan, Tataouine…) ne sont pas couverts.
- **Transcriptions normalisées par les annotateurs** : l'orthographe de convention (CODA\*-like) peut gommer des différences phonétiques régionales ; l'audio (accent, prosodie) n'est pas utilisé.
- **Alternance codique** (français, anglais) très fréquente et peu spécifique à une région.
- **Un seul découpage de plis** (graine fixe) : la variance entre découpages n'est pas mesurée.
- **30 permutations seulement** : la p-valeur ne peut pas descendre sous 1/31.
- **Biais thématique non éliminé** par les ablations.

## Pistes (non réalisées)
1. Obtenir ou construire une **annotation de l'origine des locuteurs** (même auto-déclarée).
2. **Classifieur audio** (x-vecteurs ou représentations Whisper / wav2vec 2.0) combiné au texte, avec séparation stricte par locuteur.
3. **Lexique de mots dialectaux** comme caractéristiques supervisées, pour détecter l'information dialectale plutôt que thématique.
4. Évaluation sur un **corpus externe annoté** (MADAR, NADI) pour tester la généralisation.
5. Plus de permutations et plusieurs découpages en plis ; regroupement des classes (par exemple Nord / Sahel / Sud).

## Reproduction
- **Environnement** : aucun GPU ; Kaggle, Colab ou local ; `pandas`, `numpy`, `scikit-learn`, `matplotlib`, `seaborn`, `huggingface_hub`.
- **Fichier d'aide** `tedxtn_utils.py` à côté du notebook (copié depuis les datasets Kaggle montés si présent).
- **Données** : CSV téléchargés depuis Hugging Face ; repli sur `tedxtn_project_data/outputs/transcriptions_normalized.csv` (notebook 03).
- **Exécution** : cellules dans l'ordre ; durée de quelques minutes ; `QUICK_MODE=True` pour un test de fumée (résultats non comparables).
- **Sortie** : `outputs/dialect_id_results.csv`.
- Résultats issus d'une exécution unique, graine 42.

## Références
- Bougares et al. (2025), *TEDxTN*, ArabicNLP — https://aclanthology.org/2025.arabicnlp-main.22
- Bouamor et al. (2018), *The MADAR Arabic Dialect Corpus and Lexicon*, LREC. Abdul-Mageed et al. (2020), *NADI Shared Task*.
- Pedregosa et al. (2011), *Scikit-learn: Machine Learning in Python*, JMLR 12.
- Ojala & Garriga (2010), *Permutation Tests for Studying Classifier Performance*, JMLR 11.
