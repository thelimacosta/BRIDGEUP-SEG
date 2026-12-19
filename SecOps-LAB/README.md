# SecOps-LAB

Modulo de laboratorio e operacao independente dentro do ecossistema **BRIDGEUP-SEG**, operando em conjunto com `bridge-up\` e `THREAT-LEDGER\`.

## Como usar

A partir da raiz do repositorio, voce pode rodar o script auxiliar `SecOps-LAB\run_lab.ps1` ou chamar diretamente o pipeline e as consultas:

```powershell
.\SecOps-LAB\run_lab.ps1 -Action summary
.\SecOps-LAB\run_lab.ps1 -Action analyze -IncludeCategory
.\SecOps-LAB\run_lab.ps1 -Action pipeline -Source semgrep -InputJson "reports\semgrep.json" -IncludeCategory
```

Os artefatos locais (`.db`, `reports\events_queue.jsonl`, `*.csv`, `*.json` e `reports\*.png`) permanecem ignorados pelo `.gitignore`.
