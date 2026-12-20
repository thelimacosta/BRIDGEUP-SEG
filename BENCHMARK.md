# BENCHMARK — BRIDGEUP-SEG

> **Measured, not marketed.** Métricas reais observadas na base `THREAT-LEDGER/data/cyber.db` e no pipeline de automação DevSecOps.

## 1. Composição da base atual (`cyber.db`)

Snapshot extraído via `THREAT-LEDGER/query_events.py --summary`:

| Origem | Tipo | Severidade | Quantidade | Real ou Simulação |
| :--- | :--- | :--- | :---: | :--- |
| `trivy` | SCA / Container | `CRITICAL` | 1 | Real |
| `semgrep` | SAST | `HIGH` | 3 | Real |
| `semgrep` | SAST | `MEDIUM` | 1 | Real |
| `zap` | DAST | `MEDIUM` | 4 | Real |
| `sim` | Teste de fluxo | `HIGH` | 1 | Simulação |
| **Total** | — | — | **10** | **9 reais / 1 simulação** |

### Taxas de qualidade do dataset
* **Taxa de achados reais de scanners:** `90%` (9/10)
* **Taxa de eventos de simulação (ruído controlado):** `10%` (1/10 — evento `#35`, encerrado como *not planned* para validar o bloqueio de reabertura via `state: 'all'`)

## 2. Cobertura de ferramentas e automação

| Camada | Ferramenta / Recurso | Status |
| :--- | :--- | :--- |
| SAST | Semgrep | Ativo |
| SCA / Filesystem | Trivy (com upload **SARIF** para Code Scanning) | Ativo |
| DAST | OWASP ZAP | Ativo |
| Baseline de regressão | `THREAT-LEDGER/baseline_check.py` | Ativo |
| Priorização composta | `THREAT-LEDGER/priority_score.py` (`P1–P4`) | Ativo |
| Deduplicação de Issues | `bridgeup-ai-pr-bot.yml` (`state: 'all'`) | Ativo |
| Governança | *Human-in-the-Loop* (nenhum merge automático) | Ativo |

## 3. Como reproduzir estes números

```powershell
& "THREAT-LEDGER\.venv\Scripts\python.exe" "THREAT-LEDGER\query_events.py" --summary
& "THREAT-LEDGER\.venv\Scripts\python.exe" "THREAT-LEDGER\baseline_check.py"
& "THREAT-LEDGER\.venv\Scripts\python.exe" "THREAT-LEDGER\priority_score.py"