import argparse
import sqlite3
import subprocess
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_FILE = BASE_DIR / "THREAT-LEDGER" / "data" / "cyber.db"
OUT_DIR = BASE_DIR / "reports" / "issue_drafts"


def get_columns(conn, table):
    return {r[1] for r in conn.execute(f"PRAGMA table_info({table})").fetchall()}


def fetch_high_critical(limit=10):
    conn = sqlite3.connect(DB_FILE)
    cols = get_columns(conn, "secops_events")
    id_col = "id" if "id" in cols else "rowid"
    cat_expr = "COALESCE(category, 'geral')" if "category" in cols else "'geral'"
    msg_col = next((c for c in ("title", "message", "description", "summary") if c in cols), None)

    if not msg_col:
        conn.close()
        return []

    rows = conn.execute(
        f"""
        SELECT {id_col}, UPPER(severity), LOWER(source), LOWER({cat_expr}), {msg_col}
        FROM secops_events
        WHERE UPPER(severity) IN ('CRITICAL', 'HIGH')
        ORDER BY CASE UPPER(severity) WHEN 'CRITICAL' THEN 1 ELSE 2 END, {id_col} DESC
        LIMIT ?
        """,
        (limit,),
    ).fetchall()
    conn.close()
    return rows


def build_issue_markdown(rid, sev, src, cat, msg):
    labels = ["security", sev.lower(), src]
    if sev == "HIGH":
        labels.append("good first issue")

    title = f"[{sev}] ({src}/{cat}) {str(msg)[:70]}"
    body = f"""## Contexto do Achado
* **ID no THREAT-LEDGER:** `#{rid}`
* **Severidade:** `{sev}`
* **Origem / Scanner:** `{src}`
* **Categoria:** `{cat}`

## Descrição
{msg}

## Como contribuir
1. Reproduza ou confirme o impacto no código/configuração relacionada.
2. Abra um **Pull Request** referenciando esta issue (`Fixes #<numero>`).
3. O bot fará a triagem inicial, mas **todo merge passa por revisão humana**.

## Critérios de Aceite
- [ ] Causa raiz corrigida
- [ ] Reexecução do scanner (`{src}`) sem o alerta `#{rid}`
- [ ] Sem regressões nos testes do pipeline
"""
    return title, body, labels


def main():
    parser = argparse.ArgumentParser(
        description="Gera rascunhos de Issues a partir do THREAT-LEDGER."
    )
    parser.add_argument(
        "--create",
        action="store_true",
        help="Publica as issues no GitHub via gh CLI (requer login).",
    )
    parser.add_argument("--limit", type=int, default=5, help="Quantidade máxima de achados.")
    args = parser.parse_args()

    rows = fetch_high_critical(args.limit)
    if not rows:
        print("Nenhum achado CRITICAL/HIGH encontrado.")
        return

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for rid, sev, src, cat, msg in rows:
        title, body, labels = build_issue_markdown(rid, sev, src, cat, msg)
        draft_path = OUT_DIR / f"issue_{rid}_{sev.lower()}.md"
        draft_path.write_text(f"# {title}\n\n{body}", encoding="utf-8")
        print(f"[RASCUNHO] {draft_path}")

        if args.create:
            cmd = ["gh", "issue", "create", "--title", title, "--body-file", str(draft_path)]
            for lbl in labels:
                cmd.extend(["--label", lbl])
            subprocess.run(cmd, check=False)


if __name__ == "__main__":
    main()
