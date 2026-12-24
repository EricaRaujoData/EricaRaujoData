# Classificação de pacientes

Lê `dados/base_pacientes.xlsx` e gera `saida/pacientes_classificados.xlsx`.

## Rodar na sua máquina

Pré-requisitos: [Python 3.10 ou mais novo](https://www.python.org/downloads/) e internet na primeira execução.

- **Windows:** clique duas vezes em `rodar.bat`
- **Mac e Linux:** no terminal, dentro da pasta, `bash rodar.sh`

O orquestrador cria o `.env`, as pastas e o ambiente virtual `.venv`, instala as
dependências, testa as regras e classifica a base. Para usar outros dados,
substitua `dados/base_pacientes.xlsx` e rode de novo.

Ao repassar a pasta, não inclua `.venv`: ela só funciona na máquina em que foi criada.

## Variáveis de ambiente

Ficam no `.env`, criado na primeira execução a partir de `env.exemplo`.

| Variável | Padrão | Uso |
|---|---|---|
| `ARQUIVO_ENTRADA` | `dados/base_pacientes.xlsx` | Base de pacientes |
| `ARQUIVO_SAIDA` | `saida/pacientes_classificados.xlsx` | Resultado |
| `HBA1C_MAX` | 7.0 | HbA1c alterada acima deste valor |
| `IDADE_IDOSO` | 60 | Idade a partir da qual vale a meta de idoso |
| `HBA1C_MAX_IDOSO` | vazio | Meta de HbA1c para idosos; vazio usa a geral |
| `JEJUM_MIN`, `JEJUM_MAX` | 80 e 130 | Jejum alterado fora desta faixa |
| `POS_PRANDIAL_MAX` | 180 | Pós-prandial alterada a partir deste valor |
| `PES_ALTERADO` | 1 | Código de exame dos pés alterado |

O `.env` não vai para o GitHub. Para mudar uma regra lá e para novos usuários, edite `env.exemplo`.

## Regras

| Exames alterados | Classificação |
|---|---|
| 2 ou mais | `critico` |
| 1 | `alerta` |
| 0 | `saudavel` |
| 0, com exame faltando | `incompleto` |

Colunas obrigatórias: `idade`, `glicemia_jejum`, `HBA1c`, `exame_pes`.
Opcionais: `glicemia_pos_prandial` e `meta_hba1c` (meta individual, para situações especiais).

## Rodar no GitHub

1. Crie um repositório **privado** (a base tem nome e dados de saúde).
2. Envie todos os arquivos, incluindo a pasta oculta `.github`, para a branch padrão.
3. Em **Actions > Classificar pacientes**, clique em **Run workflow**.
4. Abra a execução e baixe `pacientes-classificados` em **Artifacts** (fica disponível por 7 dias).

Também roda quando a base ou o código muda e em dias úteis às 07:17 (Brasília).
