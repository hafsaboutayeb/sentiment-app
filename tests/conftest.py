import sys
from pathlib import Path

import mlflow
import pytest

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))

from src.make_demo import generer  # noqa: E402
from src.prepare import preparer  # noqa: E402


@pytest.fixture(scope="session")
def jeu():
    return generer()


@pytest.fixture()
def donnees(jeu, tmp_path):
    train, test = preparer(jeu, seed=42, test_size=0.25)
    dossier = tmp_path / "prepared"
    dossier.mkdir()
    train.to_csv(dossier / "train.csv", index=False)
    test.to_csv(dossier / "test.csv", index=False)
    return dossier


@pytest.fixture()
def suivi(tmp_path):
    """Base MLflow isolée pour chaque test."""
    mlflow.set_tracking_uri(f"sqlite:///{tmp_path / 'mlflow.db'}")
    yield
    mlflow.set_tracking_uri("sqlite:///mlflow.db")


def lancer_train(monkeypatch, donnees, tmp_path, *args):
    from src import train
    monkeypatch.setattr(sys, "argv", ["train.py", "--donnees", str(donnees),
                                      "--modeles", str(tmp_path / "models"), *args])
    train.main()
