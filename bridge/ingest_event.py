import json
from datetime import datetime, timezone
from pathlib import Path

OUT_FILE = Path("reports/events_queue.jsonl")

def record_event(source: str, category: str, severity: str, title: str, details: str = "") -> dict:
    event = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "source": source,
        "category": category,
        "severity": severity,
        "title": title,
        "details": details,
    }
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with OUT_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(event, ensure_ascii=False) + "\n")
    return event

if __name__ == "__main__":
    sample = record_event(
        source="zap",
        category="headers",
        severity="MEDIUM",
        title="Header Server presente em resposta 404",
        details="Observado em rota nao mapeada durante teste de intrusao/scan",
    )
    print("Evento registrado:", sample)
