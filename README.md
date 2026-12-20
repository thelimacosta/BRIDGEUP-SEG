<div align="center">

# BRIDGEUP-SEG

**Ecossistema autônomo de SecOps com triagem inteligente via LLM, validação em PRs e supervisão *Human-in-the-Loop*.**

[![Security Pipeline](https://github.com/thelimacosta/BRIDGEUP-SEG/actions/workflows/security-pipeline.yml/badge.svg)](https://github.com/thelimacosta/BRIDGEUP-SEG/actions/workflows/security-pipeline.yml)
[![Auto Issue & Mention Bot](https://github.com/thelimacosta/BRIDGEUP-SEG/actions/workflows/bridgeup-ai-pr-bot.yml/badge.svg)](https://github.com/thelimacosta/BRIDGEUP-SEG/actions/workflows/bridgeup-ai-pr-bot.yml)
[![CI Quality, Secret Scan & SBOM](https://github.com/thelimacosta/BRIDGEUP-SEG/actions/workflows/ci-quality-and-secrets.yml/badge.svg)](https://github.com/thelimacosta/BRIDGEUP-SEG/actions/workflows/ci-quality-and-secrets.yml)
[![Lint & Format (Ruff)](https://github.com/thelimacosta/BRIDGEUP-SEG/actions/workflows/lint.yml/badge.svg)](https://github.com/thelimacosta/BRIDGEUP-SEG/actions/workflows/lint.yml)
[![Dependency Review](https://github.com/thelimacosta/BRIDGEUP-SEG/actions/workflows/dependency-review.yml/badge.svg)](https://github.com/thelimacosta/BRIDGEUP-SEG/actions/workflows/dependency-review.yml)
[![Workflow Audit (zizmor)](https://github.com/thelimacosta/BRIDGEUP-SEG/actions/workflows/zizmor.yml/badge.svg)](https://github.com/thelimacosta/BRIDGEUP-SEG/actions/workflows/zizmor.yml)
[![pip-audit](https://github.com/thelimacosta/BRIDGEUP-SEG/actions/workflows/pip-audit.yml/badge.svg)](https://github.com/thelimacosta/BRIDGEUP-SEG/actions/workflows/pip-audit.yml)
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
  <a href="#governança-e-proteções-ativas">Governança</a> •
  <a href="#hardening-do-código">Hardening</a> •
  <a href="#automação-e-bot-com-ia">Bot & IA</a> •
  <a href="#módulos-devsecops-avançados">Módulos Avançados</a> •
  <a href="#integração-com-agentes-de-ia">Agentes de IA</a> •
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
3. Quando alguém comenta ou abre um **Pull Request**, a IA faz a **revisão técnica prévia**, sugere a correção em formato **dry-run diff** e roda uma **validação rápida** antes de marcar `@thelimacosta`.
4. O **baseline de regressão** destaca apenas achados novos e a **priorização P1–P4** mostra o que resolver primeiro.
5. **Nenhum merge ou correção é automático**: a decisão final de produção é sempre humana (*Human-in-the-Loop*).

O próprio repositório segue a postura que prega: a `main` é protegida por *rulesets*, todos os checks da esteira passam antes do merge (16/16), as dependências são monitoradas contra *supply chain* e os achados bloqueantes do Semgrep foram zerados.

**Por que não duplica alertas?** Se você importar o mesmo arquivo JSON ou rodar a sincronização de novo, o programa reconhece que o evento já existe e ignora a repetição. Assim o total continua fiel.

---

## Dashboard 2x2

O painel gerado por `bridge-up/plot_dashboard.py` consolida os dados reais do `THREAT-LEDGER/data/cyber.db` em uma visualização escura padronizada (`#0d1117`, `#f85149`, `#58a6ff`):

<div align="center">
  <img src="docs/dashboard.png" alt="BRIDGEUP-SEG Dashboard 2x2" width="100%" />
</div>

> A imagem é atualizada automaticamente pelo workflow `update-dashboard.yml` sempre que o `cyber.db` ou o `plot_dashboard.py` mudam na `main`. *Para gerar localmente:* `python bridge-up/plot_dashboard.py`

---

## Arquitetura do Ecossistema

| Componente | Caminho / Pacote | Papel no Fluxo |
| :--- | :--- | :--- |
| **THREAT-LEDGER** | `THREAT-LEDGER/data/cyber.db` | Fonte única de verdade dos alertas e vulnerabilidades |
| **Ingestão** | `bridge-up/ingest_event.py` · `bridge-up/sync_to_db.py` | Recebe alertas (JSON ou manual), coloca na fila e grava no banco sem duplicar |
| **Orquestração** | `bridge-up/auto_triage_issues.py` | Converte achados do banco em rascunhos de Issues |
| **Visualização** | `bridge-up/plot_dashboard.py` | Gera o dashboard 2×2 diretamente do `cyber.db` |
| **Baseline de Regressão** | `THREAT-LEDGER/baseline_check.py` | Compara o `cyber.db` com o baseline aprovado e destaca só os achados novos |
| **Priorização** | `THREAT-LEDGER/priority_score.py` | Classifica os eventos de `P1` a `P4` com score composto |
| **Agentes de IA** | `skills/bridgeup-seg/SKILL.md` · `THREAT-LEDGER/mcp_server.py` | Skill e servidor MCP para Claude Code, Cursor e outros agentes consultarem o `cyber.db` |
| **Bot & IA (PR/Issues)** | `.github/workflows/bridgeup-ai-pr-bot.yml` | Cria Issues, aplica labels, revisa PRs com Gemini e marca `@thelimacosta` |
| **Pipeline de Segurança** | `.github/workflows/security-pipeline.yml` | SAST (Semgrep), scan de imagem (Trivy), DAST (OWASP ZAP) e publicação da imagem `bridge_up_api` no GHCR |
| **Qualidade e Supply Chain** | `ci-quality-and-secrets.yml` · `lint.yml` · `dependency-review.yml` · `pip-audit.yml` · `zizmor.yml` | Testes, secret scanning, SBOM, lint, revisão de dependências e auditoria dos workflows |
| **Transparência** | `BENCHMARK.md` | Composição real da base, cobertura das ferramentas e limitações conhecidas |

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
                 + Sugestão de Correção (dry-run diff)
                                       │
                                       ▼
                     Aprovação Manual (@thelimacosta)
```

---

## Pipeline de Segurança (DevSecOps)

Todo `push` e `pull request` na `main` passa por camadas de verificação antes do merge e antes de qualquer imagem ser publicada. Hoje a esteira roda **16 checks, todos verdes**.

<div align="center">
  <img src="Actions.png" alt="Execução do security-pipeline.yml no GitHub Actions" width="85%" />
</div>

### `security-pipeline.yml`

| Etapa | Ferramenta | O que verifica |
| :--- | :--- | :--- |
| **SAST** | Semgrep (imagem oficial `semgrep/semgrep` em container Docker) | Análise estática com `--config p/default --error`: qualquer achado bloqueante quebra o build |
| **Container Scan** | Trivy | Vulnerabilidades `CRITICAL` e `HIGH` na imagem Docker (o build falha se encontrar) |
| **DAST** | OWASP ZAP Baseline | Varredura dinâmica na API Flask rodando em container; relatórios publicados como artefato |
| **Publish** | GHCR | Publica `ghcr.io/thelimacosta/bridge_up_api:latest` só em `push`, depois que os scans passam |

> A severidade que quebra o build do Trivy pode ser ajustada ao disparar o workflow manualmente (`workflow_dispatch`).

### Demais workflows

| Workflow | Check | O que faz |
| :--- | :--- | :--- |
| `ci-quality-and-secrets.yml` | **pytest** | Roda os testes automatizados (`tests/`) |
| | **Gitleaks** | Procura segredos expostos em todo o histórico do repositório |
| | **SBOM (CycloneDX)** | Gera a lista de componentes do repositório com o Trivy |
| `lint.yml` | **Ruff** | `ruff check` e `ruff format --check` sem erros |
| `dependency-review.yml` | **Dependency Review** | Em PRs, bloqueia dependências novas com vulnerabilidades conhecidas |
| `pip-audit.yml` | **pip-audit** | Audita as dependências Python do `THREAT-LEDGER` |
| `zizmor.yml` | **zizmor** | Audita os próprios workflows do GitHub Actions contra más práticas |
| `update-dashboard.yml` | Dashboard | Regenera `docs/dashboard.png` quando o banco ou o script mudam |
| `labeler.yml` · `release-drafter.yml` | Organização | Labels automáticas em PRs e rascunho de releases |

---

## Governança e Proteções Ativas

- **Branch `main` protegida (GitHub Rulesets):** push direto bloqueado. Todo código entra por Pull Request e só faz merge com todos os *status checks* obrigatórios aprovados.
- **Dependency graph + Dependency Review:** o grafo de dependências está ativo e alimenta a revisão automática de dependências em cada PR.
- **Dependabot** (`.github/dependabot.yml`): atualiza `github-actions` (`/`) e `pip` (`/THREAT-LEDGER`) toda semana, com `cooldown` de **7 dias** (`default-days: 7`). Pacotes recém-publicados só são propostos depois de uma semana, o que reduz o risco de ataques de *supply chain*.
- **Actions endurecidas:** todas as actions são fixadas por **SHA de commit** e os workflows usam `persist-credentials: false` no checkout, para não deixar o token do Git disponível nos passos seguintes.
- **Responsáveis e políticas:** `CODEOWNERS`, template de PR e de issue, [`SECURITY.md`](SECURITY.md), [`CONTRIBUTING.md`](CONTRIBUTING.md) e [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md).
- **Pre-commit local:** `.pre-commit-config.yaml` com Ruff, Gitleaks e detecção de chaves privadas, para barrar problemas antes do commit.

---

## Hardening do Código

Os **22 achados bloqueantes** do Semgrep foram zerados, e a pipeline hoje falha se algum voltar.

| Área | O que foi feito |
| :--- | :--- |
| **SQL Injection** (19 achados) | Removidas as `f-string` em `conn.execute(...)` e trocadas por queries estáticas ou parametrizadas em `baseline_check.py`, `mcp_server.py`, `priority_score.py`, `auto_triage_issues.py` e `plot_dashboard.py` |
| **Container** (`app/Dockerfile`) | Usuário e grupo sem privilégios (`appuser` / `appgroup`), `COPY --chown=appuser:appgroup` e `USER appuser`: o processo não roda como root |
| **Flask** (`app/app.py`) | Sem bind fixo em `0.0.0.0`: `HOST` (padrão `127.0.0.1`) e `PORT` (padrão `5000`) vêm de variáveis de ambiente |
| **Cabeçalhos HTTP** | `X-Content-Type-Options`, `Content-Security-Policy`, `Permissions-Policy`, `Cross-Origin-Resource-Policy` e remoção do header `Server` |

---

## Automação e Bot com IA

O workflow **`BridgeUp-Seg Auto Issue & Mention Bot`** cuida da triagem automática usando a API do **Gemini 2.5 Flash**:

- **Criação não duplicada de Issues:** lê `THREAT-LEDGER/data/cyber.db` e evita abrir issues com títulos já existentes. A consulta usa `state: 'all'`, então alertas já encerrados não são reabertos.
- **Etiquetagem automática (Labels):** classifica cada nova issue (ex.: `security`, `critical`, `high`, `docker`, `python`, `github-actions`, `good first issue`).
- **Feedback imediato em Pull Requests:** lê o *diff* do PR, aponta o que está bom, o que precisa ajustar e valida riscos óbvios de segurança. O job `ai-pr-review-and-scan` inclui a **Sugestão de Correção (dry-run diff)**: um bloco `diff` com a linha removida (`-`) e a adicionada (`+`), só como sugestão. Nada é aplicado automaticamente.
- **Resultados do Trivy na aba Security:** o workflow envia o scan em formato **SARIF** para o *Code Scanning* do GitHub, e os achados ficam em *Security → Code scanning*.
- **Atendimento em comentários:** responde dúvidas técnicas com base no contexto da issue/PR e notifica `@thelimacosta` para acompanhar.
- **Configuração em forks:** para o bot funcionar no seu fork, crie o secret `GEMINI_API_KEY` em *Settings → Secrets and variables → Actions*.
- **Quando roda:** a cada `push`, toda segunda-feira às 09:00 UTC (agendado), manualmente (`workflow_dispatch`), em Pull Requests e em comentários de issues/PRs.

---

## Módulos DevSecOps Avançados

Camadas extras sobre o `cyber.db` para separar o que é novo do que já era conhecido, priorizar o que importa e documentar os limites dos dados.

### Baseline de Regressão

O `THREAT-LEDGER/baseline_check.py` compara o estado atual do `cyber.db` com o **baseline aprovado** e destaca **apenas os achados novos**. O baseline só muda de forma explícita, com `--write`, depois de uma triagem humana (*Human-in-the-Loop*).

```powershell
# Mostrar somente achados novos em relação ao baseline
& "THREAT-LEDGER\.venv\Scripts\python.exe" "THREAT-LEDGER\baseline_check.py"

# Aprovar o estado atual como novo baseline (decisão humana)
& "THREAT-LEDGER\.venv\Scripts\python.exe" "THREAT-LEDGER\baseline_check.py" --write
```

### Priorização Composta P1–P4

O `THREAT-LEDGER/priority_score.py` classifica cada evento em **`P1`** (resolver primeiro) até **`P4`** com um score composto. Eventos de simulação (`source=sim`) são penalizados, para que um teste de laboratório não tome o lugar de um achado real de scanner.

```powershell
& "THREAT-LEDGER\.venv\Scripts\python.exe" "THREAT-LEDGER\priority_score.py"
```

### Métricas e Transparência

O [`BENCHMARK.md`](BENCHMARK.md) documenta a composição real da tabela `secops_events` do `cyber.db`, a cobertura de cada ferramenta e as limitações conhecidas.

| Recorte | Distribuição |
| :--- | :--- |
| **Total** | 10 eventos: 9 reais de scanners e 1 simulação controlada |
| **Por gravidade** | `CRITICAL`: 1 · `HIGH`: 4 · `MEDIUM`: 5 |
| **Por origem** | `semgrep`: 4 · `zap`: 4 · `trivy`: 1 · `sim`: 1 |

> A base é pequena e serve para validar o fluxo de ponta a ponta, não como amostra estatística. Os detalhes estão no `BENCHMARK.md`.

---

## Integração com Agentes de IA

O repositório pode ser operado por agentes como **Claude Code** e **Cursor**, com as mesmas regras de governança do bot.

- **Skill** (`skills/bridgeup-seg/SKILL.md`): instruções e comandos para o agente consultar o `cyber.db` e priorizar alertas. Ela proíbe aplicar correções sem confirmação humana e exige que sugestões venham como bloco `diff` (dry-run).
- **Servidor MCP** (`THREAT-LEDGER/mcp_server.py`): servidor *zero-dependência* via `stdio` (JSON-RPC) que expõe o `cyber.db` com duas ferramentas:

| Ferramenta | O que retorna |
| :--- | :--- |
| `query_events` | Lista os eventos de segurança registrados no `cyber.db` |
| `get_summary` | Resumo agregado: total, por gravidade e por origem |

Teste rápido no PowerShell:

```powershell
'{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"get_summary","arguments":{}}}' | & "THREAT-LEDGER\.venv\Scripts\python.exe" "THREAT-LEDGER\mcp_server.py"
```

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
![SARIF](https://img.shields.io/badge/SARIF-Code%20Scanning-24292F?style=for-the-badge&logo=github&logoColor=white)
![MCP](https://img.shields.io/badge/MCP-Agentes%20de%20IA-D97757?style=for-the-badge)
![Ruff](https://img.shields.io/badge/Ruff-Lint%20%26%20Format-D7FF64?style=for-the-badge&logo=ruff&logoColor=black)
![Gitleaks](https://img.shields.io/badge/Gitleaks-Secret%20Scan-0F172A?style=for-the-badge)
![Dependabot](https://img.shields.io/badge/Dependabot-Supply%20Chain-025E8C?style=for-the-badge&logo=dependabot&logoColor=white)
![pytest](https://img.shields.io/badge/pytest-Testes-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)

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

> A fila (`reports\events_queue.jsonl`), as exportações (`.csv`, `.json`) e os gráficos locais (`reports\*.png`) ficam na sua máquina e são ignorados pelo Git. Já o `THREAT-LEDGER/data/cyber.db` é versionado para alimentar o bot automático de triagem.

### Baseline, prioridade e MCP (PowerShell)

```powershell
# Resumo geral do cyber.db
& "THREAT-LEDGER\.venv\Scripts\python.exe" "THREAT-LEDGER\query_events.py" --summary

# Achados novos em relação ao baseline
& "THREAT-LEDGER\.venv\Scripts\python.exe" "THREAT-LEDGER\baseline_check.py"

# Atualizar o baseline após triagem aprovada (Human-in-the-Loop)
& "THREAT-LEDGER\.venv\Scripts\python.exe" "THREAT-LEDGER\baseline_check.py" --write

# Prioridade composta P1–P4
& "THREAT-LEDGER\.venv\Scripts\python.exe" "THREAT-LEDGER\priority_score.py"
```

### Testes e qualidade (PowerShell)

```powershell
# Testes automatizados
& "THREAT-LEDGER\.venv\Scripts\python.exe" -m pytest -q

# Lint e formatação (os mesmos checks da pipeline)
& "THREAT-LEDGER\.venv\Scripts\python.exe" -m pip install ruff
& "THREAT-LEDGER\.venv\Scripts\python.exe" -m ruff check .
& "THREAT-LEDGER\.venv\Scripts\python.exe" -m ruff format --check .

# Hooks locais antes de cada commit (opcional)
pip install pre-commit
pre-commit install
```

### API de teste em Docker

A API Flask (`app/`) é o alvo das varreduras de Trivy e ZAP. Ela roda com usuário sem privilégios, já sai com cabeçalhos de segurança e escuta em `127.0.0.1` por padrão. Dentro de um container, defina `HOST=0.0.0.0` para a porta ficar acessível pelo host; `PORT` também é configurável.

```bash
# Construir e rodar localmente
docker build -t bridge_up_api ./app
docker run -p 5000:5000 -e HOST=0.0.0.0 bridge_up_api

# Ou usar a imagem publicada pelo pipeline
docker run -p 5000:5000 -e HOST=0.0.0.0 ghcr.io/thelimacosta/bridge_up_api:latest
```

Teste: `http://localhost:5000/` e `http://localhost:5000/health`.

---

## Estrutura do Repositório

```text
BRIDGEUP-SEG/
├── .github/
│   ├── workflows/
│   │   ├── security-pipeline.yml      # SAST + Trivy + ZAP + publicação no GHCR
│   │   ├── bridgeup-ai-pr-bot.yml     # Issues, labels, SARIF e revisão de PR com Gemini
│   │   ├── ci-quality-and-secrets.yml # pytest + Gitleaks + SBOM
│   │   ├── lint.yml                   # Ruff (lint + format)
│   │   ├── dependency-review.yml      # Revisão de dependências em PRs
│   │   ├── pip-audit.yml              # Auditoria de dependências Python
│   │   ├── zizmor.yml                 # Auditoria dos workflows
│   │   ├── update-dashboard.yml       # Atualiza docs/dashboard.png
│   │   ├── labeler.yml                # Labels automáticas em PRs
│   │   └── release-drafter.yml        # Rascunho de releases
│   ├── ISSUE_TEMPLATE/                # Template de issue SecOps
│   ├── CODEOWNERS · dependabot.yml · labeler.yml · release-drafter.yml
│   └── pull_request_template.md
├── app/                           # API Flask (alvo dos scans) + Dockerfile não-root
├── bridge-up/                     # Ingestão, sincronização, triagem e gráficos
│   ├── ingest_event.py            # Fila local de alertas (sem duplicar)
│   ├── sync_to_db.py              # Fila → banco SQLite
│   ├── auto_triage_issues.py      # Banco → rascunhos de Issues
│   ├── plot_dashboard.py          # Dashboard 2x2
│   └── run_pipeline.ps1           # Atalho: ingestão + sync + análise
├── THREAT-LEDGER/                 # Banco, consultas, análise e notebook
│   ├── data/                      # cyber.db e datasets (CSV)
│   ├── images/                    # Gráficos da análise
│   ├── notebooks/                 # analise_cyber.ipynb
│   ├── sql/                       # Consultas de análise
│   ├── query_events.py            # Resumo, filtros e exportação
│   ├── analyze_events.py          # Maiores riscos + gráficos PNG
│   ├── baseline_check.py          # Regressão: só achados novos vs. baseline
│   ├── baseline.json              # Baseline aprovado
│   ├── priority_score.py          # Prioridade composta P1–P4
│   └── mcp_server.py              # Servidor MCP (stdio) para agentes de IA
├── skills/bridgeup-seg/
│   └── SKILL.md                   # Skill para Claude Code, Cursor etc.
├── tests/                         # Testes automatizados (pytest)
├── docs/dashboard.png             # Dashboard 2x2 (gerado automaticamente)
├── SecOps-LAB/                    # Laboratório de testes e simulações
├── BENCHMARK.md                   # Composição da base, cobertura e limitações
├── SECURITY.md · CONTRIBUTING.md · CODE_OF_CONDUCT.md · CHANGELOG.md
├── pyproject.toml · .pre-commit-config.yaml · .editorconfig
└── LICENSE
```

---

## Como Contribuir

1. Escolha uma das [Issues abertas](https://github.com/thelimacosta/BRIDGEUP-SEG/issues) (procure pela label `good first issue` se for sua primeira vez).
2. Faça um **fork** do repositório e crie uma branch para a sua correção:
   ```bash
   git checkout -b fix/issue-38
   ```
3. Rode os testes e o lint localmente (veja [Testes e qualidade](#testes-e-qualidade-powershell)) e abra um **Pull Request** referenciando o número da issue (ex.: `Fixes #38`). Como a `main` é protegida, não existe push direto: tudo passa por PR.
4. Aguarde os **checks da pipeline** e a **revisão automática do bot**: se precisar ajustar algo, ele sugere a correção em *dry-run diff* no próprio PR.
5. Após a validação final de **`@thelimacosta`**, seu PR será mergeado!

Mais detalhes em [`CONTRIBUTING.md`](CONTRIBUTING.md).

---

## Política de Segurança

- Este repositório adota **revisão humana obrigatória** antes de qualquer merge na `main`, que é protegida por *rulesets*: sem push direto e com todos os status checks obrigatórios.
- Para reportar uma vulnerabilidade, siga o [`SECURITY.md`](SECURITY.md): não abra issue pública com detalhes exploráveis.
- O **baseline** só é atualizado de forma explícita (`--write`) e as correções sugeridas pela IA são sempre **dry-run diff**: nada é aplicado automaticamente.
- Os resultados do Trivy vão para a aba **Security** do GitHub em formato SARIF.
- Dependências são vigiadas por Dependabot (com *cooldown* de 7 dias), Dependency Review e pip-audit; segredos, por Gitleaks.
- Nenhum segredo ou chave de API é armazenado no código — tudo é gerenciado via **GitHub Secrets** (`GEMINI_API_KEY`).

---

## Licença

Distribuído sob a licença **MIT**. Veja o arquivo [`LICENSE`](LICENSE) para mais detalhes.

---

<div align="center">
  Mantido por <a href="https://github.com/thelimacosta">@thelimacosta</a> • Feito para evoluir em comunidade.
</div>
