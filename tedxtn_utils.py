"""
tedxtn_utils.py
===============
Module partagé par les notebooks du projet « Traitement automatique de la parole
tunisienne » (corpus TEDxTN, Bougares et al., 2025).

Il regroupe tout ce qui est commun aux tâches (ASR, traduction de la parole,
normalisation) afin d'éviter la duplication de code :

1. Chargement du corpus (CSV Hugging Face) et fusion transcription/traduction
2. Acquisition de l'audio (YouTube -> WAV 16 kHz) et découpage en segments
3. Normalisation de texte pour l'évaluation + analyse des écritures (arabe/latin)
4. Métriques ASR (WER, CER, MER), intervalles de confiance bootstrap
5. Analyse automatique des erreurs ASR (catégories linguistiques)
6. Métriques de traduction (BLEU, chrF++), test bootstrap apparié, détecteurs d'erreurs
7. Dataset / collator / génération pour Whisper (import paresseux de torch)

Usage : placer ce fichier à côté des notebooks, puis `import tedxtn_utils as U`.
"""
from __future__ import annotations

import os
import random
import re
import subprocess
import unicodedata
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

try:  # torch n'est nécessaire que pour la partie modèles
    import torch
    from torch.utils.data import Dataset
except ImportError:  # pragma: no cover
    torch = None
    Dataset = object

REPO_ID = "fbougares/TEDxTN"
SAMPLE_RATE = 16_000
SEED = 42


def set_seed(seed: int = SEED) -> None:
    """Fixe toutes les graines aléatoires pour la reproductibilité."""
    random.seed(seed)
    np.random.seed(seed)
    if torch is not None:
        torch.manual_seed(seed)
        torch.cuda.manual_seed_all(seed)


# ======================================================================
# 1. CHARGEMENT DU CORPUS
# ======================================================================
_SPLIT_ALIASES = {"train": "train", "validation": "validation", "valid": "validation",
                  "dev": "validation", "val": "validation", "test": "test"}
_FILE_RE = re.compile(r"^(?P<split>train|validation|valid|dev|val|test)(?P<en>\.en)?\.csv$")
_KEY = ["audio_filename", "start_time", "end_time"]


def _merge_translation(tr: pd.DataFrame, en: pd.DataFrame) -> pd.DataFrame:
    """Aligne la traduction anglaise sur la transcription.

    Stratégie : jointure sur (talk, début, fin) arrondis à la milliseconde ;
    repli sur l'alignement positionnel si les deux tables ont la même taille.
    """
    def rounded(d):
        d = d.copy()
        d["start_time"] = d["start_time"].round(3)
        d["end_time"] = d["end_time"].round(3)
        return d

    if all(c in en.columns for c in _KEY):
        try:
            m = rounded(tr).merge(rounded(en)[_KEY + ["translation"]], on=_KEY,
                                  how="left", validate="one_to_one")
            if m["translation"].isna().mean() < 0.01:
                return m
        except Exception:
            pass
    if len(tr) == len(en):  # repli positionnel
        out = tr.copy()
        out["translation"] = en["translation"].values
        return out
    raise ValueError("Impossible d'aligner transcription et traduction "
                     f"({len(tr)} vs {len(en)} lignes).")


def load_tedxtn(cache_dir: Optional[str] = None, with_translation: bool = True) -> Dict[str, pd.DataFrame]:
    """Télécharge les CSV du dépôt `fbougares/TEDxTN` et renvoie {split: DataFrame}.

    Colonnes : split, segment_id, audio_filename, start_time, end_time, duration,
    transcription, [translation].
    Les noms de fichiers sont détectés automatiquement (train.csv, train.en.csv, ...).
    """
    from huggingface_hub import HfApi, hf_hub_download

    files = HfApi().list_repo_files(REPO_ID, repo_type="dataset")
    found: Dict[Tuple[str, bool], str] = {}
    for f in files:
        m = _FILE_RE.match(os.path.basename(f))
        if m:
            found[(_SPLIT_ALIASES[m["split"]], bool(m["en"]))] = f

    out = {}
    for split in ("train", "validation", "test"):
        if (split, False) not in found:
            raise FileNotFoundError(f"Fichier de transcription introuvable pour '{split}'. "
                                    f"Fichiers du dépôt : {files}")
        path = hf_hub_download(REPO_ID, found[(split, False)], repo_type="dataset", cache_dir=cache_dir)
        df = pd.read_csv(path)
        if with_translation and (split, True) in found:
            en_path = hf_hub_download(REPO_ID, found[(split, True)], repo_type="dataset", cache_dir=cache_dir)
            df = _merge_translation(df, pd.read_csv(en_path))
        df["transcription"] = df["transcription"].fillna("").astype(str).str.strip()
        if "translation" in df.columns:
            df["translation"] = df["translation"].fillna("").astype(str).str.strip()
        df.insert(0, "split", split)
        df.insert(1, "segment_id", [f"{split}_{i:06d}" for i in range(len(df))])
        df["duration"] = df["end_time"] - df["start_time"]
        out[split] = df.reset_index(drop=True)
    return out


# ======================================================================
# 2. ACQUISITION DE L'AUDIO ET DÉCOUPAGE
# ======================================================================
def save_url_template(talks: Sequence[str], path: Path) -> None:
    """Crée un CSV `audio_filename,url` à compléter (ou corriger) manuellement."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame({"audio_filename": sorted(set(talks)), "url": ""}).to_csv(path, index=False)


def download_talk(name: str, source: str, audio_dir: Path) -> Path:
    """Télécharge l'audio d'un talk et le convertit en WAV mono 16 kHz.

    `source` est soit une URL YouTube, soit un texte de recherche (`ytsearch1:`).
    """
    import yt_dlp

    audio_dir = Path(audio_dir)
    audio_dir.mkdir(parents=True, exist_ok=True)
    query = source if source.startswith("http") else f"ytsearch1:{source}"
    opts = {"format": "bestaudio/best", "outtmpl": str(audio_dir / f"{name}.raw.%(ext)s"),
            "quiet": True, "noprogress": True, "noplaylist": True}
    with yt_dlp.YoutubeDL(opts) as ydl:
        ydl.download([query])
    raws = sorted(audio_dir.glob(f"{name}.raw.*"))
    if not raws:
        raise RuntimeError("Téléchargement sans fichier produit.")
    out = audio_dir / f"{name}.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raws[0]),
                    "-ar", str(SAMPLE_RATE), "-ac", "1", str(out)], check=True)
    for r in raws:
        r.unlink(missing_ok=True)
    return out


def ensure_audio(talks_df: pd.DataFrame, audio_dir: Path, url_csv: Optional[Path] = None,
                 allow_search: bool = True) -> pd.DataFrame:
    """Garantit la présence d'un WAV par talk et renvoie un rapport de contrôle.

    Ordre de priorité : fichier déjà présent > URL du CSV > recherche par titre.
    Contrôle de cohérence : la durée du WAV doit couvrir le dernier segment annoté.
    """
    import soundfile as sf

    audio_dir = Path(audio_dir)
    audio_dir.mkdir(parents=True, exist_ok=True)
    url_map: Dict[str, str] = {}
    if url_csv and Path(url_csv).exists():
        m = pd.read_csv(url_csv).dropna(subset=["url"])
        url_map = {k: v for k, v in zip(m["audio_filename"], m["url"]) if str(v).startswith("http")}

    max_end = talks_df.groupby("audio_filename")["end_time"].max()
    rows = []
    for name, end in max_end.items():
        wav = audio_dir / f"{name}.wav"
        status = "present"
        if not wav.exists():
            src = url_map.get(name) or (name.replace("_", " ") if allow_search else None)
            if src is None:
                status = "missing (no url)"
            else:
                try:
                    download_talk(name, src, audio_dir)
                    status = "downloaded" if name in url_map else "downloaded (title search)"
                except Exception as e:  # réseau, blocage YouTube, vidéo privée...
                    status = f"error: {type(e).__name__}: {str(e)[:70]}"
        dur = sf.info(str(wav)).duration if wav.exists() else np.nan
        rows.append({"audio_filename": name, "status": status, "wav_duration_s": dur,
                     "last_segment_end_s": end, "coverage_ok": bool(dur + 1.0 >= end) if wav.exists() else False})
    return pd.DataFrame(rows)


def load_segment(audio_dir: Path, name: str, start: float, end: float, sr: int = SAMPLE_RATE) -> np.ndarray:
    """Lit uniquement le segment [start, end] (en secondes) d'un WAV, mono float32 à `sr`."""
    import soundfile as sf

    path = str(Path(audio_dir) / f"{name}.wav")
    info = sf.info(path)
    s, e = int(round(start * info.samplerate)), int(round(end * info.samplerate))
    x, _ = sf.read(path, start=s, stop=e, dtype="float32", always_2d=True)
    x = x.mean(axis=1)
    if info.samplerate != sr:
        import librosa
        x = librosa.resample(x, orig_sr=info.samplerate, target_sr=sr)
    return x


def speed_perturb(x: np.ndarray, factor: float, sr: int = SAMPLE_RATE) -> np.ndarray:
    """Perturbation de vitesse (factor>1 = plus rapide) par rééchantillonnage."""
    import librosa
    return librosa.resample(x, orig_sr=int(sr * factor), target_sr=sr)


def add_noise(x: np.ndarray, snr_db: float, rng: np.random.Generator) -> np.ndarray:
    """Ajoute un bruit blanc gaussien au rapport signal/bruit demandé (dB)."""
    p_sig = float(np.mean(x ** 2)) + 1e-10
    p_noise = p_sig / (10 ** (snr_db / 10))
    return (x + rng.normal(0, np.sqrt(p_noise), size=x.shape)).astype(np.float32)


# ======================================================================
# 3. NORMALISATION DE TEXTE ET ANALYSE DES ÉCRITURES
# ======================================================================
_DIACRITICS = re.compile(r"[\u064B-\u0652\u0670\u0640]")  # tashkîl, alif suscrit, tatwîl
_ARABIC_INDIC = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
_ORTH_MAP = str.maketrans({
    "أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا",   # variantes de l'alif
    "ى": "ي", "ة": "ه", "ؤ": "و", "ئ": "ي",   # ya / ta marbûta / hamza sur support
    "ڨ": "ق", "گ": "ق", "ڤ": "ف", "پ": "ب", "چ": "ج",  # lettres dialectales / emprunts
})
_AR_RE = re.compile(r"[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF]")
_LAT_RE = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿŒœ]")


def basic_normalize(text: str) -> str:
    """Normalisation « neutre » pour l'évaluation (niveau principal).

    NFKC, minuscules, suppression des diacritiques/tatwîl, chiffres arabes -> ASCII,
    ponctuation supprimée (apostrophes et traits d'union internes conservés pour
    le français : « l'énergie », « peut-être »), espaces normalisés.
    L'orthographe n'est PAS modifiée : on mesure donc ce que le système a vraiment écrit.
    """
    t = unicodedata.normalize("NFKC", str(text)).lower().replace("’", "'")
    t = _DIACRITICS.sub("", t).translate(_ARABIC_INDIC)
    t = "".join(" " if (unicodedata.category(c)[0] in "PS" and c not in "'-") else c for c in t)
    toks = [w.strip("'-") for w in t.split()]
    return " ".join(w for w in toks if w)


def orthographic_normalize(text: str) -> str:
    """Normalisation « indulgente » : unifie les variantes orthographiques courantes.

    S'applique par-dessus `basic_normalize`. Sert (i) à une WER lenient qui neutralise
    l'absence d'orthographe standard, (ii) à l'extension de normalisation du dialecte.
    """
    t = basic_normalize(text).translate(_ORTH_MAP)
    return re.sub(r"(.)\1{2,}", r"\1", t)  # allongements : « ااا » -> « ا »


NORMALIZERS = {"raw": lambda s: " ".join(str(s).split()), "basic": basic_normalize,
               "ortho": orthographic_normalize}

HESITATIONS = {"آ", "أ", "إم", "آم", "أم", "ام", "اه", "أه", "آه", "ا"}
HESITATIONS_NORM = {orthographic_normalize(h) for h in HESITATIONS} | {"ا"}


def token_script(tok: str) -> str:
    """'ar' (arabe), 'lat' (latin), 'mixed' (intra-mot) ou 'other' (chiffres, symboles)."""
    a, l = bool(_AR_RE.search(tok)), bool(_LAT_RE.search(tok))
    return "mixed" if a and l else "ar" if a else "lat" if l else "other"


def segment_type(text: str) -> str:
    """TUN (tout en script arabe), FOR (tout en latin), MIXED (au moins un mot latin/mixte).

    Approximation par l'écriture, alignée sur les trois sous-ensembles de l'article
    (TUN / MIXED / FOR, Table 9) : le français et l'anglais ne sont pas distingués.
    """
    sc = [token_script(t) for t in str(text).split()]
    sc = [s for s in sc if s != "other"]
    if not sc:
        return "EMPTY"
    if all(s == "ar" for s in sc):
        return "TUN"
    if all(s == "lat" for s in sc):
        return "FOR"
    return "MIXED"


def script_cmi(text: str) -> float:
    """Proxy du Code-Mixing Index (Das & Gambäck, 2014) fondé sur l'écriture, en %.

    CMI = 100 * (1 - max_i(w_i) / n) avec deux « langues » : script arabe (mots arabes
    + intra-mots) et script latin. Borne basse du vrai CMI (FR/EN non séparés).
    """
    sc = [token_script(t) for t in str(text).split()]
    sc = [s for s in sc if s != "other"]
    if not sc:
        return 0.0
    ar = sum(s in ("ar", "mixed") for s in sc)
    return 100.0 * (1 - max(ar, len(sc) - ar) / len(sc))


# ======================================================================
# 4. MÉTRIQUES ASR
# ======================================================================
def _lev():
    from rapidfuzz.distance import Levenshtein
    return Levenshtein


def edit_distance(a: Sequence, b: Sequence) -> int:
    """Distance de Levenshtein entre deux séquences (mots ou caractères)."""
    return _lev().distance(list(a), list(b))


def asr_metrics(refs: Sequence[str], hyps: Sequence[str], level: str = "basic") -> Dict[str, float]:
    """WER, CER et MER (en %) après normalisation `level` ∈ {raw, basic, ortho}.

    WER = (S+D+I)/N_mots_ref ; CER idem au niveau caractère ; MER = (S+D+I)/(S+D+I+H).
    Les références vides après normalisation sont écartées.
    """
    norm = NORMALIZERS[level]
    pairs = [(norm(r), norm(h)) for r, h in zip(refs, hyps)]
    pairs = [(r, h) for r, h in pairs if r]
    we = wn = ce = cn = ms = mh = 0
    for r, h in pairs:
        rw, hw = r.split(), h.split()
        ops = _lev().opcodes(rw, hw)
        d = edit_distance(rw, hw)
        we += d
        wn += len(rw)
        ce += edit_distance(r, h)
        cn += len(r)
        hits = sum(o.src_end - o.src_start for o in ops if o.tag == "equal")
        ms += d
        mh += hits
    return {"WER": 100 * we / max(wn, 1), "CER": 100 * ce / max(cn, 1),
            "MER": 100 * ms / max(ms + mh, 1), "n_segments": len(pairs), "n_ref_words": wn}


def per_segment_errors(refs: Sequence[str], hyps: Sequence[str], level: str = "basic") -> pd.DataFrame:
    """Erreurs mot par segment : colonnes idx, n_ref, errors, wer (pour bootstrap/analyses)."""
    norm = NORMALIZERS[level]
    rows = []
    for i, (r, h) in enumerate(zip(refs, hyps)):
        rw, hw = norm(r).split(), norm(h).split()
        if rw:
            e = edit_distance(rw, hw)
            rows.append((i, len(rw), e, 100 * e / len(rw)))
    return pd.DataFrame(rows, columns=["idx", "n_ref", "errors", "wer"])


def bootstrap_wer_ci(seg: pd.DataFrame, n_boot: int = 1000, alpha: float = 0.05, seed: int = SEED
                     ) -> Tuple[float, float, float]:
    """IC bootstrap (rééchantillonnage des segments) du WER corpus : (WER, borne basse, borne haute)."""
    rng = np.random.default_rng(seed)
    e, n = seg["errors"].to_numpy(), seg["n_ref"].to_numpy()
    idx = rng.integers(0, len(seg), size=(n_boot, len(seg)))
    w = 100 * e[idx].sum(1) / n[idx].sum(1)
    return 100 * e.sum() / n.sum(), float(np.quantile(w, alpha / 2)), float(np.quantile(w, 1 - alpha / 2))


# ======================================================================
# 5. ANALYSE AUTOMATIQUE DES ERREURS ASR
# ======================================================================
def char_error_ratio(ref: str, hyp: str) -> float:
    return edit_distance(ref, hyp) / max(len(ref), 1)


def categorize_substitution(ref_w: str, hyp_w: str) -> str:
    """Classe une substitution mot-à-mot dans une catégorie linguistique interprétable.

    - script_mismatch      : même mot écrit en arabe vs latin (constat central de l'article)
    - intra_word_cs        : mot mixte (clitique arabe + base latine) impliqué
    - orthographic_variant : identiques après unification orthographique (pas d'orthographe standard)
    - hesitation           : euh/آ/إم... impliquées
    - foreign_spelling / foreign_other : deux mots latins proches / différents
    - phonetic_near_miss   : mots arabes proches (CER mot <= 0.34) -> confusion phonétique/dialectale
    - lexical_substitution : autre erreur lexicale
    """
    rs, hs = token_script(ref_w), token_script(hyp_w)
    if {rs, hs} == {"ar", "lat"}:
        return "script_mismatch"
    if "mixed" in (rs, hs):
        return "intra_word_cs"
    ro, ho = orthographic_normalize(ref_w), orthographic_normalize(hyp_w)
    if ro == ho:
        return "orthographic_variant"
    if ro in HESITATIONS_NORM or ho in HESITATIONS_NORM:
        return "hesitation"
    if rs == hs == "lat":
        return "foreign_spelling" if char_error_ratio(ref_w, hyp_w) <= 0.34 else "foreign_other"
    if char_error_ratio(ref_w, hyp_w) <= 0.34:
        return "phonetic_near_miss"
    return "lexical_substitution"


def analyze_word_errors(seg_ids: Sequence[str], refs: Sequence[str], hyps: Sequence[str],
                        level: str = "basic") -> pd.DataFrame:
    """Aligne chaque paire (réf, hyp) et renvoie un DataFrame des erreurs mot-à-mot.

    Colonnes : segment_id, op ∈ {substitution, deletion, insertion}, ref_word, hyp_word, category.
    """
    norm = NORMALIZERS[level]
    rows = []
    for sid, r, h in zip(seg_ids, refs, hyps):
        rw, hw = norm(r).split(), norm(h).split()
        if not rw and not hw:
            continue
        for op in _lev().opcodes(rw, hw):
            if op.tag == "replace":
                n = min(op.src_end - op.src_start, op.dest_end - op.dest_start)
                for k in range(n):
                    a, b = rw[op.src_start + k], hw[op.dest_start + k]
                    rows.append((sid, "substitution", a, b, categorize_substitution(a, b)))
                for a in rw[op.src_start + n:op.src_end]:
                    rows.append((sid, "deletion", a, "", "hesitation_deletion" if orthographic_normalize(a) in HESITATIONS_NORM else "deletion"))
                for b in hw[op.dest_start + n:op.dest_end]:
                    rows.append((sid, "insertion", "", b, "insertion"))
            elif op.tag == "delete":
                for a in rw[op.src_start:op.src_end]:
                    rows.append((sid, "deletion", a, "", "hesitation_deletion" if orthographic_normalize(a) in HESITATIONS_NORM else "deletion"))
            elif op.tag == "insert":
                for b in hw[op.dest_start:op.dest_end]:
                    rows.append((sid, "insertion", "", b, "insertion"))
    return pd.DataFrame(rows, columns=["segment_id", "op", "ref_word", "hyp_word", "category"])


# ======================================================================
# 6. MÉTRIQUES DE TRADUCTION
# ======================================================================
def strip_punct(text: str) -> str:
    """Supprime la ponctuation (protocole de l'article : BLEU « sans ponctuation », casse conservée)."""
    t = "".join(" " if (unicodedata.category(c)[0] in "PS" and c not in "'-") else c
                for c in unicodedata.normalize("NFKC", str(text)).replace("’", "'"))
    return " ".join(w.strip("'-") for w in t.split() if w.strip("'-"))


def mt_scores(refs: Sequence[str], hyps: Sequence[str]) -> Dict[str, float]:
    """BLEU (sacreBLEU 13a, sensible à la casse), BLEU sans ponctuation (comme l'article) et chrF++."""
    import sacrebleu
    refs, hyps = list(refs), list(hyps)
    return {
        "BLEU": sacrebleu.corpus_bleu(hyps, [refs]).score,
        "BLEU_nopunct": sacrebleu.corpus_bleu([strip_punct(h) for h in hyps], [[strip_punct(r) for r in refs]]).score,
        "chrF++": sacrebleu.corpus_chrf(hyps, [refs], word_order=2).score,
    }


def paired_bootstrap_bleu(refs: Sequence[str], hyp_a: Sequence[str], hyp_b: Sequence[str],
                          n_boot: int = 300, seed: int = SEED) -> Dict[str, float]:
    """Test bootstrap apparié (Koehn, 2004) : P(BLEU_A > BLEU_B) et IC95% de la différence."""
    import sacrebleu
    rng = np.random.default_rng(seed)
    refs, hyp_a, hyp_b = list(refs), list(hyp_a), list(hyp_b)
    n, diffs = len(refs), []
    for _ in range(n_boot):
        idx = rng.integers(0, n, n)
        r = [refs[i] for i in idx]
        a = sacrebleu.corpus_bleu([hyp_a[i] for i in idx], [r]).score
        b = sacrebleu.corpus_bleu([hyp_b[i] for i in idx], [r]).score
        diffs.append(a - b)
    d = np.array(diffs)
    return {"mean_diff": float(d.mean()), "ci_low": float(np.quantile(d, .025)),
            "ci_high": float(np.quantile(d, .975)), "p_A_better": float((d > 0).mean())}


def sentence_chrf(ref: str, hyp: str) -> float:
    import sacrebleu
    return sacrebleu.sentence_chrf(hyp, [ref], word_order=2).score


_FR_FUNC = {"le", "la", "les", "des", "une", "est", "que", "qui", "pas", "pour", "dans", "mais", "avec", "je",
            "tu", "il", "elle", "nous", "vous", "ils", "du", "au", "aux", "et", "ce", "cette", "sur", "donc"}


def mt_error_flags(ref: str, hyp: str) -> List[str]:
    """Détecteurs heuristiques de catégories d'erreurs de traduction (un segment peut en cumuler)."""
    flags, toks, rtoks = [], hyp.lower().split(), ref.lower().split()
    if not toks:
        return ["empty_output"]
    if len(toks) >= 8 and len(set(toks)) / len(toks) < 0.5:
        flags.append("repetition_hallucination")
    if rtoks and len(toks) / len(rtoks) < 0.6:
        flags.append("under_translation")
    if rtoks and len(toks) / len(rtoks) > 1.6:
        flags.append("over_generation")
    if _AR_RE.search(hyp):
        flags.append("arabic_script_leak")
    if sum(t.strip(".,!?;:'\"") in _FR_FUNC for t in toks) >= 2:
        flags.append("french_not_translated")
    if sum(t in {"uh", "um", "uhm", "er", "ah", "mm"} for t in toks) > sum(t in {"uh", "um", "uhm", "er", "ah", "mm"} for t in rtoks) + 1:
        flags.append("disfluency_mismatch")
    return flags or ["no_flag"]


# ======================================================================
# 7. WHISPER : DATASET, COLLATOR, GÉNÉRATION
# ======================================================================
class SegmentDataset(Dataset):
    """Dataset PyTorch paresseux : lit le segment audio et calcule les features à la volée.

    Évite de stocker ~15 000 spectrogrammes en mémoire. `text_col=None` -> pas de labels
    (inférence). `augment=True` -> perturbation de vitesse (0.9/1.0/1.1) et bruit (SNR 10-30 dB).
    """

    def __init__(self, df: pd.DataFrame, audio_dir: Path, processor, text_col: Optional[str] = None,
                 augment: bool = False, seed: int = SEED):
        self.df = df.reset_index(drop=True)
        self.audio_dir, self.processor, self.text_col = Path(audio_dir), processor, text_col
        self.augment, self.rng = augment, np.random.default_rng(seed)

    def __len__(self) -> int:
        return len(self.df)

    def __getitem__(self, i: int) -> Dict[str, Any]:
        row = self.df.iloc[i]
        x = load_segment(self.audio_dir, row["audio_filename"], row["start_time"], row["end_time"])
        if self.augment:
            f = float(self.rng.choice([0.9, 1.0, 1.1]))
            if f != 1.0:
                x = speed_perturb(x, f)
            if self.rng.random() < 0.5:
                x = add_noise(x, float(self.rng.uniform(10, 30)), self.rng)
        item = {"input_features": self.processor.feature_extractor(x, sampling_rate=SAMPLE_RATE).input_features[0]}
        if self.text_col is not None:
            item["labels"] = self.processor.tokenizer(row[self.text_col]).input_ids
        return item


@dataclass
class WhisperDataCollator:
    """Regroupe en batch : padding des features et des labels (-100 pour ignorer le padding)."""
    processor: Any
    decoder_start_token_id: int

    def __call__(self, features: List[Dict[str, Any]]) -> Dict[str, Any]:
        batch = self.processor.feature_extractor.pad(
            [{"input_features": f["input_features"]} for f in features], return_tensors="pt")
        if "labels" in features[0]:
            lab = self.processor.tokenizer.pad([{"input_ids": f["labels"]} for f in features], return_tensors="pt")
            labels = lab["input_ids"].masked_fill(lab.attention_mask.ne(1), -100)
            if (labels[:, 0] == self.decoder_start_token_id).all().cpu().item():
                labels = labels[:, 1:]  # le décodeur ajoute lui-même le token de début
            batch["labels"] = labels
        return batch


def load_whisper(model_name: str, language: str = "arabic", task: str = "transcribe", device: Optional[str] = None):
    """Charge (processor, model) Whisper configurés pour une langue et une tâche."""
    from transformers import WhisperForConditionalGeneration, WhisperProcessor
    processor = WhisperProcessor.from_pretrained(model_name, language=language, task=task)
    model = WhisperForConditionalGeneration.from_pretrained(model_name)
    model.generation_config.language = language
    model.generation_config.task = task
    model.generation_config.forced_decoder_ids = None
    model.config.forced_decoder_ids = None
    if device is None:
        device = "cuda" if torch.cuda.is_available() else "cpu"
    return processor, model.to(device)


def whisper_generate(model, processor, df: pd.DataFrame, audio_dir: Path, language: str = "arabic",
                     task: str = "transcribe", batch_size: int = 16, num_beams: int = 1,
                     max_new_tokens: int = 128, num_workers: int = 2) -> List[str]:
    """Génère transcriptions (task='transcribe') ou traductions anglaises (task='translate')."""
    from torch.utils.data import DataLoader
    from tqdm.auto import tqdm

    ds = SegmentDataset(df, audio_dir, processor, text_col=None)
    dl = DataLoader(ds, batch_size=batch_size, num_workers=num_workers,
                    collate_fn=WhisperDataCollator(processor, model.config.decoder_start_token_id))
    model.eval()
    outs: List[str] = []
    for batch in tqdm(dl, desc=f"whisper[{task}]"):
        feats = batch["input_features"].to(model.device, dtype=model.dtype)
        with torch.no_grad():
            ids = model.generate(input_features=feats, language=language, task=task,
                                 num_beams=num_beams, max_new_tokens=max_new_tokens)
        outs += processor.batch_decode(ids, skip_special_tokens=True)
    return [o.strip() for o in outs]


def make_compute_metrics(processor, kind: str = "asr"):
    """Fabrique la fonction `compute_metrics` du Seq2SeqTrainer (kind='asr' -> WER/CER, 'mt' -> BLEU/chrF++)."""
    tok = processor.tokenizer

    def fn(pred):
        ids = pred.predictions[0] if isinstance(pred.predictions, tuple) else pred.predictions
        labels = pred.label_ids.copy()
        labels[labels == -100] = tok.pad_token_id
        hyp = tok.batch_decode(ids, skip_special_tokens=True)
        ref = tok.batch_decode(labels, skip_special_tokens=True)
        if kind == "asr":
            m = asr_metrics(ref, hyp)
            return {"wer": m["WER"], "cer": m["CER"]}
        m = mt_scores(ref, hyp)
        return {"bleu": m["BLEU"], "chrf": m["chrF++"]}

    return fn
