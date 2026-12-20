import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
OUT_FILE = BASE_DIR / "reports" / "events_queue.jsonl"

SEVERITY_MAP = {
    "CRITICAL": "CRITICAL",
    "HIGH": "HIGH",
    "ERROR": "HIGH",
    "MEDIUM": "MEDIUM",
    "WARNING": "MEDIUM",
    "WARN": "MEDIUM",
    "LOW": "LOW",
    "INFO": "LOW",
    "INFORMATIONAL": "LOW",
}


def normalize_severity(raw_severity: str) -> str:
    cleaned = str(raw_severity or "MEDIUM").strip().upper()
    if "(" in cleaned:
        cleaned = cleaned.split("(", 1)[0].strip()
    if cleaned in SEVERITY_MAP:
        return SEVERITY_MAP[cleaned]
    for token in ("CRITICAL", "HIGH", "MEDIUM", "LOW", "INFO", "INFORMATIONAL", "ERROR", "WARNING"):
        if token in cleaned:
            return SEVERITY_MAP.get(token, "MEDIUM")
    return "MEDIUM"


def build_event_key(
    source: str,
    category: str,
    severity: str,
    title: str,
    details: str = "",
) -> tuple[str, str, str, str, str]:
    return (
        str(source).strip().lower(),
        str(category).strip().lower(),
        normalize_severity(severity),
        str(title).strip(),
        str(details).strip(),
    )


def load_existing_queue_keys(queue_file: Path) -> set[tuple[str, str, str, str, str]]:
    keys: set[tuple[str, str, str, str, str]] = set()
    if not queue_file.exists():
        return keys
    with queue_file.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            item = json.loads(line)
            keys.add(
                build_event_key(
                    source=item.get("source", ""),
                    category=item.get("category", ""),
                    severity=item.get("severity", ""),
                    title=item.get("title", ""),
                    details=item.get("details", ""),
                )
            )
    return keys


def record_event(
    source: str,
    category: str,
    severity: str,
    title: str,
    details: str = "",
    seen_keys: set[tuple[str, str, str, str, str]] | None = None,
) -> dict | None:
    norm_source = str(source).strip().lower()
    norm_category = str(category).strip().lower()
    norm_severity = normalize_severity(severity)
    norm_title = str(title).strip()
    norm_details = str(details).strip()

    key = (norm_source, norm_category, norm_severity, norm_title, norm_details)
    if seen_keys is None:
        seen_keys = load_existing_queue_keys(OUT_FILE)

    if key in seen_keys:
        return None

    event = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "source": norm_source,
        "category": norm_category,
        "severity": norm_severity,
        "title": norm_title,
        "details": norm_details,
    }
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with OUT_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(event, ensure_ascii=False) + "\n")
    seen_keys.add(key)
    return event


def parse_semgrep(data: dict, default_category: str) -> list[dict]:
    events = []
    for item in data.get("results", []):
        extra = item.get("extra", {})
        path = item.get("path", "arquivo-desconhecido")
        line = item.get("start", {}).get("line", "")
        loc = f"{path}:{line}" if line else path
        rule_id = item.get("check_id", "regra-semgrep")
        message = extra.get("message") or rule_id
        events.append(
            {
                "source": "semgrep",
                "category": default_category or "sast",
                "severity": extra.get("severity", "MEDIUM"),
                "title": f"{rule_id} ({loc})",
                "details": message,
            }
        )
    return events


def parse_trivy(data: dict, default_category: str) -> list[dict]:
    events = []
    for target in data.get("Results", []):
        target_name = target.get("Target", "alvo-desconhecido")
        for vuln in target.get("Vulnerabilities", []) or []:
            cve_id = vuln.get("VulnerabilityID", "VULN")
            pkg = vuln.get("PkgName", "pacote")
            ver = vuln.get("InstalledVersion", "")
            pkg_label = f"{pkg}@{ver}" if ver else pkg
            title = vuln.get("Title") or f"{cve_id} em {pkg_label}"
            desc = vuln.get("Description") or f"Alvo: {target_name} | Pacote: {pkg_label}"
            events.append(
                {
                    "source": "trivy",
                    "category": default_category or "vuln",
                    "severity": vuln.get("Severity", "MEDIUM"),
                    "title": f"[{cve_id}] {title}",
                    "details": f"{desc} (Alvo: {target_name})",
                }
            )
        for misconf in target.get("Misconfigurations", []) or []:
            mis_id = misconf.get("ID", "MISCONF")
            title = misconf.get("Title") or mis_id
            msg = misconf.get("Message") or misconf.get("Description") or title
            events.append(
                {
                    "source": "trivy",
                    "category": default_category or "misconfig",
                    "severity": misconf.get("Severity", "MEDIUM"),
                    "title": f"[{mis_id}] {title}",
                    "details": f"{msg} (Alvo: {target_name})",
                }
            )
    return events


def parse_zap(data: dict, default_category: str) -> list[dict]:
    events = []
    for site in data.get("site", []):
        site_name = site.get("@name") or site.get("name") or "alvo-zap"
        for alert in site.get("alerts", []):
            name = alert.get("name") or alert.get("alert") or "Alerta ZAP"
            risk = alert.get("riskdesc") or alert.get("risk") or "MEDIUM"
            instances = alert.get("instances", [])
            sample_uri = instances[0].get("uri", "") if instances else ""
            desc = alert.get("desc") or f"Site: {site_name}"
            details = f"{desc} | Instâncias: {len(instances)}"
            if sample_uri:
                details += f" | Ex.: {sample_uri}"
            events.append(
                {
                    "source": "zap",
                    "category": default_category or "dast",
                    "severity": risk,
                    "title": f"{name} ({site_name})",
                    "details": details,
                }
            )
    return events


def ingest_from_json(json_path: Path, source: str, default_category: str) -> tuple[int, int]:
    if not json_path.exists():
        raise FileNotFoundError(f"Arquivo JSON nao encontrado: {json_path}")

    with json_path.open("r", encoding="utf-8-sig") as f:
        data = json.load(f)

    tool = source.strip().lower()
    if tool == "semgrep":
        parsed = parse_semgrep(data, default_category)
    elif tool == "trivy":
        parsed = parse_trivy(data, default_category)
    elif tool == "zap":
        parsed = parse_zap(data, default_category)
    else:
        raise ValueError(
            f"Fonte '{source}' nao suportada para leitura JSON. Use: semgrep, trivy ou zap."
        )

    seen_keys = load_existing_queue_keys(OUT_FILE)
    added = 0
    skipped = 0
    for item in parsed:
        created = record_event(
            source=item["source"],
            category=item["category"],
            severity=item["severity"],
            title=item["title"],
            details=item["details"],
            seen_keys=seen_keys,
        )
        if created is not None:
            added += 1
        else:
            skipped += 1
    return added, skipped


def parse_args():
    parser = argparse.ArgumentParser(
        description="Registra evento de seguranca na fila JSONL ou importa saida JSON."
    )
    parser.add_argument(
        "--input-json",
        default="",
        help="Caminho para arquivo JSON de saida (Semgrep, Trivy ou ZAP)",
    )
    parser.add_argument(
        "--source", default="zap", help="Origem do evento (ex.: zap, semgrep, trivy, sim)"
    )
    parser.add_argument(
        "--category", default="", help="Categoria (ex.: headers, auth, vuln, sast, dast)"
    )
    parser.add_argument(
        "--severity", default="MEDIUM", help="Severidade (ex.: LOW, MEDIUM, HIGH, CRITICAL)"
    )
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
    if args.input_json:
        added, skipped = ingest_from_json(
            json_path=Path(args.input_json),
            source=args.source,
            default_category=args.category,
        )
        print(
            f"Importacao de '{args.source}' concluida em {OUT_FILE}: "
            f"{added} novos na fila, {skipped} duplicados ignorados."
        )
    else:
        category = args.category or "headers"
        sample = record_event(
            source=args.source,
            category=category,
            severity=args.severity,
            title=args.title,
            details=args.details,
        )
        if sample is not None:
            print("Evento registrado:", sample)
        else:
            print("Evento duplicado ignorado; fila ja contem registro equivalente.")
