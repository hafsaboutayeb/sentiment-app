#!/usr/bin/env bash
# Rejoue tout le TP5 avec un commit par étape. À lancer depuis la racine du projet.
# Usage : bash scripts/executer_tp5.sh [URL_GITHUB]   (si URL donnée : ajoute origin et pousse)
set -euo pipefail
export MLFLOW_TRACKING_URI=sqlite:///mlflow.db
URL="${1:-}"

[ -d .git ] || git init -b main
git add . && git commit -m "Projet initial" || true
[ -d .dvc ] || dvc init
git add .dvc .dvcignore && git commit -m "Initialisation de DVC" || true

python src/make_demo.py
dvc add data/demo_reviews.csv
git add data/demo_reviews.csv.dvc data/.gitignore && git commit -m "Données versionnées avec DVC" || true

mkdir -p /tmp/dvc-remote
dvc remote add -f -d monstockage /tmp/dvc-remote
git add .dvc/config && git commit -m "Stockage distant DVC" || true
dvc push

dvc repro
for n in 1 3; do dvc exp run --set-param train.ngram_max=$n; git checkout params.yaml; done
dvc repro --force train            # référence ngram_max = 2

python src/promote.py
python src/predict.py "Le film est excellent, je recommande." "Le service est décevant."
python src/predict.py --registre "Le film est excellent, je recommande."

python -m pytest -q | tee pytest_sortie.txt
git add -A && git commit -m "Pipeline DVC, tests et rapport" || true

if [ -n "$URL" ]; then
  git remote remove origin 2>/dev/null || true
  git remote add origin "$URL"
  git push -u origin main
fi
python - <<'PY'
import mlflow
e = mlflow.get_experiment_by_name("sentiment-app")
r = mlflow.search_runs(experiment_ids=[e.experiment_id], order_by=["start_time ASC"])
print("\nTableau des essais (à copier dans RAPPORT.md) :")
print(r[["run_id", "params.ngram_range", "metrics.f1_macro"]].to_string(index=False))
PY
