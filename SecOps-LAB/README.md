# SecOps-LAB

Modulo de laboratorio e simulacao de seguranca no mesmo repositorio de **BRIDGEUP** (`bridge-up\`) e **THREAT-LEDGER** (`THREAT-LEDGER\`).

## Papel no repositorio

* Mantem a autonomia operacional do laboratorio (testes, simulacoes e rotinas de verificacao) adaptada ao pipeline atual.
* Reaproveita o Python do ambiente virtual em `THREAT-LEDGER\.venv\Scripts\python.exe`, a fila em `reports\events_queue.jsonl` e o banco em `THREAT-LEDGER\data\cyber.db` sem duplicar dados.

## Comandos principais

```powershell
.\SecOps-LAB\run_lab.ps1 -Action summary
.\SecOps-LAB\run_lab.ps1 -Action analyze -IncludeCategory
.\SecOps-LAB\run_lab.ps1 -Action simulate -Severity HIGH -Title "Simulacao de lab"
.\SecOps-LAB\run_lab.ps1 -Action pipeline -Source semgrep -InputJson "reports\semgrep.json" -IncludeCategory
```

Artefatos locais (`.db`, `reports\events_queue.jsonl`, `*.csv`, `*.json` e `reports\*.png`) continuam ignorados pelo `.gitignore`.
