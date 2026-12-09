"""Entraîne TF-IDF + régression logistique et journalise un run MLflow."""
import argparse
import json
from pathlib import Path

import joblib
import mlflow
import mlflow.sklearn
import pandas as pd
import yaml
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.pipeline import Pipeline

RACINE = Path(__file__).resolve().parent.parent
DONNEES = RACINE / "data" / "prepared"
MODELES = RACINE / "models"


def construire_pipeline(ngram_max, min_df, seed):
    """Pipeline TF-IDF (n-grammes 1..ngram_max) suivi d'une régression logistique."""
    if ngram_max < 1:
        raise ValueError("ngram_max doit être >= 1")
    return Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, ngram_max), min_df=min_df, lowercase=True)),
        ("clf", LogisticRegression(max_iter=1000, random_state=seed)),
    ])


def entrainer(train, test, ngram_max, min_df, seed):
    """Retourne (pipeline entraîné, F1 macro sur le jeu de test)."""
    pipeline = construire_pipeline(ngram_max, min_df, seed)
    pipeline.fit(train["texte"], train["label"])
    f1 = f1_score(test["label"], pipeline.predict(test["texte"]), average="macro")
    return pipeline, float(f1)


def main():
    with open(RACINE / "params.yaml", encoding="utf-8") as f:
        p = yaml.safe_load(f)["train"]
    ap = argparse.ArgumentParser()
    ap.add_argument("--ngram-max", type=int, default=p["ngram_max"])
    ap.add_argument("--min-df", type=int, default=p["min_df"])
    ap.add_argument("--seed", type=int, default=p["seed"])
    ap.add_argument("--donnees", default=str(DONNEES))
    ap.add_argument("--modeles", default=str(MODELES))
    a = ap.parse_args()

    donnees, modeles = Path(a.donnees), Path(a.modeles)
    train, test = pd.read_csv(donnees / "train.csv"), pd.read_csv(donnees / "test.csv")
    pipeline, f1 = entrainer(train, test, a.ngram_max, a.min_df, a.seed)

    modeles.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, modeles / "sentiment.joblib")
    (modeles / "metrics.json").write_text(json.dumps({"f1_macro": round(f1, 4)}), encoding="utf-8")

    mlflow.set_experiment("sentiment-app")
    with mlflow.start_run(run_name=f"tfidf-logreg-ngram{a.ngram_max}") as run:
        mlflow.log_param("ngram_range", f"1-{a.ngram_max}")
        mlflow.log_param("min_df", a.min_df)
        mlflow.log_param("seed", a.seed)
        mlflow.log_metric("f1_macro", f1)
        mlflow.log_artifact(str(modeles / "metrics.json"))
        mlflow.sklearn.log_model(pipeline, name="model")
    print(f"F1 macro (test) : {f1:.4f} | run MLflow : {run.info.run_id}")


if __name__ == "__main__":
    main()
