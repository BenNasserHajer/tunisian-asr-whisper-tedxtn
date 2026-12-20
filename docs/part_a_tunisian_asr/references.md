# Références

## Corpus et article

- Bougares, F., Mdhaffar, S., Elleuch, H., Estève, Y. (2025). *TEDxTN: A Three-way Speech Translation Corpus for Code-Switched Tunisian Arabic – English*. ArabicNLP 2025. https://aclanthology.org/2025.arabicnlp-main.22.pdf
- Jeu de données TEDxTN (Hugging Face). https://huggingface.co/datasets/fbougares/TEDxTN

## Modèles

- Radford, A. et al. (2022). *Robust Speech Recognition via Large-Scale Weak Supervision* (Whisper). arXiv:2212.04356. https://arxiv.org/abs/2212.04356
- `openai/whisper-small`. https://huggingface.co/openai/whisper-small
- `openai/whisper-medium` (extension). https://huggingface.co/openai/whisper-medium
- Talafha, B. et al. (2023). *N-shot benchmarking of Whisper on diverse Arabic speech recognition*. arXiv:2306.02902.

## Dialecte, alternance codique et évaluation

- Habash, N. et al. (2018). *Unified Guidelines and Resources for Arabic Dialect Orthography* (CODA*). LREC.
- Das, A., Gambäck, B. (2014). *Identifying Languages at the Word Level in Code-Mixed Indian Social Media Text* (CMI).

## Outils

- Wolf, T. et al. (2020). *Transformers: State-of-the-art Natural Language Processing*. EMNLP. https://huggingface.co/docs/transformers
- Hugging Face Datasets. https://huggingface.co/docs/datasets
- RapidFuzz (distance de Levenshtein). https://github.com/rapidfuzz/RapidFuzz
- Librosa. https://librosa.org/ ; SoundFile. https://python-soundfile.readthedocs.io/
- yt-dlp. https://github.com/yt-dlp/yt-dlp
- Matplotlib, seaborn, pandas.

## Références liées au projet

- Notebook : `01_Tunisian_ASR.ipynb` (implémentation de la Partie A) ; fonctions partagées : `tedxtn_utils.py`.
- Partie B : `02_Speech_to_Text_Translation.ipynb` (réutilise le checkpoint ASR de la Partie A).
