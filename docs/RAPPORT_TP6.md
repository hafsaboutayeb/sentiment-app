# Rapport de TP6 : conteneuriser l'API et la déployer avec Docker Compose

Binôme : ............................................   Date : ....................

Remplissez ce fichier au fil du TP (contrôles T3 à T12). Les valeurs servent à répondre aux questions de la fin.

## 1. Mesures

| Mesure | Valeur | Contrôle |
|---|---|---|
| Contexte envoyé à Docker, build v1 sans .dockerignore | | T3 |
| Contexte envoyé à Docker, build v1 avec .dockerignore | | T3 |
| Fichier .env visible dans l'image v1 construite sans .dockerignore (oui/non) | | T3 |
| Taille de l'image v1 | | T4 |
| Temps de build v1 à froid (s) | | T4 |
| Temps de build v1 après modification de api/main.py (s) | | T4 |
| Taille de l'image v2 | | T5 |
| Temps de build v2 à froid (s) | | T5 |
| Temps de build v2 après modification de api/main.py (s) | | T5 |
| Temps de build v2 après modification de requirements-api.txt (s) | | T5 |
| Taille de l'image v3 (multi-étapes) | | T7 |

## 2. Test de réception

Collez ici la sortie complète de `python scripts/smoke_test.py` (contrôle T12).

```
```

## 3. Réponses aux questions

1. **Cache (Q1).** Docker réutilise une couche si son instruction, ses fichiers d'entrée et **toutes les couches précédentes** sont identiques ; dès qu'une couche change, toutes les suivantes sont refaites. En v1, `COPY . .` précède `RUN pip install` : modifier un commentaire de `api/main.py` change le contenu de la couche `COPY . .`, donc `pip install` (en aval) est refait (ma mesure : ___ s). En v2, `COPY requirements-api.txt` puis `pip install` viennent **avant** `COPY api ./api` : le fichier de dépendances n'a pas changé, la couche `pip install` reste `CACHED`, seule la dernière couche est refaite (ma mesure : ___ s). Si je modifie `requirements-api.txt` en v2, la couche `COPY requirements-api.txt` change, donc `pip install` et tout ce qui suit sont refaits (ma mesure : ___ s).

2. **Réseau (Q2).** (a) Dans le conteneur, `127.0.0.1` désigne l'interface de boucle **interne au conteneur** : un serveur qui n'écoute que là est injoignable depuis l'hôte, même avec `-p 8000:8000`. Avec `0.0.0.0`, uvicorn écoute sur toutes les interfaces du conteneur, donc la redirection de port fonctionne. Sur mon poste, `127.0.0.1` suffit car le client est sur la même machine. (b) Dans le service `ui`, `localhost` désigne le conteneur de l'interface lui-même, pas celui de l'API. Sur le réseau Compose `backend`, chaque service est joignable par son **nom** (DNS interne) : `http://api:8000`.

3. **Multi-étapes (Q3).** v2 = ___ Mo, v3 = ___ Mo : la v3 n'est pas plus petite (ordre de grandeur attendu : 557 Mo contre 574 Mo). L'essentiel de l'image est la couche de base `python:3.12-slim` (~180 Mo) et surtout la couche `pip install` (~290 Mo : scikit-learn, numpy, scipy, uvicorn...), qui est de toute façon nécessaire à l'exécution ; le venv copié contient les mêmes paquets. Une construction en deux étapes réduit fortement la taille quand l'étape de construction a besoin d'**outils jetables** absents de l'exécution : compilateur et en-têtes (gcc, build-essential) pour compiler des paquets, caches, sources, ou un langage compilé (Go, Java, front-end Node) où seul le binaire ou le dossier `dist` final est recopié.

4. **Modèle (Q4).** Avantages du volume : (i) on change ou réentraîne le modèle (DVC, MLflow) **sans reconstruire l'image** ; (ii) l'image reste petite, générique et réutilisable, et aucun artefact lourd ou sensible n'est écrit dans une couche. Inconvénients : (i) l'image n'est pas autonome : sans le bon fichier monté, l'API plante (et si `./models` n'existe pas, Docker crée un dossier vide sans erreur) ; (ii) risque d'incohérence de version entre le modèle monté et les bibliothèques de l'image (un `.joblib` scikit-learn 1.5.2 ne se recharge pas toujours avec une autre version), et moins de traçabilité. En production, j'embarquerais le modèle dans l'image quand on veut un artefact **immuable et versionné** (image = code + dépendances + modèle, étiquetée par version) déployé tel quel par un orchestrateur sans stockage partagé, ce qui garantit la reproductibilité et facilite le retour arrière.

5. **Hygiène et secrets (Q5).** Sans `.dockerignore`, `COPY . .` copie tout le contexte. Risques observés en T3 : (i) le fichier `.env` (secrets) se retrouve **dans l'image** et reste lisible par quiconque la récupère (`ls -a /app`, `docker run ... cat /app/.env`) ; (ii) `.venv` et `.git` gonflent le contexte (~557 Mo envoyés à chaque build) et l'image (~1,46 Go), ralentissant les builds et cassant le cache. Pour une clé secrète d'un service externe : ne **jamais** l'écrire dans le Dockerfile (`ENV`/`ARG`), l'image ni Git ; la fournir **à l'exécution** par `env_file: .env` (fichier ignoré par Git), `docker run -e`, les `secrets` de Compose, ou les secrets de l'orchestrateur / du CI.

## 4. Difficultés rencontrées

| Symptôme (message exact) | Cause | Correction |
|---|---|---|
| `Fichier attendu models/model.joblib` (énoncé) vs dépôt | Le dépôt contient `models/sentiment.joblib` | `MODEL_PATH=/models/sentiment.joblib` dans le Dockerfile et Compose ; défaut local inchangé dans `api/model.py` |
| | | |

## 5. Extension (facultative)

Image `sentiment-api:autonome` (fichier `Dockerfile.autonome`, partant de `sentiment-api:tp6`, `COPY --chown=appuser:appuser models/sentiment.joblib /models/sentiment.joblib`).

Première tentative : échec `COPY failed: file not found in build context`, car `.dockerignore` exclut `models/` : le fichier n'est même pas envoyé au moteur Docker. Résolution **sans supprimer `models/`** : ajout de l'exception `!models/sentiment.joblib` juste après la ligne `models/` (Docker applique les règles dans l'ordre, la dernière qui correspond l'emporte).

Vérification : `docker run --rm -d -p 8002:8000 --name autonome sentiment-api:autonome` puis `curl.exe http://localhost:8002/health` répond 200 sans `-v` ; `docker run --rm --entrypoint ls sentiment-api:autonome -l /models` montre le fichier propriétaire `appuser`.

## 6. Répartition du travail

| Membre | Contributions |
|---|---|
| | |
| | |
