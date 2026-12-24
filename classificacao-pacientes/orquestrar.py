"""Prepara a maquina e roda a classificacao de pacientes, do zero, com um comando.

    python orquestrar.py

Etapas: cria o .env e as pastas, cria o ambiente virtual (.venv), instala as
dependencias, testa as regras e classifica a base. Pode ser rodado quantas vezes
quiser: o .env existente e preservado e a instalacao so se repete se mudar.
Usa apenas a biblioteca padrao, porque roda antes de qualquer instalacao.
"""
import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
VENV = RAIZ / ".venv"
PYTHON_VENV = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
REQUISITOS = RAIZ / "requirements.txt"
MARCA = VENV / "requisitos_instalados.txt"


def etapa(n: int, texto: str) -> None:
    print(f"\n[{n}/5] {texto}", flush=True)


def rodar(*args: str, erro: str) -> None:
    if subprocess.run([str(PYTHON_VENV), *args], cwd=RAIZ).returncode != 0:
        sys.exit(f"\nERRO: {erro}")


def criar_arquivos() -> None:
    for pasta in ("dados", "saida"):
        (RAIZ / pasta).mkdir(exist_ok=True)
    env = RAIZ / ".env"
    if env.exists():
        print("  .env ja existe: mantido como esta")
    else:
        shutil.copyfile(RAIZ / "env.exemplo", env)
        print("  .env criado a partir de env.exemplo")


def venv_funciona() -> bool:
    # Um .venv copiado de outra maquina existe, mas nao executa.
    try:
        return subprocess.run(
            [str(PYTHON_VENV), "-m", "pip", "--version"], capture_output=True
        ).returncode == 0
    except OSError:
        return False


def criar_venv() -> None:
    if venv_funciona():
        print("  ambiente virtual ja existe")
        return
    comando = [sys.executable, "-m", "venv", "--clear", str(VENV)]
    if subprocess.run(comando).returncode != 0:
        sys.exit("\nERRO: nao foi possivel criar o ambiente virtual.\n"
                 "No Ubuntu/Debian, rode antes: sudo apt install python3-venv")
    print("  ambiente virtual criado em .venv")


def instalar() -> None:
    versao = hashlib.sha256(REQUISITOS.read_bytes()).hexdigest()
    if MARCA.exists() and MARCA.read_text() == versao:
        print("  dependencias ja instaladas")
        return
    rodar("-m", "pip", "install", "--quiet", "--disable-pip-version-check",
          "-r", str(REQUISITOS),
          erro="falha ao instalar as dependencias. Verifique a internet ou o proxy.")
    MARCA.write_text(versao)
    print("  dependencias instaladas")


def main() -> None:
    if sys.version_info < (3, 10):
        sys.exit("ERRO: e necessario Python 3.10 ou mais novo. "
                 f"Versao encontrada: {sys.version.split()[0]}")

    etapa(1, "Criando pastas e variaveis de ambiente")
    criar_arquivos()
    etapa(2, "Preparando o ambiente virtual")
    criar_venv()
    etapa(3, "Instalando dependencias")
    instalar()
    etapa(4, "Testando as regras")
    rodar("-c", "import classificar_pacientes",
          erro="corrija o arquivo .env e rode de novo.")
    rodar("-m", "pytest", "-q", erro="os testes falharam; a base nao foi processada.")
    etapa(5, "Classificando os pacientes")
    rodar("classificar_pacientes.py", erro="a classificacao nao foi concluida.")
    print("\nConcluido.")


if __name__ == "__main__":
    main()
