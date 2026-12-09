"""Sélectionne le meilleur run MLflow et le promeut (alias « champion ») si F1 >= seuil."""
import sys
from pathlib import Path

import mlflow
import yaml
from mlflow import MlflowClient

RACINE = Path(__file__).resolve().parent.parent
EXPERIENCE = "sentiment-app"
NOM_MODELE = "sentiment"
ALIAS = "champion"


def promouvoir(min_f1=None, experience=EXPERIENCE, nom=NOM_MODELE):
    """Retourne (code_retour, message). 0 = promu, 1 = refusé ou aucun run."""
    if min_f1 is None:
        with open(RACINE / "params.yaml", encoding="utf-8") as f:
            min_f1 = yaml.safe_load(f)["promote"]["min_f1"]
    exp = mlflow.get_experiment_by_name(experience)
    if exp is None:
        return 1, f"Refusé : expérience « {experience} » introuvable"
    runs = mlflow.search_runs(experiment_ids=[exp.experiment_id],
                              filter_string="attributes.status = 'FINISHED'",
                              order_by=["metrics.f1_macro DESC"], max_results=1)
    if runs.empty:
        return 1, "Refusé : aucun run terminé"
    run_id, f1 = runs.loc[0, "run_id"], float(runs.loc[0, "metrics.f1_macro"])
    if f1 < min_f1:
        return 1, f"Refusé : F1 {f1:.4f} < seuil {min_f1} (run {run_id})"
    version = mlflow.register_model(f"runs:/{run_id}/model", nom)
    MlflowClient().set_registered_model_alias(nom, ALIAS, version.version)
    return 0, f"Promu : version {version.version} (F1 {f1:.4f}, run {run_id})"


def main():
    code, message = promouvoir()
    print(message)
    sys.exit(code)


if __name__ == "__main__":
    main()
