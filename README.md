<div align="center">

# BRIDGEUP-SEG

**Ecossistema autônomo de SecOps com triagem inteligente via LLM, validação em PRs e supervisão *Human-in-the-Loop*.**

[![Security Pipeline](https://github.com/thelimacosta/BRIDGEUP-SEG/actions/workflows/security-pipeline.yml/badge.svg)](https://github.com/thelimacosta/BRIDGEUP-SEG/actions/workflows/security-pipeline.yml)
[![Auto Issue & Mention Bot](https://github.com/thelimacosta/BRIDGEUP-SEG/actions/workflows/bridgeup-ai-pr-bot.yml/badge.svg)](https://github.com/thelimacosta/BRIDGEUP-SEG/actions/workflows/bridgeup-ai-pr-bot.yml)
[![GitHub Issues](https://img.shields.io/github/issues/thelimacosta/BRIDGEUP-SEG?color=f85149&label=Issues%20Abertas)](https://github.com/thelimacosta/BRIDGEUP-SEG/issues)
[![GitHub Pull Requests](https://img.shields.io/github/issues-pr/thelimacosta/BRIDGEUP-SEG?color=58a6ff&label=Pull%20Requests)](https://github.com/thelimacosta/BRIDGEUP-SEG/pulls)
[![Powered by Gemini](https://img.shields.io/badge/AI-Gemini%202.5%20Flash-8E75B2?logo=googlegemini&logoColor=white)](https://ai.google.dev/)
[![Docker](https://img.shields.io/badge/Package-bridge__up__api-2496ED?logo=docker&logoColor=white)](https://github.com/thelimacosta/BRIDGEUP-SEG/pkgs/container/bridge_up_api)
[![License: MIT](https://img.shields.io/badge/License-MIT-3fb950.svg)](LICENSE)

<br />

<p>
  <a href="#visão-geral">Visão Geral</a> •
  <a href="#dashboard-2x2">Dashboard</a> •
  <a href="#arquitetura-do-ecossistema">Arquitetura</a> •
  <a href="#pipeline-de-segurança-devsecops">Pipeline</a> •
  <a href="#automação-e-bot-com-ia">Bot & IA</a> •
  <a href="#como-rodar-localmente">Como Rodar</a> •
  <a href="#como-contribuir">Como Contribuir</a>
</p>

</div>

---

## Visão Geral

O **BRIDGEUP-SEG** é um laboratório vivo de segurança ofensiva e defensiva projetado para transformar alertas brutos de scanners em **trabalho rastreável, priorizado e pronto para a comunidade resolver**.

Em vez de deixar vulnerabilidades paradas em logs ou relatórios estáticos, o repositório opera como um pipeline contínuo onde:

1. O **THREAT-LEDGER** centraliza os achados no banco `cyber.db`.
2. O **BridgeUp-Seg Bot** lê o banco, abre **GitHub Issues** sem duplicar e aplica **labels automáticas via Gemini**.
3. Quando alguém comenta ou abre um **Pull Request**, a IA faz a **revisão técnica prévia** e roda uma **validação rápida** antes de marcar `@thelimacosta`.
4. **Nenhum merge é automático**: a decisão final de produção é sempre humana (*Human-in-the-Loop*).

**Por que não duplica alertas?** Se você importar o mesmo arquivo JSON ou rodar a sincronização de novo, o programa reconhece que o evento já existe e ignora a repetição. Assim o total continua fiel.

---

## Dashboard 2x2

O painel gerado por `bridge-up/plot_dashboard.py` consolida os dados reais do `THREAT-LEDGER/data/cyber.db` em uma visualização escura padronizada (`#0d1117`, `#f85149`, `#58a6ff`):

<div align="center">
  <img src="docs/dashboard.png" alt="BRIDGEUP-SEG Dashboard 2x2" width="100%" />
</div>

> *Para gerar ou atualizar o gráfico localmente:* `python bridge-up/plot_dashboard.py`

---

## Arquitetura do Ecossistema

| Componente | Caminho / Pacote | Papel no Fluxo |
| :--- | :--- | :--- |
| **THREAT-LEDGER** | `THREAT-LEDGER/data/cyber.db` | Fonte única de verdade dos alertas e vulnerabilidades |
| **Ingestão** | `bridge-up/ingest_event.py` · `bridge-up/sync_to_db.py` | Recebe alertas (JSON ou manual), coloca na fila e grava no banco sem duplicar |
| **Orquestração** | `bridge-up/auto_triage_issues.py` | Converte achados do banco em rascunhos de Issues |
| **Visualização** | `bridge-up/plot_dashboard.py` | Gera o dashboard 2×2 diretamente do `cyber.db` |
| **Bot & IA (PR/Issues)** | `.github/workflows/bridgeup-ai-pr-bot.yml` | Cria Issues, aplica labels, revisa PRs com Gemini e marca `@thelimacosta` |
| **Pipeline de Segurança** | `.github/workflows/security-pipeline.yml` | SAST (Semgrep), scan de imagem (Trivy), DAST (OWASP ZAP) e publicação da imagem `bridge_up_api` no GHCR |

```text
THREAT-LEDGER (cyber.db)
        │
        ▼
auto_triage_issues.py  ──►  GitHub Issues (labels via Gemini)
                                       │
                                       ▼
                        Contribuidor abre Pull Request
                                       │
                                       ▼
                Validação de Sintaxe + Revisão Técnica (Gemini)
                                       │
                                       ▼
                     Aprovação Manual (@thelimacosta)
```

---

## Pipeline de Segurança (DevSecOps)

Todo `push` e `pull request` na `main` passa por camadas de verificação antes de qualquer imagem ser publicada:

<div align="center">
  <img src="Actions.png" alt="Execução do security-pipeline.yml no GitHub Actions" width="85%" />
</div>

| Etapa | Ferramenta | O que verifica |
| :--- | :--- | :--- |
| **SAST** | Semgrep (`p/default`) | Análise estática do código-fonte |
| **Container Scan** | Trivy | Vulnerabilidades `CRITICAL` e `HIGH` na imagem Docker (o build falha se encontrar) |
| **DAST** | OWASP ZAP Baseline | Varredura dinâmica na API Flask rodando em container; relatórios publicados como artefato |
| **Publish** | GHCR | Publica `ghcr.io/thelimacosta/bridge_up_api:latest` só em `push`, depois que os scans passam |

> A severidade que quebra o build do Trivy pode ser ajustada ao disparar o workflow manualmente (`workflow_dispatch`).

---

## Automação e Bot com IA

O workflow **`BridgeUp-Seg Auto Issue & Mention Bot`** cuida da triagem automática usando a API do **Gemini 2.5 Flash**:

- **Criação não duplicada de Issues:** lê `THREAT-LEDGER/data/cyber.db` e evita abrir issues com títulos já existentes.
- **Etiquetagem automática (Labels):** classifica cada nova issue (ex.: `security`, `critical`, `high`, `docker`, `python`, `github-actions`, `good first issue`).
- **Feedback imediato em Pull Requests:** lê o *diff* do PR, aponta o que está bom, o que precisa ajustar e valida riscos óbvios de segurança.
- **Atendimento em comentários:** responde dúvidas técnicas com base no contexto da issue/PR e notifica `@thelimacosta` para acompanhar.
- **Quando roda:** a cada `push`, toda segunda-feira às 09:00 UTC (agendado), manualmente (`workflow_dispatch`), em Pull Requests e em comentários de issues/PRs.

---

## Stack e Ferramentas

<div align="center">

![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-CI%2FCD-2088FF?style=for-the-badge&logo=githubactions&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-THREAT--LEDGER-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-GHCR-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![Google Gemini](https://img.shields.io/badge/Gemini%20API-LLM%20Triage-8E75B2?style=for-the-badge&logo=googlegemini&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-API%20de%20teste-000000?style=for-the-badge&logo=flask&logoColor=white)
![Semgrep](https://img.shields.io/badge/Semgrep-SAST-1B2B3A?style=for-the-badge)
![Trivy](https://img.shields.io/badge/Trivy-Container%20Scan-1904DA?style=for-the-badge&logo=aquasecurity&logoColor=white)
![OWASP ZAP](https://img.shields.io/badge/OWASP%20ZAP-DAST-00549E?style=for-the-badge&logo=owasp&logoColor=white)

</div>

---

## Como Rodar Localmente

**Pré-requisitos:** Python 3.11+, Git e (opcional) Docker.

```cmd
git clone https://github.com/thelimacosta/BRIDGEUP-SEG.git
cd BRIDGEUP-SEG

python -m venv THREAT-LEDGER\.venv
THREAT-LEDGER\.venv\Scripts\python.exe -m pip install -r THREAT-LEDGER\requirements.txt
```

### Fluxo rápido (PowerShell)

O script abaixo faz a ingestão, a sincronização com o banco e a análise de uma vez:

```powershell
.\bridge-up\run_pipeline.ps1 -Source semgrep -InputJson "reports\semgrep.json" -IncludeCategory
```

Para o laboratório de simulação:

```powershell
.\SecOps-LAB\run_lab.ps1 -Action summary
.\SecOps-LAB\run_lab.ps1 -Action analyze -IncludeCategory
```

### Passo a passo (CMD)

Abra o **Prompt de Comando (`cmd.exe`)** na pasta principal do projeto.

<details>
<summary><b>1. Colocar alertas na fila e salvar no banco</b></summary>

```cmd
:: Importar um arquivo JSON de alertas (ex.: semgrep)
"THREAT-LEDGER\.venv\Scripts\python.exe" "bridge-up\ingest_event.py" --source semgrep --input-json "reports\semgrep.json"

:: Registrar um alerta manual direto pelo CMD
"THREAT-LEDGER\.venv\Scripts\python.exe" "bridge-up\ingest_event.py" --source sim --category anomaly --severity HIGH --title "Teste de fluxo" --details "Detalhe do evento"

:: Passar os alertas da fila para o banco SQLite (sem duplicar)
"THREAT-LEDGER\.venv\Scripts\python.exe" "bridge-up\sync_to_db.py"
```

</details>

<details>
<summary><b>2. Ver o resumo e filtrar o que importa</b></summary>

```cmd
:: Resumo geral (totais por gravidade e origem)
"THREAT-LEDGER\.venv\Scripts\python.exe" "THREAT-LEDGER\query_events.py" --summary

:: Apenas alertas CRITICAL
"THREAT-LEDGER\.venv\Scripts\python.exe" "THREAT-LEDGER\query_events.py" --severity CRITICAL

:: Exportar alertas MEDIUM para CSV
"THREAT-LEDGER\.venv\Scripts\python.exe" "THREAT-LEDGER\query_events.py" --severity MEDIUM --format csv --output "reports\medium_events.csv"

:: Exportar todos os eventos para JSON
"THREAT-LEDGER\.venv\Scripts\python.exe" "THREAT-LEDGER\query_events.py" --format json --output "reports\events_export.json"
```

</details>

<details>
<summary><b>3. Gerar análise e gráficos</b></summary>

```cmd
:: Relatório em texto (sem criar imagens)
"THREAT-LEDGER\.venv\Scripts\python.exe" "THREAT-LEDGER\analyze_events.py" --no-charts

:: Gráficos padrão (gravidade e origem)
"THREAT-LEDGER\.venv\Scripts\python.exe" "THREAT-LEDGER\analyze_events.py"

:: Incluindo o gráfico por categoria
"THREAT-LEDGER\.venv\Scripts\python.exe" "THREAT-LEDGER\analyze_events.py" --by-category

:: Dashboard 2x2
"THREAT-LEDGER\.venv\Scripts\python.exe" "bridge-up\plot_dashboard.py"
```

</details>

> Banco de dados (`.db`), fila (`reports\events_queue.jsonl`), exportações (`.csv`, `.json`) e gráficos (`reports\*.png`) ficam só na sua máquina e são ignorados pelo Git.

### API de teste em Docker

A API Flask (`app/`) é o alvo das varreduras de Trivy e ZAP e já sai com cabeçalhos de segurança configurados.

```bash
# Construir e rodar localmente
docker build -t bridge_up_api ./app
docker run -p 5000:5000 bridge_up_api

# Ou usar a imagem publicada pelo pipeline
docker run -p 5000:5000 ghcr.io/thelimacosta/bridge_up_api:latest
```

Teste: `http://localhost:5000/` e `http://localhost:5000/health`.

---

## Estrutura do Repositório

```text
BRIDGEUP-SEG/
├── .github/workflows/
│   ├── security-pipeline.yml      # SAST + Trivy + ZAP + publicação no GHCR
│   └── bridgeup-ai-pr-bot.yml     # Issues, labels e revisão de PR com Gemini
├── app/                           # API Flask (alvo dos scans) + Dockerfile
├── bridge-up/                     # Ingestão, sincronização, triagem e gráficos
│   ├── ingest_event.py            # Fila local de alertas (sem duplicar)
│   ├── sync_to_db.py              # Fila → banco SQLite
│   ├── auto_triage_issues.py      # Banco → rascunhos de Issues
│   ├── plot_dashboard.py          # Dashboard 2x2
│   └── run_pipeline.ps1           # Atalho: ingestão + sync + análise
├── THREAT-LEDGER/                 # Banco, consultas, análise e notebook
│   ├── data/                      # cyber.db e datasets (CSV)
│   ├── images/                    # Gráficos da análise exploratória
│   ├── notebooks/                 # analise_cyber.ipynb
│   ├── sql/                       # Consultas de análise
│   ├── query_events.py            # Resumo, filtros e exportação
│   └── analyze_events.py          # Maiores riscos + gráficos PNG
├── SecOps-LAB/                    # Laboratório de testes e simulações
└── LICENSE
```

---

## Análise de Dados (THREAT-LEDGER)

Além do fluxo de alertas, o THREAT-LEDGER traz uma análise exploratória de incidentes de segurança em [`notebooks/analise_cyber.ipynb`](THREAT-LEDGER/notebooks/analise_cyber.ipynb), com consultas em [`sql/analysis_queries.sql`](THREAT-LEDGER/sql/analysis_queries.sql).

<table>
  <tr>
    <td align="center"><img src="THREAT-LEDGER/images/evolucao_anual.png" alt="Evolução anual" width="100%" /><br /><sub><b>Evolução anual</b></sub></td>
    <td align="center"><img src="THREAT-LEDGER/images/prejuizo_por_ataque.png" alt="Prejuízo por tipo de ataque" width="100%" /><br /><sub><b>Prejuízo por tipo de ataque</b></sub></td>
  </tr>
  <tr>
    <td align="center"><img src="THREAT-LEDGER/images/vulnerabilidades_por_setor.png" alt="Vulnerabilidades por setor" width="100%" /><br /><sub><b>Vulnerabilidades por setor</b></sub></td>
    <td align="center"><img src="THREAT-LEDGER/images/projecao_2025_2030.png" alt="Projeção 2025-2030" width="100%" /><br /><sub><b>Projeção 2025–2030</b></sub></td>
  </tr>
</table>

---

## Como Contribuir

1. Escolha uma das [Issues abertas](https://github.com/thelimacosta/BRIDGEUP-SEG/issues) (procure pela label `good first issue` se for sua primeira vez).
2. Faça um **fork** do repositório e crie uma branch para a sua correção:
   ```bash
   git checkout -b fix/issue-38
   ```
3. Implemente a correção e abra um **Pull Request** referenciando o número da issue (ex.: `Fixes #38`).
4. Aguarde a **revisão automática do bot** — se precisar ajustar algo, ele vai te guiar no próprio PR.
5. Após a validação final de **`@thelimacosta`**, seu PR será mergeado!

---

## Política de Segurança

- Este repositório adota **revisão humana obrigatória** antes de qualquer merge na `main`.
- Nenhum segredo ou chave de API é armazenado no código — tudo é gerenciado via **GitHub Secrets** (`GEMINI_API_KEY`).

---

## Licença

Distribuído sob a licença **MIT**. Veja o arquivo [`LICENSE`](LICENSE) para mais detalhes.

---

<div align="center">
  Mantido por <a href="https://github.com/thelimacosta">@thelimacosta</a> • Feito para evoluir em comunidade.
</div>
