import json
import sqlite3
from pathlib import Path

DB_PATH = Path("THREAT-LEDGER/data/cyber.db")

SEV_SCORE = {
    "CRITICAL": 40,
    "HIGH": 30,
    "MEDIUM": 15,
    "LOW": 5,
}

SOURCE_SCORE = {
    "trivy": 25,
    "semgrep": 20,
    "zap": 15,
    "sim": -30,
}

HIGH_RISK_KEYWORDS = (
    "exec",
    "rce",
    "command",
    "sql",
    "sqli",
    "xss",
    "ssrf",
    "jwt",
    "auth",
    "token",
    "secret",
    "password",
    "key",
    "priv",
)


def detect_table(conn):
    tables = [
        r[0]
        for r in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
        ).fetchall()
    ]
    if not tables:
        raise RuntimeError("Nenhuma tabela encontrada no cyber.db")
    return next((t for t in tables if "event" in t.lower()), tables[0])


def compute_priority(row):
    sev = str(row.get("severity", "")).upper()
    src = str(row.get("source", "")).lower()
    text = f"{row.get('category', '')} {row.get('title', '')} {row.get('description', '')}".lower()

    score = SEV_SCORE.get(sev, 10)
    score += SOURCE_SCORE.get(src, 10)

    if any(k in text for k in HIGH_RISK_KEYWORDS):
        score += 25

    if src == "sim":
        band = "P4"
    elif score >= 75:
        band = "P1"
    elif score >= 55:
        band = "P2"
    elif score >= 35:
        band = "P3"
    else:
        band = "P4"

    return score, band


def main():
    if not DB_PATH.exists():
        raise FileNotFoundError(f"Banco não encontrado em: {DB_PATH}")

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        table = detect_table(conn)
        rows = [dict(r) for r in conn.execute("SELECT * FROM secops_events").fetchall()]
    finally:
        conn.close()

    scored = []
    for r in rows:
        score, band = compute_priority(r)
        scored.append(
            {
                "id": r.get("id"),
                "band": band,
                "score": score,
                "severity": r.get("severity"),
                "source": r.get("source"),
                "title": r.get("title")
                or r.get("message")
                or r.get("description")
                or "(sem título)",
            }
        )

    scored.sort(key=lambda x: x["score"], reverse=True)

    counts = {"P1": 0, "P2": 0, "P3": 0, "P4": 0}
    for item in scored:
        counts[item["band"]] += 1

    print(
        f"Total analisado: {len(scored)} | P1: {counts['P1']} | P2: {counts['P2']} | P3: {counts['P3']} | P4: {counts['P4']}\n"
    )
    for item in scored:
        print(
            f"[{item['band']} | score={item['score']:>2}] [#{item['id']}] [{item['severity']}] ({item['source']}) {item['title']}"
        )

    out_path = Path("THREAT-LEDGER/priority_report.json")
    out_path.write_text(json.dumps(scored, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nRelatório salvo em: {out_path}")


if __name__ == "__main__":
    main()
