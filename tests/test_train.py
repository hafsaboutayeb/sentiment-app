import json

import pandas as pd
import pytest

from src.train import construire_pipeline, entrainer
from tests.conftest import lancer_train


def _charger(donnees):
    return pd.read_csv(donnees / "train.csv"), pd.read_csv(donnees / "test.csv")


def test_f1_dans_01(donnees):
    train, test = _charger(donnees)
    _, f1 = entrainer(train, test, 2, 2, 42)
    assert 0.0 <= f1 <= 1.0


def test_ngram_agrandit_vocabulaire(donnees):
    train, _ = _charger(donnees)
    tailles = []
    for n in (1, 2):
        p = construire_pipeline(n, 1, 42).fit(train["texte"], train["label"])
        tailles.append(len(p.named_steps["tfidf"].vocabulary_))
    assert tailles[1] > tailles[0]


def test_ngram_inferieur_a_1_refuse():
    with pytest.raises(ValueError):
        construire_pipeline(0, 2, 42)


def test_fichiers_de_sortie(donnees, suivi, tmp_path, monkeypatch):
    lancer_train(monkeypatch, donnees, tmp_path)
    assert (tmp_path / "models" / "sentiment.joblib").exists()
    assert "f1_macro" in json.loads((tmp_path / "models" / "metrics.json").read_text())


def test_entrainement_deterministe(donnees):
    train, test = _charger(donnees)
    assert entrainer(train, test, 2, 2, 42)[1] == entrainer(train, test, 2, 2, 42)[1]
