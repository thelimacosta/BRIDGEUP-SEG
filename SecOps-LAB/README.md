# SecOps-LAB

Modulo de laboratorio e simulacao no mesmo repositorio de **BRIDGEUP** (`bridge-up\`) e **THREAT-LEDGER** (`THREAT-LEDGER\`).

## Uso rapido

```powershell
.\SecOps-LAB\run_lab.ps1 -Action summary
.\SecOps-LAB\run_lab.ps1 -Action analyze -IncludeCategory
.\SecOps-LAB\run_lab.ps1 -Action pipeline -Source semgrep -InputJson "reports\semgrep.json" -IncludeCategory
```

Artefatos locais (`.db`, `reports\events_queue.jsonl`, `*.csv`, `*.json` e `reports\*.png`) permanecem ignorados pelo `.gitignore`.
