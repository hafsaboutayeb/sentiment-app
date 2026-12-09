"""Prédit le sentiment d'avis, depuis le modèle local ou depuis le registre MLflow."""
import argparse
from pathlib import Path

import joblib

RACINE = Path(__file__).resolve().parent.parent
CHEMIN_LOCAL = RACINE / "models" / "sentiment.joblib"
URI_REGISTRE = "models:/sentiment@champion"


def charger(chemin=CHEMIN_LOCAL):
    """Charge le modèle local (joblib)."""
    return joblib.load(chemin)


def charger_registre(uri=URI_REGISTRE):
    """Charge le modèle servi par le registre via l'alias champion."""
    import mlflow.pyfunc
    return mlflow.pyfunc.load_model(uri)


def predire(modele, textes):
    """Retourne une étiquette par texte."""
    return [str(p) for p in modele.predict(list(textes))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("textes", nargs="+")
    ap.add_argument("--registre", action="store_true", help="utiliser models:/sentiment@champion")
    a = ap.parse_args()
    modele = charger_registre() if a.registre else charger()
    for texte, label in zip(a.textes, predire(modele, a.textes)):
        print(f"{label}\t{texte}")


if __name__ == "__main__":
    main()
