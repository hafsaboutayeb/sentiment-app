"""Raccord entre l'API et le modele entraine au TP2 (TP6 : chemin du modele configurable)."""
import importlib
import os
from pathlib import Path

from sentiment_app.predict import charger_modele
from sentiment_app.predict import predict as _predict

_predicteur = importlib.import_module("sentiment_app.predict")

# TP6 : le chemin vient de l'environnement (MODEL_PATH), sinon le chemin local habituel.
_DEFAUT = Path(__file__).resolve().parent.parent / "models" / "sentiment.joblib"
MODEL_PATH = Path(os.getenv("MODEL_PATH", str(_DEFAUT)))
_predicteur.MODELE = MODEL_PATH


class SentimentClassifier:
    """Enveloppe du modele TP2 avec l'interface attendue par l'API."""

    model_name = "tfidf-logreg (TP2, models/sentiment.joblib)"

    def __init__(self) -> None:
        charger_modele()  # echoue immediatement si le joblib manque : on ne demarre pas sans modele

    def predict(self, text: str) -> dict:
        """Renvoie {'label': 'POSITIVE'|'NEGATIVE', 'score': float, 'text': apercu}."""
        r = _predict(text)  # leve ValueError si le texte est vide
        return {"label": r["label"].upper(), "score": r["score"], "text": text[:100]}


def load_model() -> SentimentClassifier:
    """Construit le classifier (le cache de chargement est dans sentiment_app/predict.py)."""
    return SentimentClassifier()