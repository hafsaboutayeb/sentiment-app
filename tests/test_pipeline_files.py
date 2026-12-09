from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parent.parent


def _y(nom):
    return yaml.safe_load((RACINE / nom).read_text(encoding="utf-8"))


def test_etapes_dvc():
    assert list(_y("dvc.yaml")["stages"]) == ["prepare", "train"]


def test_params_dvc_existent_dans_params_yaml():
    params = _y("params.yaml")
    for etape in _y("dvc.yaml")["stages"].values():
        for chemin in etape.get("params", []):
            section, cle = chemin.split(".")
            assert cle in params[section]


def test_scripts_references_existent():
    for etape in _y("dvc.yaml")["stages"].values():
        for dep in etape["deps"]:
            if dep.startswith("src/"):
                assert (RACINE / dep).exists()


def test_mlproject_point_entree():
    ml = _y("MLproject")
    assert "ngram_max" in ml["entry_points"]["train"]["parameters"]
    assert "--ngram-max" in ml["entry_points"]["train"]["command"]


def test_python_env_contient_mlflow():
    assert any(d.startswith("mlflow") for d in _y("python_env.yaml")["dependencies"])
