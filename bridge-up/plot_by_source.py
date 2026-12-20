import sqlite3
from pathlib import Path

import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parent.parent
DB_FILE = BASE_DIR / "THREAT-LEDGER" / "data" / "cyber.db"
OUT_IMG = BASE_DIR / "reports" / "events_by_source.png"

SOURCES_PT = {
    "ZAP": "ZAP",
    "SEMGREP": "Semgrep",
    "TRIVY": "Trivy",
    "SIM": "Simulação",
}


def main():
    conn = sqlite3.connect(DB_FILE)
    rows = conn.execute(
        "SELECT source, COUNT(*) FROM secops_events GROUP BY source ORDER BY COUNT(*) DESC"
    ).fetchall()
    conn.close()

    if not rows:
        print("Nenhum evento encontrado em secops_events.")
        return

    sources = [SOURCES_PT.get(str(r[0]).upper(), str(r[0]).capitalize()) for r in rows]
    counts = [r[1] for r in rows]

    OUT_IMG.parent.mkdir(parents=True, exist_ok=True)
    plt.figure(figsize=(7, 4))
    plt.bar(sources, counts)
    plt.title("Eventos por Origem")
    plt.xlabel("Origem")
    plt.ylabel("Quantidade")
    plt.tight_layout()
    plt.savefig(OUT_IMG)
    plt.close()
    print(f"Grafico salvo em: {OUT_IMG}")


if __name__ == "__main__":
    main()
