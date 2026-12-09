# Rapport TP 5 — MLflow et DVC (sentiment-app)

**Étudiantes :** Hafsa Boutayeb et Aya Soulaimane — EMSI Casablanca, IADATA 4A  · **Dépôt :** https://github.com/hafsaboutayeb/sentiment-app

## 1. Tableau des trois essais
Jeu de démonstration : 290 avis (217 train / 73 test, découpage stratifié, graine 42).

| n-gramme (`ngram_max`) | F1 macro (test) | Identifiant du run MLflow |
|---|---|---|
| 1 | 0,9070 | `fc3a17ca421d4116b05bb90207c19aec` |
| 2 (référence) | 0,9070 | `c53a0e033df54acba973f5967adbc722` |
| 3 | 0,8939 | `7f7749c5b4184b329391a6082364efba` |

*(Les identifiants sont affichés à la fin de `bash scripts/executer_tp5.sh` ou dans `mlflow ui`.)*

## 2. Réponses aux questions
**Pourquoi un vocabulaire plus long ne gagne-t-il pas toujours ?**
Avec `ngram_max = 3`, le vocabulaire explose (beaucoup de bigrammes et trigrammes rares) alors que le jeu d'entraînement ne compte que 217 avis : le modèle a plus de variables que d'exemples et sur-apprend des séquences vues une ou deux fois (*overfitting*), qui ne se retrouvent pas dans le test. Les mots seuls et les bigrammes suffisent ici : n = 1 et n = 2 sont à égalité, et n = 3 recule. Plus de contexte n'aide que si l'on a assez de données pour l'apprendre.

**Quelle différence de rôle entre `dvc.yaml` et `MLproject` ? Pourquoi `MLproject` ne peut-il pas remplacer `dvc.yaml` ?**
`dvc.yaml` décrit un **graphe d'étapes** (prepare → train) avec leurs dépendances, paramètres et sorties, hashés dans `dvc.lock` : DVC sait ce qui a changé et ne rejoue que les étapes impactées. `MLproject` décrit un **point d'entrée** exécutable (commande, paramètres, environnement) pour relancer *un* run MLflow de façon portable. `MLproject` ne connaît ni le graphe, ni les hashs des données, ni le cache : il ne peut donc ni enchaîner `prepare` puis `train`, ni sauter une étape inchangée, ni versionner les données. Ils sont complémentaires.

**Exercice : `ngram_max < 1` refusé.**
Avant correction, `construire_pipeline(0, 2, 42)` ne levait aucune erreur. J'ai ajouté une validation (`ValueError`) dans `src/train.py` et le test `test_ngram_inferieur_a_1_refuse`.

## 3. Sortie de `pytest -q`
```
30 passed, 1 warning
```

## 4. Justification du seuil `min_f1 = 0.80`
Le meilleur modèle obtient 0,907. Un seuil à 0,80 laisse ~10 points de marge : il écarte un modèle réellement dégradé (régression de code, mauvaise donnée) sans bloquer la promotion sur la variation normale due au petit jeu de test (73 avis, un seul avis mal classé pèse ~1 point de F1). Il est volontairement inférieur au score actuel pour éviter les faux refus, et reste à relever quand le jeu de données grandira. Test du refus : avec `min_f1 = 0.95`, `promote.py` affiche « Refusé : F1 0.9070 < seuil 0.95 » et retourne le code 1 (aucun alias posé).

## 5. Observations de reproductibilité
- `dvc repro` sans changement : « Data and pipelines are up to date ».
- `min_df` 2 → 3 : seule l'étape `train` est relancée (F1 0,8934) ; `prepare` est sautée.
- Le CSV n'est pas dans Git : seul `data/demo_reviews.csv.dvc` (hash) l'est ; les données sont dans le remote DVC.
