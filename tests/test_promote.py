import mlflow
from mlflow import MlflowClient

from src.promote import promouvoir
from tests.conftest import lancer_train


def test_promotion_acceptee_avec_alias(donnees, suivi, tmp_path, monkeypatch):
    lancer_train(monkeypatch, donnees, tmp_path)
    code, message = promouvoir(min_f1=0.5)
    assert code == 0 and message.startswith("Promu")
    assert MlflowClient().get_model_version_by_alias("sentiment", "champion").version in (1, "1")


def test_refus_sous_le_seuil_sans_alias(donnees, suivi, tmp_path, monkeypatch):
    lancer_train(monkeypatch, donnees, tmp_path)
    code, message = promouvoir(min_f1=1.01)
    assert code == 1 and message.startswith("Refusé")
    assert MlflowClient().search_registered_models() == []


def test_refus_sans_experience(suivi):
    code, _ = promouvoir(min_f1=0.5)
    assert code == 1
