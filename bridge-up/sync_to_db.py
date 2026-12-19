import json
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
QUEUE_FILE = BASE_DIR / "reports" / "events_queue.jsonl"
DB_FILE = BASE_DIR / "THREAT-LEDGER" / "data" / "cyber.db"


def sync_events():
    if not QUEUE_FILE.exists():
        print("Nenhum arquivo de fila encontrado em:", QUEUE_FILE)
        return

    rows = []
    with QUEUE_FILE.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                item = json.loads(line)
                rows.append((
                    item.get("timestamp", ""),
                    str(item.get("source", "")).strip().lower(),
                    str(item.get("category", "")).strip().lower(),
                    str(item.get("severity", "")).strip().upper(),
                    str(item.get("title", "")).strip(),
                    str(item.get("details", "")).strip(),
                ))

    DB_FILE.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS secops_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            source TEXT,
            category TEXT,
            severity TEXT,
            title TEXT,
            details TEXT
        )
    """)
    cur.execute("DELETE FROM secops_events")
    cur.executemany("""
        INSERT INTO secops_events (timestamp, source, category, severity, title, details)
        VALUES (?, ?, ?, ?, ?, ?)
    """, rows)
    conn.commit()
    conn.close()
    print(f"Sincronizados {len(rows)} eventos para {DB_FILE} (tabela: secops_events)")


if __name__ == "__main__":
    sync_events()
