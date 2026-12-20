import json
import sqlite3
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_cyber_db_exists_and_has_events():
    db_path = ROOT / "THREAT-LEDGER" / "data" / "cyber.db"
    assert db_path.exists(), "cyber.db não encontrado"
    conn = sqlite3.connect(db_path)
    try:
        count = conn.execute("SELECT COUNT(*) FROM secops_events").fetchone()[0]
        assert count > 0, "secops_events está vazio"
    finally:
        conn.close()


def test_mcp_server_get_summary():
    mcp_script = ROOT / "THREAT-LEDGER" / "mcp_server.py"
    assert mcp_script.exists(), "mcp_server.py não encontrado"

    payload = json.dumps(
        {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {"name": "get_summary", "arguments": {}},
        }
    )
    proc = subprocess.run(
        [sys.executable, str(mcp_script)],
        input=payload + "\n",
        text=True,
        capture_output=True,
        timeout=15,
        check=True,
    )
    resp = json.loads(proc.stdout.strip().splitlines()[-1])
    assert resp.get("id") == 1
    assert "result" in resp


def test_key_scripts_exist():
    for rel in [
        "THREAT-LEDGER/baseline_check.py",
        "THREAT-LEDGER/priority_score.py",
        "bridge-up/plot_dashboard.py",
    ]:
        assert (ROOT / rel).exists(), f"Arquivo ausente: {rel}"
