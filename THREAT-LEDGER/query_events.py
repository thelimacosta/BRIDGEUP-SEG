import argparse
import csv
import io
import json
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DB = BASE_DIR / "data" / "cyber.db"
COLUMNS = ["id", "timestamp", "source", "category", "severity", "title", "details"]


def get_connection(db_path: Path) -> sqlite3.Connection:
    if not db_path.exists():
        raise FileNotFoundError(f"Banco SQLite nao encontrado em: {db_path}")
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def print_summary(conn: sqlite3.Connection) -> None:
    total = conn.execute("SELECT COUNT(*) AS cnt FROM secops_events").fetchone()["cnt"]
    print(f"Total geral de eventos: {total}\n")

    print("--- Por severidade ---")
    for row in conn.execute(
        """
        SELECT severity, COUNT(*) AS cnt
        FROM secops_events
        GROUP BY severity
        ORDER BY cnt DESC, severity ASC
        """
    ):
        print(f"  {row['severity']}: {row['cnt']}")

    print("\n--- Por origem e severidade ---")
    for row in conn.execute(
        """
        SELECT source, severity, COUNT(*) AS cnt
        FROM secops_events
        GROUP BY source, severity
        ORDER BY source ASC, cnt DESC
        """
    ):
        print(f"  {row['source']} | {row['severity']}: {row['cnt']}")


def query_events(
    conn: sqlite3.Connection,
    source: str = "",
    severity: str = "",
    category: str = "",
    keyword: str = "",
    limit: int = 20,
) -> list[dict]:
    sql = """
        SELECT id, timestamp, source, category, severity, title, details
        FROM secops_events
        WHERE 1=1
    """
    params: list[object] = []

    if source.strip():
        sql += " AND LOWER(source) = LOWER(?)"
        params.append(source.strip())
    if severity.strip():
        sql += " AND UPPER(severity) = UPPER(?)"
        params.append(severity.strip())
    if category.strip():
        sql += " AND LOWER(category) = LOWER(?)"
        params.append(category.strip())
    if keyword.strip():
        sql += " AND (LOWER(title) LIKE LOWER(?) OR LOWER(details) LIKE LOWER(?))"
        pattern = f"%{keyword.strip()}%"
        params.extend([pattern, pattern])

    sql += " ORDER BY id DESC"
    if limit > 0:
        sql += " LIMIT ?"
        params.append(limit)

    rows = conn.execute(sql, params).fetchall()
    return [dict(r) for r in rows]


def format_csv(records: list[dict]) -> str:
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=COLUMNS, lineterminator="\n")
    writer.writeheader()
    for rec in records:
        writer.writerow({col: rec.get(col, "") for col in COLUMNS})
    return buf.getvalue()


def format_json(records: list[dict]) -> str:
    return json.dumps(records, indent=2, ensure_ascii=False)


def format_text(records: list[dict], show_details: bool = False) -> str:
    lines = [f"Encontrados: {len(records)} evento(s)", ""]
    for r in records:
        lines.append(
            f"#{r['id']} [{r['severity']}] ({r['source']}/{r['category']}) {r['title']} | {r['timestamp']}"
        )
        if show_details and r.get("details"):
            lines.append(f"    Detalhes: {r['details']}")
    return "\n".join(lines)


def write_output(content: str, output_path: str = "") -> None:
    if output_path.strip():
        dest = Path(output_path.strip())
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(content, encoding="utf-8")
        print(f"Exportacao salva em: {dest}")
    else:
        print(content)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Consulta e filtra eventos da tabela secops_events no cyber.db."
    )
    parser.add_argument("--db", default=str(DEFAULT_DB), help="Caminho para cyber.db")
    parser.add_argument("--source", default="", help="Filtra por origem (ex.: semgrep, trivy, zap)")
    parser.add_argument(
        "--severity", default="", help="Filtra por severidade (ex.: CRITICAL, HIGH, MEDIUM, LOW)"
    )
    parser.add_argument(
        "--category",
        default="",
        help="Filtra por categoria (ex.: sast, dast, vuln, misconfig, headers)",
    )
    parser.add_argument("--keyword", default="", help="Busca substring em title ou details")
    parser.add_argument(
        "--limit", type=int, default=20, help="Limite de linhas exibidas (0 = sem limite)"
    )
    parser.add_argument(
        "--format",
        choices=["text", "csv", "json"],
        default="text",
        help="Formato da saida: text, csv ou json (padrao: text)",
    )
    parser.add_argument(
        "--output", default="", help="Arquivo de destino (se omitido, imprime no terminal)"
    )
    parser.add_argument(
        "--summary", action="store_true", help="Exibe resumo agrupado por severidade e origem"
    )
    parser.add_argument(
        "--show-details", action="store_true", help="Exibe o campo details no formato text"
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    db_path = Path(args.db)
    with get_connection(db_path) as conn:
        if args.summary:
            print_summary(conn)
            return

        records = query_events(
            conn=conn,
            source=args.source,
            severity=args.severity,
            category=args.category,
            keyword=args.keyword,
            limit=args.limit,
        )

        if args.format == "csv":
            rendered = format_csv(records)
        elif args.format == "json":
            rendered = format_json(records)
        else:
            rendered = format_text(records, show_details=args.show_details)

        write_output(rendered, output_path=args.output)


if __name__ == "__main__":
    main()
