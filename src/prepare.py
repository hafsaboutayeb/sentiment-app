"""Nettoie, dédoublonne et découpe (stratifié) le jeu d'avis."""
import sys
from pathlib import Path

import pandas as pd
import yaml
from sklearn.model_selection import train_test_split

RACINE = Path(__file__).resolve().parent.parent
SORTIE = RACINE / "data" / "prepared"


def charger_params():
    with open(RACINE / "params.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f)["prepare"]


def nettoyer(df):
    """Supprime les avis vides et les doublons."""
    df = df.dropna(subset=["texte", "label"]).copy()
    df["texte"] = df["texte"].astype(str).str.strip()
    df = df[df["texte"] != ""]
    return df.drop_duplicates(subset="texte").reset_index(drop=True)


def preparer(df, seed=42, test_size=0.25):
    """Retourne (train, test) stratifiés selon le label."""
    df = nettoyer(df)
    train, test = train_test_split(df, test_size=test_size, random_state=seed, stratify=df["label"])
    return train.reset_index(drop=True), test.reset_index(drop=True)


def main(chemin_csv, sortie=SORTIE):
    p = charger_params()
    train, test = preparer(pd.read_csv(chemin_csv), p["seed"], p["test_size"])
    sortie = Path(sortie)
    sortie.mkdir(parents=True, exist_ok=True)
    train.to_csv(sortie / "train.csv", index=False)
    test.to_csv(sortie / "test.csv", index=False)
    print(f"train : {len(train)} avis, test : {len(test)} avis -> data/prepared")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else RACINE / "data" / "demo_reviews.csv")
