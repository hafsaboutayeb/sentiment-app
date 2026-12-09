# sentiment-app — TP 5 : MLflow et DVC

Classifieur de sentiment (TF-IDF + régression logistique) rendu traçable :
**Git** (code) · **DVC** (données + pipeline) · **MLflow** (runs + registre).

## Démarrage rapide
```bash
python3 -m venv .venv && source .venv/bin/activate    # Windows : .venv\Scripts\activate
pip install -r requirements.txt
bash scripts/executer_tp5.sh                           # rejoue tout le TP, un commit par étape
```
## Commandes principales
| Action | Commande |
|---|---|
| Base MLflow | `export MLFLOW_TRACKING_URI=sqlite:///mlflow.db` |
| Pipeline | `dvc repro` · `dvc dag` · `dvc metrics show` |
| Expérience | `dvc exp run --set-param train.ngram_max=3` |
| Interface MLflow | `mlflow ui --backend-store-uri "$MLFLOW_TRACKING_URI"` |
| Promotion | `python src/promote.py` (code 0 = promu, 1 = refusé) |
| Prédiction | `python src/predict.py "texte"` ou `--registre` |
| MLflow Projects | `mlflow run . -e train -P ngram_max=3 --experiment-name sentiment-app --env-manager local` |
| Tests | `pytest -q` (30 tests) |

Les données (`data/demo_reviews.csv`) ne sont **pas** dans Git : seul `data/demo_reviews.csv.dvc` l'est.
