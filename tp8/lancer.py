"""Exécute le pipeline en local, sans cluster.

Usage : python lancer.py [seuil] [--cache]
L'écran montre l'essentiel ; le journal complet est dans journal.txt.
"""
import re
import sys
import time
import json
import os
import shutil
from pathlib import Path

UTILE = re.compile(r"avis, test|F1|promu|finished with|Skipping|Durée|Error|Traceback")


class Filtre:
    """Écrit tout dans journal.txt et n'affiche que les lignes utiles."""

    def __init__(self, ecran, journal):
        self.ecran, self.journal = ecran, journal

    def write(self, texte):
        self.journal.write(texte)
        for ligne in texte.splitlines():
            if UTILE.search(ligne):
                self.ecran.write(ligne.strip() + "\n")
        return len(texte)

    def flush(self):
        self.ecran.flush()
        self.journal.flush()


if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

journal = open("journal.txt", "w", encoding="utf-8")
sys.stdout = Filtre(sys.stdout, journal)
sys.stderr = Filtre(sys.stderr, journal)

options = [a for a in sys.argv[1:] if a != "--cache"]
try:
    seuil = float(options[0]) if options else 0.80
except ValueError:
    raise SystemExit("Erreur : le seuil doit etre un nombre entre 0 et 1.")
if not 0 <= seuil <= 1:
    raise SystemExit("Erreur : le seuil doit etre compris entre 0 et 1.")
cache = "--cache" in sys.argv

source = Path(__file__).resolve().parent / "data" / "demo_reviews.csv"
if not source.is_file():
    raise SystemExit(f"Erreur : fichier source introuvable : {source}")

debut = time.perf_counter()

if os.name == "nt":
    import joblib
    import pandas as pd
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import f1_score
    from sklearn.model_selection import train_test_split
    from sklearn.pipeline import make_pipeline

    df = pd.read_csv(source).dropna(subset=["text", "label"])
    df["text"] = df["text"].str.split().str.join(" ")
    df = df[df["text"] != ""].drop_duplicates(subset=["text"])
    train, test = train_test_split(
        df, test_size=0.25, random_state=42, stratify=df["label"]
    )
    print(f"train : {len(train)} avis, test : {len(test)} avis")

    output_dir = Path(__file__).resolve().parent / "local_outputs"
    output_dir.mkdir(parents=True, exist_ok=True)
    scores = []
    models = []
    all_metrics_path = output_dir / "metrics_all.json"

    if cache and all_metrics_path.is_file():
        with open(all_metrics_path, "r", encoding="utf-8") as metrics_file:
            cached = json.load(metrics_file)
        for ngram_max in (1, 2, 3):
            model_path = output_dir / f"modele_{ngram_max}.joblib"
            f1 = float(cached.get(str(ngram_max), {}).get("f1_macro", 0.0))
            if not model_path.is_file():
                f1 = 0.0
            models.append(model_path)
            scores.append(f1)
            print(f"ngram_max = {ngram_max} : F1 = {f1:.4f}")
    else:
        all_metrics = {}
        for ngram_max in (1, 2, 3):
            model = make_pipeline(
                TfidfVectorizer(ngram_range=(1, ngram_max), min_df=2),
                LogisticRegression(max_iter=1000, random_state=42),
            )
            model.fit(train["text"], train["label"])
            f1 = float(f1_score(test["label"], model.predict(test["text"]), average="macro"))
            model_path = output_dir / f"modele_{ngram_max}.joblib"
            joblib.dump(model, model_path)
            models.append(model_path)
            scores.append(f1)
            all_metrics[str(ngram_max)] = {"f1_macro": f1}
            print(f"ngram_max = {ngram_max} : F1 = {f1:.4f}")
        with open(all_metrics_path, "w", encoding="utf-8") as metrics_file:
            json.dump(all_metrics, metrics_file)

    best_index = max(range(len(scores)), key=scores.__getitem__)
    best_f1 = scores[best_index]
    print(f"Meilleur F1 : {best_f1:.4f}")

    if best_f1 >= seuil:
        champion = output_dir / "champion.joblib"
        shutil.copy(models[best_index], champion)
        with open(output_dir / "metrics.json", "w", encoding="utf-8") as metrics_file:
            json.dump({"f1_macro": best_f1, "ngram_max": best_index + 1}, metrics_file)
        print(f"Modèle promu (F1 = {best_f1:.4f})")
    else:
        print(f"Modèle non promu : F1 {best_f1:.4f} inférieur au seuil {seuil:.4f}")
else:
    from kfp import local  # noqa: E402
    from pipeline import pipeline_sentiment  # noqa: E402

    local.init(
        runner=local.SubprocessRunner(use_venv=False),
        enable_caching=cache,
    )
    pipeline_sentiment(source=str(source), seuil=seuil)
print(f"Durée : {time.perf_counter() - debut:.1f} s (seuil {seuil}, cache {'actif' if cache else 'inactif'})")
