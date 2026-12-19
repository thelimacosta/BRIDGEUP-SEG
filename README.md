# BRIDGEUP-SEG

Hub local de operacoes de seguranca (SecOps) e inteligencia de ameacas em PT-BR, unindo coleta de eventos, armazenamento centralizado em SQLite e analise visual.

## Estrutura do repositorio

- `bridge/`: scripts de ingestao (`ingest_event.py`), sincronizacao (`sync_to_db.py`) e geracao de graficos (`plot_events.py`, `plot_by_source.py`).
- `reports/`: fila de eventos (`events_queue.jsonl`) e graficos gerados em PNG.
- `threat-ledger/`: banco SQLite (`data/cyber.db`), bases de ameacas e notebooks de analise.

## Fluxo de uso

1. Registrar evento na fila:
   `threat-ledger\.venv\Scripts\python.exe bridge\ingest_event.py --source zap --category headers --severity MEDIUM --title "Titulo do evento" --details "Detalhes"`
2. Sincronizar fila com a tabela `secops_events` em `threat-ledger\data\cyber.db`:
   `threat-ledger\.venv\Scripts\python.exe bridge\sync_to_db.py`
3. Gerar graficos em `reports\`:
   `threat-ledger\.venv\Scripts\python.exe bridge\plot_events.py`
   `threat-ledger\.venv\Scripts\python.exe bridge\plot_by_source.py`
