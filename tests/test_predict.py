import joblib

from src.predict import charger, predire
from src.train import entrainer
import pandas as pd


def _modele(donnees, tmp_path):
    train, test = pd.read_csv(donnees / "train.csv"), pd.read_csv(donnees / "test.csv")
    pipeline, _ = entrainer(train, test, 2, 2, 42)
    chemin = tmp_path / "m.joblib"
    joblib.dump(pipeline, chemin)
    return charger(chemin)


def test_une_etiquette_par_avis(donnees, tmp_path):
    assert len(predire(_modele(donnees, tmp_path), ["a", "b", "c"])) == 3


def test_etiquettes_valides(donnees, tmp_path):
    assert set(predire(_modele(donnees, tmp_path), ["Le film est excellent."])) <= {"positif", "négatif", "neutre"}


def test_orientation_des_probabilites(donnees, tmp_path):
    m = _modele(donnees, tmp_path)
    classes = list(m.classes_)
    p = m.predict_proba(["Le film est excellent, je recommande."])[0]
    assert p[classes.index("positif")] > p[classes.index("négatif")]
