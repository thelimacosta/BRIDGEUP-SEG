# BRIDGEUP-SEG

Pipeline de ingestao, deduplicacao, consolidacao SQLite e analise de eventos de seguranca integrado entre **SecOps-LAB** (`SecOps-LAB\`) -> **BRIDGEUP** (`bridge-up\`) -> **THREAT-LEDGER** (`THREAT-LEDGER\`)

## Arquitetura e componentes

* **`bridge-up\ingest_event.py`**: normaliza e enfileira eventos manuais ou importados de arquivos JSON (`--input-json`) em `reports\events_queue.jsonl`, ignorando duplicatas na fila.
* **`bridge-up\sync_to_db.py`**: sincroniza `reports\events_queue.jsonl` com a tabela `secops_events` em `THREAT-LEDGER\data\cyber.db` de forma idempotente (evitando insercoes duplicadas).
* **`bridge-up\run_pipeline.ps1`**: orquestra o fluxo completo usando o interpretador Python em `THREAT-LEDGER\.venv\Scripts\python.exe` e a chave opcional `-IncludeCategory`.
* **`THREAT-LEDGER\query_events.py`**: consulta eventos filtrados (`--source`, `--severity`, `--category`, `--keyword`, `--limit`), exibe resumo (`--summary`) e exporta em `text`, `csv` ou `json` (`--format`, `--output`).
* **`THREAT-LEDGER\analyze_events.py`**: gera relatorios tabulares (severidade, origem, categoria e achados `CRITICAL`/`HIGH`) e graficos PNG em `reports\` (`events_by_severity.png`, `events_by_source.png` e, com `--by-category`, `events_by_category.png`).
* **`SecOps-LAB\`**: modulo de laboratorio e simulacao independente (com `README.md` e `run_lab.ps1`) adaptado ao pipeline atual, reaproveitando `bridge-up\` e `THREAT-LEDGER\` sem duplicar artefatos locais.

## Importacao JSON e deduplicacao

O pipeline e projetado para ser **idempotente**: reexecutar o mesmo arquivo JSON ou a mesma fila nao duplica registros na fila (`reports\events_queue.jsonl`) nem na tabela `secops_events` (`THREAT-LEDGER\data\cyber.db`).

* **Fila (`reports\events_queue.jsonl`)**: novos eventos validos sao anexados apenas quando ainda nao constam na fila; eventos ja presentes sao contabilizados como duplicados ignorados.
* **Banco SQLite (`THREAT-LEDGER\data\cyber.db`)**: a sincronizacao verifica duplicidade antes de inserir na tabela `secops_events`, preservando o total real de eventos e registrando quantos itens foram inseridos ou ignorados.

## Como executar o pipeline (`run_pipeline.ps1`)

Execute os comandos a partir da raiz do repositorio (`SecOps-LAB`) no PowerShell:

```powershell
# Importar JSON de scanner e rodar analise + graficos padrao (severidade e origem)
.\bridge-up\run_pipeline.ps1 -Source semgrep -InputJson "reports\semgrep.json"

# Rodar o pipeline incluindo o grafico por categoria (events_by_category.png)
.\bridge-up\run_pipeline.ps1 -Source semgrep -InputJson "reports\semgrep.json" -IncludeCategory

# Registrar um evento manual e sincronizar com o banco
.\bridge-up\run_pipeline.ps1 -Source sim -Category anomaly -Severity HIGH -Title "Teste de fluxo" -Details "Detalhe do evento"
```

## Consultas, exportacao e analises

```powershell
# Resumo geral no banco
& "THREAT-LEDGER\.venv\Scripts\python.exe" "THREAT-LEDGER\query_events.py" --summary

# Exportar eventos filtrados para CSV ou JSON
& "THREAT-LEDGER\.venv\Scripts\python.exe" "THREAT-LEDGER\query_events.py" --severity MEDIUM --format csv --output "reports\medium_events.csv"
& "THREAT-LEDGER\.venv\Scripts\python.exe" "THREAT-LEDGER\query_events.py" --format json --output "reports\events_export.json"

# Relatorio tabular e graficos via analyze_events.py
& "THREAT-LEDGER\.venv\Scripts\python.exe" "THREAT-LEDGER\analyze_events.py" --no-charts
& "THREAT-LEDGER\.venv\Scripts\python.exe" "THREAT-LEDGER\analyze_events.py" --by-category
```

## Artefatos locais e `.gitignore`

Bancos SQLite (`.db`), filas locais (`reports\events_queue.jsonl`), exportacoes (`*.json`, `*.csv`) e graficos gerados (`reports\*.png`) sao artefatos locais e devem permanecer ignorados pelo Git conforme o `.gitignore` do repositorio.
