import sqlite3
from pathlib import Path

import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parent.parent
DB_FILE = BASE_DIR / "THREAT-LEDGER" / "data" / "cyber.db"
OUT_IMG = BASE_DIR / "reports" / "events_by_severity.png"

LABELS_PT = {
    "LOW": "Baixa",
    "MEDIUM": "Média",
    "HIGH": "Alta",
    "CRITICAL": "Crítica",
}


def main():
    conn = sqlite3.connect(DB_FILE)
    rows = conn.execute(
        "SELECT severity, COUNT(*) FROM secops_events GROUP BY severity ORDER BY COUNT(*) DESC"
    ).fetchall()
    conn.close()

    if not rows:
        print("Nenhum evento encontrado em secops_events.")
        return

    severities = [LABELS_PT.get(str(r[0]).upper(), str(r[0])) for r in rows]
    counts = [r[1] for r in rows]

    OUT_IMG.parent.mkdir(parents=True, exist_ok=True)
    plt.figure(figsize=(7, 4))
    plt.bar(severities, counts)
    plt.title("Eventos por Severidade")
    plt.xlabel("Severidade")
    plt.ylabel("Quantidade")
    plt.tight_layout()
    plt.savefig(OUT_IMG)
    plt.close()
    print(f"Grafico salvo em: {OUT_IMG}")


if __name__ == "__main__":
    main()
