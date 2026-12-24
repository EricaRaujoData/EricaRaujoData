import pandas as pd
import pytest

import classificar_pacientes as cp


@pytest.fixture(autouse=True)
def metas_padrao(monkeypatch):
    # Os testes nao dependem dos valores que a pessoa colocou no .env.
    padrao = {"HBA1C_MAX": 7.0, "JEJUM_MIN": 80, "JEJUM_MAX": 130, "POS_PRANDIAL_MAX": 180,
              "PES_ALTERADO": 1, "IDADE_IDOSO": 60, "HBA1C_MAX_IDOSO": None}
    for nome, valor in padrao.items():
        monkeypatch.setattr(cp, nome, valor)


def rodar(**valores):
    base = {"idade": 40, "glicemia_jejum": 100, "hba1c": 6.0, "exame_pes": 2}
    return cp.classificar(pd.DataFrame([{**base, **valores}])).iloc[0]


@pytest.mark.parametrize("valores, esperado", [
    ({}, "saudavel"),
    ({"hba1c": 7.0}, "saudavel"),
    ({"hba1c": 7.1}, "alerta"),
    ({"glicemia_jejum": 80}, "saudavel"),
    ({"glicemia_jejum": 130}, "saudavel"),
    ({"glicemia_jejum": 79}, "alerta"),
    ({"glicemia_jejum": 131}, "alerta"),
    ({"exame_pes": 1}, "alerta"),
    ({"glicemia_pos_prandial": 179}, "saudavel"),
    ({"glicemia_pos_prandial": 180}, "alerta"),
    ({"hba1c": 9, "exame_pes": 1}, "critico"),
    ({"hba1c": 9, "exame_pes": 1, "glicemia_jejum": 200}, "critico"),
    ({"hba1c": None}, "incompleto"),
    ({"hba1c": None, "exame_pes": 1}, "alerta"),
    ({"hba1c": 7.8, "meta_hba1c": 8.0}, "saudavel"),
])
def test_classificacao(valores, esperado):
    assert rodar(**valores)["classificacao"] == esperado


def test_meta_idoso(monkeypatch):
    monkeypatch.setattr(cp, "HBA1C_MAX_IDOSO", 8.0)
    assert rodar(idade=70, hba1c=7.8)["classificacao"] == "saudavel"
    assert rodar(idade=40, hba1c=7.8)["classificacao"] == "alerta"


def test_leitura_com_virgula(tmp_path):
    arquivo = tmp_path / "base.xlsx"
    pd.DataFrame({"idade": [40, 50], "glicemia_jejum": [100, 100],
                  "HBA1c": ["7,5", 6], "exame_pes": [2, 2]}).to_excel(arquivo, index=False)
    assert cp.ler_base(arquivo)["hba1c"].tolist() == [7.5, 6.0]
