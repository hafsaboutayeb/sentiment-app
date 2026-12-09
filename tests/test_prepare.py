import pandas as pd

from src.prepare import nettoyer, preparer


def test_nettoyer_retire_vides():
    df = pd.DataFrame({"texte": ["ok", "  ", None, "bien"], "label": ["positif"] * 4})
    assert list(nettoyer(df)["texte"]) == ["ok", "bien"]


def test_nettoyer_retire_doublons():
    df = pd.DataFrame({"texte": ["a", "a", "b"], "label": ["positif", "positif", "neutre"]})
    assert len(nettoyer(df)) == 2


def test_decoupage_tailles(jeu):
    train, test = preparer(jeu)
    assert (len(train), len(test)) == (217, 73)


def test_decoupage_sans_recouvrement(jeu):
    train, test = preparer(jeu)
    assert set(train["texte"]).isdisjoint(test["texte"])


def test_decoupage_stratifie(jeu):
    train, test = preparer(jeu)
    for label in jeu["label"].unique():
        assert abs((train["label"] == label).mean() - (test["label"] == label).mean()) < 0.03
