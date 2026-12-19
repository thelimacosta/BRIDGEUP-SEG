# BRIDGEUP-SEG
 
Junta alertas de segurança de várias ferramentas num só lugar, tira duplicados e ajuda você a ver o que resolver primeiro.
 
## Por que usar e quando ele age
 
Em projetos reais, cada ferramenta de segurança gera alertas de um jeito diferente e em momentos diferentes. O **BRIDGEUP-SEG** funciona como a recepção e o arquivo organizado do seu projeto:
 
- **Quando você termina um teste, scan ou simulação:** ele recebe os alertas (de arquivo JSON ou digitados na hora) e coloca numa fila local sem repetir o que já entrou.
- **Quando você quer saber o que é mais grave agora:** ele junta tudo num banco local (`cyber.db`) e permite filtrar só o que é `CRITICAL` ou `HIGH`, ou exportar uma lista para CSV/JSON.
- **Quando você quer enxergar o cenário geral:** ele resume os totais por gravidade, origem e categoria, e gera imagens de gráficos para acompanhar a evolução.
 
**Por que não duplica alertas?** Se você importar o mesmo arquivo JSON ou rodar a sincronização de novo, o programa reconhece que o evento já existe e ignora a repetição. Assim o total continua fiel.
 
## Como usar no CMD
 
Abra o **Prompt de Comando (`cmd.exe`)** na pasta principal do projeto (`SecOps-LAB`).
 
### 1. Colocar alertas na fila e salvar no banco
 
Use quando chegar um arquivo de resultado de ferramenta ou quando você quiser registrar um aviso rápido na mão:
 
```cmd
:: Importar um arquivo JSON de alertas (ex.: semgrep)
"THREAT-LEDGER\.venv\Scripts\python.exe" "bridge-up\ingest_event.py" --source semgrep --input-json "reports\semgrep.json"
 
:: Registrar um alerta manual direto pelo CMD
"THREAT-LEDGER\.venv\Scripts\python.exe" "bridge-up\ingest_event.py" --source sim --category anomaly --severity HIGH --title "Teste de fluxo" --details "Detalhe do evento"
 
:: Passar os alertas da fila para o banco SQLite (sem duplicar)
"THREAT-LEDGER\.venv\Scripts\python.exe" "bridge-up\sync_to_db.py"
```
 
### 2. Ver o resumo e filtrar o que importa
 
Use quando quiser uma resposta rápida do que há no banco ou quiser separar uma lista para corrigir:
 
```cmd
:: Ver resumo geral (totais por gravidade e origem)
"THREAT-LEDGER\.venv\Scripts\python.exe" "THREAT-LEDGER\query_events.py" --summary
 
:: Ver apenas alertas CRITICAL
"THREAT-LEDGER\.venv\Scripts\python.exe" "THREAT-LEDGER\query_events.py" --severity CRITICAL
 
:: Exportar alertas MEDIUM para CSV
"THREAT-LEDGER\.venv\Scripts\python.exe" "THREAT-LEDGER\query_events.py" --severity MEDIUM --format csv --output "reports\medium_events.csv"
 
:: Exportar todos os eventos para JSON
"THREAT-LEDGER\.venv\Scripts\python.exe" "THREAT-LEDGER\query_events.py" --format json --output "reports\events_export.json"
```
 
### 3. Gerar análise e gráficos
 
Use quando quiser ver os percentuais, os principais alertas críticos/altos e gerar gráficos na pasta `reports\`:
 
```cmd
:: Ver relatório em texto no CMD (sem criar imagens)
"THREAT-LEDGER\.venv\Scripts\python.exe" "THREAT-LEDGER\analyze_events.py" --no-charts
 
:: Gerar gráficos padrão (gravidade e origem)
"THREAT-LEDGER\.venv\Scripts\python.exe" "THREAT-LEDGER\analyze_events.py"
 
:: Gerar também o gráfico por categoria
"THREAT-LEDGER\.venv\Scripts\python.exe" "THREAT-LEDGER\analyze_events.py" --by-category
```
 
## O que cada peça faz
 
| Onde fica | O que faz na prática |
| :--- | :--- |
| `bridge-up\ingest_event.py` | Recebe alertas de JSON ou da linha de comando e coloca na fila (`reports\events_queue.jsonl`) sem repetir. |
| `bridge-up\sync_to_db.py` | Pega o que está na fila e grava no banco (`THREAT-LEDGER\data\cyber.db`) sem criar duplicatas. |
| `THREAT-LEDGER\query_events.py` | Mostra o resumo, filtra por gravidade/origem/categoria/palavra e salva em CSV ou JSON. |
| `THREAT-LEDGER\analyze_events.py` | Mostra os maiores riscos (`CRITICAL` e `HIGH`) e cria os gráficos PNG em `reports\`. |
| `SecOps-LAB\` | Espaço de testes e simulações do laboratório, reaproveitando a mesma estrutura sem duplicar dados. |
 
## Arquivos gerados na sua máquina
 
Arquivos como banco de dados (`.db`), fila (`reports\events_queue.jsonl`), planilhas/arquivos exportados (`.csv`, `.json`) e gráficos (`reports\*.png`) ficam na sua pasta local e são ignorados pelo Git (`.gitignore`), para não sujar o repositório com arquivos temporários ou de resultado.
 
