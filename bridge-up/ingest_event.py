import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
OUT_FILE = BASE_DIR / "reports" / "events_queue.jsonl"


def record_event(
    source: str,
    category: str,
    severity: str,
    title: str,
    details: str = "",
) -> dict:
    event = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "source": source.strip().lower(),
        "category": category.strip().lower(),
        "severity": severity.strip().upper(),
        "title": title.strip(),
        "details": details.strip(),
    }
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with OUT_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(event, ensure_ascii=False) + "\n")
    return event


def parse_args():
    parser = argparse.ArgumentParser(description="Registra evento de seguranca na fila JSONL.")
    parser.add_argument("--source", default="zap", help="Origem do evento (ex.: zap, semgrep, trivy, sim)")
    parser.add_argument("--category", default="headers", help="Categoria (ex.: headers, auth, vuln, anomaly)")
    parser.add_argument("--severity", default="MEDIUM", help="Severidade (ex.: LOW, MEDIUM, HIGH, CRITICAL)")
    parser.add_argument(
        "--title",
        default="Header Server presente em resposta 404",
        help="Titulo curto do achado ou evento",
    )
    parser.add_argument(
        "--details",
        default="Observado em rota nao mapeada durante teste de intrusao/scan",
        help="Detalhes adicionais do evento",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    sample = record_event(
        source=args.source,
        category=args.category,
        severity=args.severity,
        title=args.title,
        details=args.details,
    )
    print("Evento registrado:", sample)
