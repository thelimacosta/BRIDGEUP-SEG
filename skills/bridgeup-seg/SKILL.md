---
name: bridgeup-seg
description: Consulta o THREAT-LEDGER (cyber.db), verifica regressões via baseline e calcula prioridade P1-P4 no repositório BRIDGEUP-SEG.
---

# BRIDGEUP-SEG — Skill de SecOps

Use esta skill quando o usuário pedir análise de segurança, triagem de alertas, verificação de baseline ou priorização no repositório **BRIDGEUP-SEG**.

## Comandos principais

```powershell
# Resumo geral do cyber.db
& "THREAT-LEDGER\.venv\Scripts\python.exe" "THREAT-LEDGER\query_events.py" --summary

# Verificar apenas achados novos em relação ao baseline
& "THREAT-LEDGER\.venv\Scripts\python.exe" "THREAT-LEDGER\baseline_check.py"

# Atualizar o baseline após triagem aprovada (Human-in-the-Loop)
& "THREAT-LEDGER\.venv\Scripts\python.exe" "THREAT-LEDGER\baseline_check.py" --write

# Calcular prioridade composta P1-P4
& "THREAT-LEDGER\.venv\Scripts\python.exe" "THREAT-LEDGER\priority_score.py"