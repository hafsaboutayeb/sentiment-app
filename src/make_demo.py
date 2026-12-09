"""Génère le jeu de données de démonstration (290 avis en français, reproductible)."""
import random
from pathlib import Path

import pandas as pd

SEED = 42
N_POSITIF, N_NEGATIF, N_NEUTRE = 85, 85, 120  # total : 290
SORTIE = Path(__file__).resolve().parent.parent / "data" / "demo_reviews.csv"

SUJETS = ["Le film", "Le service", "Le produit", "La livraison", "Le restaurant",
          "L'application", "L'hôtel", "Le livre", "Le support client", "La qualité"]
ELOGES = ["est excellent", "est vraiment super", "est remarquable", "m'a enchanté",
          "est parfait, je recommande", "dépasse mes attentes", "est très réussi",
          "est top, bravo", "est agréable et efficace", "est une belle surprise"]
CRITIQUES = ["est décevant", "est vraiment mauvais", "est nul, à éviter", "m'a déçu",
             "est lent et peu fiable", "est en dessous de mes attentes", "est un échec total",
             "est catastrophique", "est désagréable et cher", "est une mauvaise surprise"]
FINS_POS = ["Je reviendrai.", "Merci !", "Franchement, bravo.", "", "Je le conseille.", "Très satisfait."]
FINS_NEG = ["Je ne reviendrai pas.", "Dommage.", "Très déçu.", "", "Je ne le conseille pas.", "Perte de temps."]
NEUTRES = ["est correct", "est moyen", "est passable", "est ni bon ni mauvais", "est dans la moyenne",
           "est acceptable", "est banal", "est sans surprise"]
LIENS = ["mais", "cependant", "même si", "toutefois"]


def generer(n_pos=N_POSITIF, n_neg=N_NEGATIF, n_neu=N_NEUTRE, seed=SEED):
    """Retourne un DataFrame (texte, label) d'avis uniques. Les avis mixtes sont « neutre »."""
    rng = random.Random(seed)
    vus, lignes = set(), []

    def ajouter(texte, label):
        texte = " ".join(texte.split())
        if texte in vus:
            return False
        vus.add(texte)
        lignes.append((texte, label))
        return True

    def produire(n, label, fabrique):
        compte = 0
        while compte < n:
            compte += ajouter(fabrique(), label)

    produire(n_pos, "positif", lambda: f"{rng.choice(SUJETS)} {rng.choice(ELOGES)}. {rng.choice(FINS_POS)}")
    produire(n_neg, "négatif", lambda: f"{rng.choice(SUJETS)} {rng.choice(CRITIQUES)}. {rng.choice(FINS_NEG)}")
    n_simples = n_neu // 3
    produire(n_simples, "neutre", lambda: f"{rng.choice(SUJETS)} {rng.choice(NEUTRES)}. {rng.choice(FINS_POS + FINS_NEG)}")
    produire(n_neu - n_simples, "neutre", lambda: (
        f"{rng.choice(SUJETS)} {rng.choice(ELOGES)}, {rng.choice(LIENS)} "
        f"{rng.choice(SUJETS).lower()} {rng.choice(CRITIQUES)}."))
    rng.shuffle(lignes)
    return pd.DataFrame(lignes, columns=["texte", "label"])


def main():
    SORTIE.parent.mkdir(parents=True, exist_ok=True)
    df = generer()
    df.to_csv(SORTIE, index=False)
    print(f"{len(df)} avis écrits dans {SORTIE}")


if __name__ == "__main__":
    main()
