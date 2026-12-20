import json
import sqlite3
import sys
from pathlib import Path

DB_PATH = Path(__file__).parent / "data" / "cyber.db"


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


def query_events(limit=50):
    if not DB_PATH.exists():
        return {"error": f"Banco não encontrado: {DB_PATH}"}
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        table = detect_table(conn)
        rows = conn.execute("SELECT * FROM secops_events LIMIT ?", (limit,)).fetchall()
        return {"table": table, "count": len(rows), "events": [dict(r) for r in rows]}
    finally:
        conn.close()


def get_summary():
    if not DB_PATH.exists():
        return {"error": f"Banco não encontrado: {DB_PATH}"}
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        table = detect_table(conn)
        rows = conn.execute("SELECT * FROM secops_events").fetchall()
        by_sev = {}
        by_src = {}
        for r in rows:
            d = dict(r)
            sev = str(d.get("severity", "UNKNOWN")).upper()
            src = str(d.get("source", "unknown")).lower()
            by_sev[sev] = by_sev.get(sev, 0) + 1
            by_src[src] = by_src.get(src, 0) + 1
        return {
            "table": table,
            "total": len(rows),
            "by_severity": by_sev,
            "by_source": by_src,
        }
    finally:
        conn.close()


TOOLS = [
    {
        "name": "query_events",
        "description": "Lista eventos de segurança registrados no cyber.db do BRIDGEUP-SEG.",
        "inputSchema": {
            "type": "object",
            "properties": {"limit": {"type": "integer", "default": 50}},
        },
    },
    {
        "name": "get_summary",
        "description": "Retorna um resumo agregado (total, por severidade e por origem) do cyber.db.",
        "inputSchema": {"type": "object", "properties": {}},
    },
]


def handle_request(req):
    method = req.get("method")
    req_id = req.get("id")

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "bridgeup-seg-mcp", "version": "1.0.0"},
            },
        }
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = req.get("params", {})
        name = params.get("name")
        args = params.get("arguments", {})
        if name == "query_events":
            data = query_events(int(args.get("limit", 50)))
        elif name == "get_summary":
            data = get_summary()
        else:
            data = {"error": f"Ferramenta desconhecida: {name}"}
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "content": [
                    {"type": "text", "text": json.dumps(data, ensure_ascii=False, indent=2)}
                ]
            },
        }
    if req_id is None:
        return None
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Método não suportado: {method}"},
    }


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            continue
        resp = handle_request(req)
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
