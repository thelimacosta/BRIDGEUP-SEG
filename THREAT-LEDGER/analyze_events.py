import argparse
import sqlite3
from pathlib import Path

import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parent
REPO_ROOT = BASE_DIR.parent
DEFAULT_DB = BASE_DIR / "data" / "cyber.db"
DEFAULT_REPORTS_DIR = REPO_ROOT / "reports"

SEVERITY_ORDER = ["CRITICAL", "HIGH", "MEDIUM", "LOW"]


def get_connection(db_path: Path) -> sqlite3.Connection:
    if not db_path.exists():
        raise FileNotFoundError(f"Banco SQLite nao encontrado em: {db_path}")
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def fetch_severity_counts(conn: sqlite3.Connection) -> list[tuple[str, int]]:
    rows = conn.execute(
        """
        SELECT UPPER(COALESCE(severity, 'UNKNOWN')) AS sev, COUNT(*) AS cnt
        FROM secops_events
        GROUP BY sev
        """
    ).fetchall()
    counts_map = {r["sev"]: r["cnt"] for r in rows}

    ordered: list[tuple[str, int]] = []
    for sev in SEVERITY_ORDER:
        if sev in counts_map:
            ordered.append((sev, counts_map.pop(sev)))
    for sev, cnt in sorted(counts_map.items(), key=lambda item: (-item[1], item[0])):
        ordered.append((sev, cnt))
    return ordered


def fetch_source_counts(conn: sqlite3.Connection) -> list[tuple[str, int]]:
    rows = conn.execute(
        """
        SELECT LOWER(COALESCE(source, 'unknown')) AS src, COUNT(*) AS cnt
        FROM secops_events
        GROUP BY src
        ORDER BY cnt DESC, src ASC
        """
    ).fetchall()
    return [(r["src"], r["cnt"]) for r in rows]


def fetch_category_counts(conn: sqlite3.Connection) -> list[tuple[str, int]]:
    rows = conn.execute(
        """
        SELECT LOWER(COALESCE(category, 'uncategorized')) AS cat, COUNT(*) AS cnt
        FROM secops_events
        GROUP BY cat
        ORDER BY cnt DESC, cat ASC
        """
    ).fetchall()
    return [(r["cat"], r["cnt"]) for r in rows]


def print_analytics_report(conn: sqlite3.Connection) -> None:
    total = conn.execute("SELECT COUNT(*) AS cnt FROM secops_events").fetchone()["cnt"]
    high_risk = conn.execute(
        """
        SELECT COUNT(*) AS cnt
        FROM secops_events
        WHERE UPPER(severity) IN ('CRITICAL', 'HIGH')
        """
    ).fetchone()["cnt"]

    print(f"=== ANALISE THREAT-LEDGER (Total: {total} | CRITICAL/HIGH: {high_risk}) ===\n")

    print("[Severidade]")
    for sev, cnt in fetch_severity_counts(conn):
        pct = (cnt / total * 100) if total else 0.0
        print(f"  {sev:<10} : {cnt:>3} ({pct:.1f}%)")

    print("\n[Origem / Scanner]")
    for src, cnt in fetch_source_counts(conn):
        pct = (cnt / total * 100) if total else 0.0
        print(f"  {src:<12} : {cnt:>3} ({pct:.1f}%)")

    print("\n[Categoria]")
    for cat, cnt in fetch_category_counts(conn):
        pct = (cnt / total * 100) if total else 0.0
        print(f"  {cat:<14} : {cnt:>3} ({pct:.1f}%)")

    print("\n[Top Achados CRITICAL / HIGH]")
    top_risk = conn.execute(
        """
        SELECT id, source, category, severity, title
        FROM secops_events
        WHERE UPPER(severity) IN ('CRITICAL', 'HIGH')
        ORDER BY CASE UPPER(severity) WHEN 'CRITICAL' THEN 1 WHEN 'HIGH' THEN 2 ELSE 3 END, id DESC
        LIMIT 10
        """
    ).fetchall()
    if not top_risk:
        print("  Nenhum evento CRITICAL ou HIGH registrado.")
    else:
        for r in top_risk:
            print(f"  #{r['id']} [{r['severity']}] ({r['source']}/{r['category']}) {r['title']}")


def save_bar_chart(
    labels: list[str],
    values: list[int],
    title: str,
    xlabel: str,
    out_path: Path,
) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    bars = ax.bar(labels, values)
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel("Quantidade de eventos")
    ax.grid(axis="y", linestyle="--", alpha=0.4)

    for bar, val in zip(bars, values):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.15,
            str(val),
            ha="center",
            va="bottom",
            fontsize=9,
        )

    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    return out_path


def generate_charts(
    conn: sqlite3.Connection, reports_dir: Path, include_category: bool = False
) -> list[Path]:
    saved: list[Path] = []

    sev_data = fetch_severity_counts(conn)
    saved.append(
        save_bar_chart(
            labels=[x[0] for x in sev_data],
            values=[x[1] for x in sev_data],
            title="Eventos por Severidade - BRIDGEUP-SEG",
            xlabel="Severidade",
            out_path=reports_dir / "events_by_severity.png",
        )
    )

    src_data = fetch_source_counts(conn)
    saved.append(
        save_bar_chart(
            labels=[x[0] for x in src_data],
            values=[x[1] for x in src_data],
            title="Eventos por Origem - BRIDGEUP-SEG",
            xlabel="Origem",
            out_path=reports_dir / "events_by_source.png",
        )
    )

    if include_category:
        cat_data = fetch_category_counts(conn)
        saved.append(
            save_bar_chart(
                labels=[x[0] for x in cat_data],
                values=[x[1] for x in cat_data],
                title="Eventos por Categoria - BRIDGEUP-SEG",
                xlabel="Categoria",
                out_path=reports_dir / "events_by_category.png",
            )
        )

    return saved


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Gera analises tabulares e graficos a partir de cyber.db."
    )
    parser.add_argument("--db", default=str(DEFAULT_DB), help="Caminho para cyber.db")
    parser.add_argument(
        "--reports-dir", default=str(DEFAULT_REPORTS_DIR), help="Diretorio de saida dos graficos"
    )
    parser.add_argument(
        "--no-charts", action="store_true", help="Apenas imprime o relatorio tabular sem gerar PNG"
    )
    parser.add_argument(
        "--by-category", action="store_true", help="Gera tambem reports/events_by_category.png"
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    with get_connection(Path(args.db)) as conn:
        print_analytics_report(conn)
        if not args.no_charts:
            print("\n[Graficos gerados]")
            for path in generate_charts(
                conn, Path(args.reports_dir), include_category=args.by_category
            ):
                print(f"  {path}")


if __name__ == "__main__":
    main()
