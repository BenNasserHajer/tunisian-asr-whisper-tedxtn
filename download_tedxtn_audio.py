#!/usr/bin/env python3
"""
Télécharge l'audio des 108 talks TEDxTN et le convertit en WAV 16 kHz mono.

Source des URL : fichier officiel TEDxTN_URLS.txt du dépôt Hugging Face fbougares/TEDxTN
(format : "<url> <audio_filename>" par ligne, '#' = commentaire).

Prérequis : yt-dlp et ffmpeg dans le PATH (winget install yt-dlp / Gyan.FFmpeg). Aucun pip install nécessaire.

Exemples :
    python download_tedxtn_audio.py --limit 2        # test sur 2 talks
    python download_tedxtn_audio.py                  # tout télécharger (reprend là où il s'est arrêté)
    python download_tedxtn_audio.py --cookies-from-browser chrome   # si YouTube demande de se connecter

Résultat (compatible avec les notebooks du projet) :
    tedxtn_project_data/audio/<audio_filename>.wav
    tedxtn_project_data/youtube_urls.csv           (audio_filename,url)
    tedxtn_project_data/failed.csv                 (talks en échec, à corriger puis relancer)
"""
import argparse
import csv
import glob
import os
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

HF = "https://huggingface.co/datasets/fbougares/TEDxTN/resolve/main"
URLS_FILE = "TEDxTN_URLS.txt"
SPLITS = ["train", "dev", "test"]
SAMPLE_RATE = 16000


def fetch(url: str, dest: Path) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r, open(dest, "wb") as f:
        shutil.copyfileobj(r, f)
    return dest


def parse_urls(path: Path):
    """Renvoie une liste de (audio_filename, url). 1er mot = URL, dernier mot = nom de fichier."""
    items = []
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip().strip("|").strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) < 2 or not parts[0].startswith("http"):
            print(f"[!] Ligne ignorée : {line[:80]}")
            continue
        items.append((parts[-1], parts[0]))
    return items


def check_tools():
    for tool in ("yt-dlp", "ffmpeg", "ffprobe"):
        if shutil.which(tool) is None:
            sys.exit(f"Erreur : '{tool}' introuvable dans le PATH. "
                     f"Rouvrez le terminal après l'installation (winget), ou ajoutez-le au PATH.")


def download_one(name: str, url: str, audio_dir: Path, cookies_browser=None) -> None:
    out_wav = audio_dir / f"{name}.wav"
    tmp_wav = audio_dir / f"{name}.tmp.wav"
    for old in glob.glob(glob.escape(str(audio_dir / f"{name}.raw.")) + "*"):
        os.remove(old)

    cmd = ["yt-dlp", "-f", "bestaudio/best", "--no-playlist", "--quiet", "--no-warnings",
           "-o", str(audio_dir / f"{name}.raw.%(ext)s")]
    if cookies_browser:
        cmd += ["--cookies-from-browser", cookies_browser]
    cmd.append(url)
    r = subprocess.run(cmd, capture_output=True, text=True)
    raws = sorted(glob.glob(glob.escape(str(audio_dir / f"{name}.raw.")) + "*"))
    if r.returncode != 0 or not raws:
        raise RuntimeError((r.stderr or r.stdout or "yt-dlp a échoué").strip().splitlines()[-1][:200])

    try:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raws[0],
                        "-ar", str(SAMPLE_RATE), "-ac", "1", str(tmp_wav)], check=True)
        os.replace(tmp_wav, out_wav)  # écriture atomique : pas de WAV à moitié écrit
    finally:
        for f in raws:
            os.remove(f)
        if tmp_wav.exists():
            tmp_wav.unlink()


def wav_duration(path: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "default=nw=1:nk=1", str(path)], capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return float("nan")


def verify(items, audio_dir: Path, cache_dir: Path):
    """Compare la durée de chaque WAV au dernier segment annoté dans les CSV du corpus."""
    print("\n== Vérification (durée WAV vs dernier segment annoté) ==")
    max_end, corpus_names = {}, set()
    for s in SPLITS:
        p = fetch(f"{HF}/{s}.csv", cache_dir / f"{s}.csv")
        with open(p, encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                n = row["audio_filename"]
                corpus_names.add(n)
                try:
                    max_end[n] = max(max_end.get(n, 0.0), float(row["end_time"]))
                except (ValueError, TypeError):
                    pass
    url_names = {n for n, _ in items}
    print(f"Talks dans les CSV du corpus : {len(corpus_names)} | dans {URLS_FILE} : {len(url_names)}")
    if corpus_names - url_names:
        print("[!] Talks du corpus SANS URL :", sorted(corpus_names - url_names))
    if url_names - corpus_names:
        print("[!] URL sans talk correspondant dans le corpus :", sorted(url_names - corpus_names))

    bad = []
    for n in sorted(corpus_names & url_names):
        wav = audio_dir / f"{n}.wav"
        if not wav.exists():
            bad.append((n, "WAV absent"))
            continue
        d = wav_duration(wav)
        if not d + 1.0 >= max_end.get(n, 0):
            bad.append((n, f"WAV {d:.0f}s < dernier segment {max_end[n]:.0f}s (mauvaise vidéo ?)"))
    if bad:
        print(f"\n{len(bad)} talk(s) à corriger :")
        for n, why in bad:
            print(f"  - {n}: {why}")
    else:
        print("Tous les talks sont présents et couvrent les segments annotés.")
    return bad


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default="tedxtn_project_data", help="dossier de travail du projet")
    ap.add_argument("--urls", default=None, help=f"chemin local de {URLS_FILE} (sinon téléchargé depuis Hugging Face)")
    ap.add_argument("--limit", type=int, default=None, help="ne traiter que les N premiers talks (test)")
    ap.add_argument("--retries", type=int, default=3)
    ap.add_argument("--sleep", type=float, default=3.0, help="pause (s) entre deux talks")
    ap.add_argument("--cookies-from-browser", default=None, help="ex. chrome, firefox, edge (en cas de blocage YouTube)")
    ap.add_argument("--no-verify", action="store_true", help="ne pas vérifier les durées à la fin")
    a = ap.parse_args()

    check_tools()
    out = Path(a.out)
    audio_dir = out / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)

    urls_path = Path(a.urls) if a.urls else fetch(f"{HF}/{URLS_FILE}", out / "hf_cache" / URLS_FILE)
    items = parse_urls(urls_path)
    print(f"{len(items)} talks dans {URLS_FILE}")

    # CSV attendu par U.ensure_audio (audio_filename,url)
    with open(out / "youtube_urls.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["audio_filename", "url"])
        w.writerows(items)

    todo = items[: a.limit] if a.limit else items
    failed = []
    for i, (name, url) in enumerate(todo, 1):
        wav = audio_dir / f"{name}.wav"
        tag = f"[{i}/{len(todo)}] {name}"
        if wav.exists() and wav.stat().st_size > 0:
            print(f"{tag}  déjà présent, ignoré")
            continue
        for attempt in range(1, a.retries + 1):
            try:
                print(f"{tag}  téléchargement (essai {attempt}/{a.retries}) ...", flush=True)
                download_one(name, url, audio_dir, a.cookies_from_browser)
                print(f"{tag}  OK ({wav.stat().st_size / 1e6:.1f} Mo)")
                break
            except Exception as e:
                print(f"{tag}  échec : {e}")
                if attempt == a.retries:
                    failed.append((name, url, str(e)))
                else:
                    time.sleep(5 * attempt)
        time.sleep(a.sleep)

    if failed:
        with open(out / "failed.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["audio_filename", "url", "error"])
            w.writerows(failed)
        print(f"\n{len(failed)} échec(s) -> {out / 'failed.csv'}")
        print("Corrigez l'URL dans le fichier d'URL (ou téléchargez à la main), puis relancez : "
              "les talks déjà faits sont ignorés.")
    else:
        print("\nTous les talks demandés ont été téléchargés.")

    if not a.no_verify and not a.limit:
        try:
            verify(items, audio_dir, out / "hf_cache")
        except Exception as e:
            print(f"[!] Vérification impossible ({e}). Relancez avec une connexion Internet.")

    n_wav = len(list(audio_dir.glob("*.wav")))
    print(f"\n{n_wav} WAV dans {audio_dir}")


if __name__ == "__main__":
    main()
