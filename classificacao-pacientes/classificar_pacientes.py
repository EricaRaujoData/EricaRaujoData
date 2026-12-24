"""Classifica pacientes em critico, alerta ou saudavel pelos exames de diabetes.

Uso:
    python classificar_pacientes.py
    python classificar_pacientes.py --entrada dados/base_pacientes.xlsx --saida saida/resultado.xlsx
"""
import argparse
import os
import sys
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parent

# As variaveis vem do .env. Uma variavel ja definida no sistema prevalece,
# e sem nenhuma das duas valem os padroes abaixo.
load_dotenv(RAIZ / ".env", encoding="utf-8-sig")


def variavel(nome: str, padrao: float | None) -> float | None:
    texto = os.getenv(nome, "").strip().replace(",", ".")
    if not texto:
        return padrao
    try:
        return float(texto)
    except ValueError:
        sys.exit(f"ERRO: a variavel {nome} deve ser um numero. Valor atual: {texto}")


# ---------------------------------------------------------------- Metas
HBA1C_MAX = variavel("HBA1C_MAX", 7.0)                # normal: <= 7,0 %
JEJUM_MIN = variavel("JEJUM_MIN", 80)                 # normal: 80 a 130 mg/dL,
JEJUM_MAX = variavel("JEJUM_MAX", 130)                # inclusive
POS_PRANDIAL_MAX = variavel("POS_PRANDIAL_MAX", 180)  # normal: < 180 mg/dL
PES_ALTERADO = variavel("PES_ALTERADO", 1)            # 1 = alterado

# Meta individualizada de HbA1c para idosos. Vazia = usa a meta geral.
IDADE_IDOSO = variavel("IDADE_IDOSO", 60)
HBA1C_MAX_IDOSO = variavel("HBA1C_MAX_IDOSO", None)

# Situacoes especiais: se a base tiver a coluna "meta_hba1c", o valor
# preenchido na linha do paciente prevalece sobre as metas acima.

OBRIGATORIAS = ["idade", "glicemia_jejum", "hba1c", "exame_pes"]
OPCIONAIS = ["glicemia_pos_prandial", "meta_hba1c"]


def ler_base(caminho: Path) -> pd.DataFrame:
    df = pd.read_excel(caminho)
    df.columns = df.columns.astype(str).str.strip().str.lower()

    faltando = [c for c in OBRIGATORIAS if c not in df.columns]
    if faltando:
        raise ValueError(f"Colunas ausentes na base: {', '.join(faltando)}")

    for col in OBRIGATORIAS + [c for c in OPCIONAIS if c in df.columns]:
        # Aceita numeros digitados como texto com virgula ("7,5").
        # Texto invalido interrompe a execucao em vez de virar vazio.
        if not pd.api.types.is_numeric_dtype(df[col]):
            df[col] = pd.to_numeric(df[col].map(
                lambda v: v.strip().replace(",", ".") if isinstance(v, str) else v
            ))
    return df


def classificar(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    meta = pd.Series(HBA1C_MAX, index=df.index, dtype=float)
    if HBA1C_MAX_IDOSO is not None:
        meta[df["idade"] >= IDADE_IDOSO] = HBA1C_MAX_IDOSO
    if "meta_hba1c" in df.columns:
        meta = df["meta_hba1c"].fillna(meta)

    # nome do exame -> (coluna, True quando alterado)
    regras = {
        "HbA1c": ("hba1c", df["hba1c"] > meta),
        "Glicemia de jejum": (
            "glicemia_jejum",
            (df["glicemia_jejum"] < JEJUM_MIN) | (df["glicemia_jejum"] > JEJUM_MAX),
        ),
        "Exame dos pes": ("exame_pes", df["exame_pes"] == PES_ALTERADO),
    }
    if "glicemia_pos_prandial" in df.columns:
        regras["Glicemia pos-prandial"] = (
            "glicemia_pos_prandial",
            df["glicemia_pos_prandial"] >= POS_PRANDIAL_MAX,
        )

    alterado = pd.DataFrame({nome: r for nome, (_, r) in regras.items()})
    ausente = pd.DataFrame({nome: df[col].isna() for nome, (col, _) in regras.items()})

    def listar(tabela: pd.DataFrame) -> list[str]:
        return [", ".join(tabela.columns[linha]) for linha in tabela.to_numpy(dtype=bool)]

    df["meta_hba1c_aplicada"] = meta
    df["qtd_alterados"] = alterado.sum(axis=1)
    df["exames_alterados"] = listar(alterado)
    df["exames_ausentes"] = listar(ausente)

    df["classificacao"] = "saudavel"
    # Sem alteracao, mas com exame faltando: nao da para afirmar que e saudavel.
    df.loc[ausente.any(axis=1), "classificacao"] = "incompleto"
    df.loc[df["qtd_alterados"] == 1, "classificacao"] = "alerta"
    df.loc[df["qtd_alterados"] > 1, "classificacao"] = "critico"
    return df


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--entrada", type=Path, default=os.getenv("ARQUIVO_ENTRADA") or "dados/base_pacientes.xlsx")
    p.add_argument("--saida", type=Path,
                   default=os.getenv("ARQUIVO_SAIDA") or "saida/pacientes_classificados.xlsx")
    args = p.parse_args()

    # Caminhos relativos partem da pasta do projeto, nao de onde o comando foi dado.
    entrada, saida = RAIZ / args.entrada, RAIZ / args.saida

    if not entrada.exists():
        sys.exit(f"ERRO: base nao encontrada em {entrada}\n"
                 "Coloque o arquivo nesse local ou ajuste ARQUIVO_ENTRADA no .env.")
    try:
        base = ler_base(entrada)
    except ValueError as e:
        sys.exit(f"ERRO ao ler a base: {e}")

    resultado = classificar(base)
    saida.parent.mkdir(parents=True, exist_ok=True)
    try:
        resultado.to_excel(saida, index=False)
    except PermissionError:
        sys.exit(f"ERRO: sem permissao para gravar {saida}\n"
                 "Se o arquivo estiver aberto no Excel, feche e rode de novo.")

    # O log mostra apenas totais, nunca nomes de pacientes.
    ordem = ["critico", "alerta", "saudavel", "incompleto"]
    totais = resultado["classificacao"].value_counts().reindex(ordem, fill_value=0)
    print(totais.to_string())
    print(f"Arquivo gerado: {saida}")

    resumo = os.getenv("GITHUB_STEP_SUMMARY")
    if resumo:
        with open(resumo, "a", encoding="utf-8") as f:
            f.write("## Classificacao de pacientes\n\n| Classe | Pacientes |\n|---|---|\n")
            f.writelines(f"| {classe} | {n} |\n" for classe, n in totais.items())


if __name__ == "__main__":
    main()
