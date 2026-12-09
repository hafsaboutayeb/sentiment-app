import mlflow
from mlflow import MlflowClient

from tests.conftest import lancer_train


def _dernier_run():
    exp = mlflow.get_experiment_by_name("sentiment-app")
    return mlflow.search_runs(experiment_ids=[exp.experiment_id], output_format="list")[0]


def test_run_termine(donnees, suivi, tmp_path, monkeypatch):
    lancer_train(monkeypatch, donnees, tmp_path)
    assert _dernier_run().info.status == "FINISHED"


def test_parametres_journalises(donnees, suivi, tmp_path, monkeypatch):
    lancer_train(monkeypatch, donnees, tmp_path)
    p = _dernier_run().data.params
    assert p["ngram_range"] == "1-2" and p["min_df"] == "2"


def test_metrique_journalisee(donnees, suivi, tmp_path, monkeypatch):
    lancer_train(monkeypatch, donnees, tmp_path)
    assert 0 <= _dernier_run().data.metrics["f1_macro"] <= 1


def test_modele_rechargeable(donnees, suivi, tmp_path, monkeypatch):
    lancer_train(monkeypatch, donnees, tmp_path)
    modele = mlflow.pyfunc.load_model(f"runs:/{_dernier_run().info.run_id}/model")
    assert len(modele.predict(["Le film est excellent."])) == 1


def test_option_ngram_max(donnees, suivi, tmp_path, monkeypatch):
    lancer_train(monkeypatch, donnees, tmp_path, "--ngram-max", "3")
    run = _dernier_run()
    assert run.data.params["ngram_range"] == "1-3"
    assert run.info.run_name == "tfidf-logreg-ngram3"
