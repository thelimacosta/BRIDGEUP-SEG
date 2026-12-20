import argparse
import hashlib
import json
import sqlite3
from pathlib import Path

DB_PATH = Path("THREAT-LEDGER/data/cyber.db")
DEFAULT_BASELINE = Path("THREAT-LEDGER/baseline.json")


def detect_table_and_cols(conn):
    tables = [
        r[0]
        for r in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
        ).fetchall()
    ]
    if not tables:
        raise RuntimeError("Nenhuma tabela encontrada no cyber.db")

    # Prefere tabela com 'event' no nome, senão usa a primeira
    table = next((t for t in tables if "event" in t.lower()), tables[0])
    cols = [r[1] for r in conn.execute("PRAGMA table_info(secops_events)").fetchall()]
    return table, cols


def make_fingerprint(row, key_cols):
    raw = "|".join(str(row.get(c, "")).strip().lower() for c in key_cols)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


def load_events():
    if not DB_PATH.exists():
        raise FileNotFoundError(f"Banco não encontrado em: {DB_PATH}")
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        table, cols = detect_table_and_cols(conn)
        rows = conn.execute("SELECT * FROM secops_events").fetchall()
        # Usa colunas de identificação (ignora id/timestamp)
        preferred = [
            "source",
            "category",
            "severity",
            "title",
            "type",
            "tool",
            "message",
            "description",
        ]
        key_cols = [c for c in preferred if c in cols]
        if not key_cols:
            key_cols = [c for c in cols if c.lower() not in {"id", "created_at", "timestamp", "ts"}]
        return table, key_cols, [dict(r) for r in rows]
    finally:
        conn.close()


def main():
    parser = argparse.ArgumentParser(description="Gerenciador de Baseline do THREAT-LEDGER")
    parser.add_argument(
        "--write", action="store_true", help="Salva os eventos atuais como baseline"
    )
    parser.add_argument(
        "--baseline", type=Path, default=DEFAULT_BASELINE, help="Caminho do arquivo baseline.json"
    )
    args = parser.parse_args()

    table, key_cols, events = load_events()

    if args.write:
        entries = []
        for ev in events:
            entry = {"fingerprint": make_fingerprint(ev, key_cols)}
            for c in key_cols:
                entry[c] = ev.get(c)
            entries.append(entry)
        args.baseline.write_text(
            json.dumps(entries, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        print(f"Tabela: {table} | Colunas chave: {key_cols}")
        print(f"Baseline gravado com {len(entries)} evento(s) em: {args.baseline}")
        return

    if not args.baseline.exists():
        print(f"Baseline não encontrado em {args.baseline}. Rode com --write primeiro.")
        raise SystemExit(2)

    baseline = json.loads(args.baseline.read_text(encoding="utf-8"))
    known = {item["fingerprint"] for item in baseline}

    new_events = [ev for ev in events if make_fingerprint(ev, key_cols) not in known]

    print(
        f"Tabela: {table} | Total no banco: {len(events)} | No baseline: {len(known)} | Novos: {len(new_events)}"
    )
    if not new_events:
        print("OK: nenhum achado novo em relação ao baseline.")
        return

    print("\n--- Novos achados ---")
    for ev in new_events:
        summary = " | ".join(f"{c}={ev.get(c)}" for c in key_cols)
        print(f"  - {summary}")
    raise SystemExit(1)


if __name__ == "__main__":
    main()
