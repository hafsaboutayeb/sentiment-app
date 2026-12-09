from src.make_demo import generer

LABELS = {"positif", "négatif", "neutre"}


def test_290_avis(jeu):
    assert len(jeu) == 290


def test_labels_autorises(jeu):
    assert set(jeu["label"]) == LABELS


def test_avis_uniques(jeu):
    assert jeu["texte"].is_unique


def test_reproductible(jeu):
    assert generer().equals(jeu)
