import sqlite3
from datetime import datetime, timezone
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

BASE_DIR = Path(__file__).resolve().parent.parent
DB_FILE = BASE_DIR / "THREAT-LEDGER" / "data" / "cyber.db"
OUT_IMG = BASE_DIR / "reports" / "dashboard_1x1.png"

BG = "#0d1117"
CARD = "#161b22"
BORDER = "#30363d"
TEXT = "#e6edf3"
MUTED = "#8b949e"
ACCENT_RED = "#f85149"
ACCENT_ORANGE = "#fb8f44"
ACCENT_BLUE = "#58a6ff"
ACCENT_GREEN = "#3fb950"

SEVERITY_COLORS = {
    "CRITICAL": "#f85149",
    "HIGH": "#fb8f44",
    "MEDIUM": "#d29922",
    "LOW": "#3fb950",
}

SOURCES_COLORS = {
    "SEMGREP": "#1f6feb",
    "ZAP": "#58a6ff",
    "TRIVY": "#3fb950",
    "GITLEAKS": "#f778ba",
    "SCORECARD": "#e3b341",
    "SIM": "#a371f7",
}

LABELS_PT = {
    "CRITICAL": "CRÍTICA",
    "HIGH": "ALTA",
    "MEDIUM": "MÉDIA",
    "LOW": "BAIXA",
}

SOURCES_PT = {
    "ZAP": "zap",
    "SEMGREP": "semgrep",
    "TRIVY": "trivy",
    "GITLEAKS": "gitleaks",
    "SCORECARD": "scorecard",
    "SIM": "sim",
}


def draw_card(fig, x, y, w, h, title):
    card = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.012,rounding_size=0.018",
        transform=fig.transFigure,
        facecolor=CARD,
        edgecolor=BORDER,
        linewidth=1.2,
        zorder=0,
    )
    fig.patches.append(card)
    fig.text(
        x + 0.02,
        y + h - 0.028,
        title,
        color=TEXT,
        fontsize=11,
        fontweight="bold",
        family="monospace",
        va="top",
        zorder=2,
    )


def get_column_names(conn, table="secops_events"):
    rows = conn.execute("PRAGMA table_info(secops_events)").fetchall()
    return {r[1] for r in rows}


def main():
    conn = sqlite3.connect(DB_FILE)
    cols = get_column_names(conn, "secops_events")

    total = conn.execute("SELECT COUNT(*) FROM secops_events").fetchone()[0]
    if total == 0:
        conn.close()
        print("Nenhum evento encontrado em secops_events.")
        return

    sev_rows = conn.execute(
        "SELECT UPPER(severity), COUNT(*) FROM secops_events GROUP BY UPPER(severity)"
    ).fetchall()
    src_rows = conn.execute(
        "SELECT UPPER(source), COUNT(*) FROM secops_events GROUP BY UPPER(source) ORDER BY COUNT(*) DESC"
    ).fetchall()

    cat_col = "category" if "category" in cols else None
    cat_rows = []
    if cat_col:
        cat_rows = conn.execute(
            "SELECT LOWER(category), COUNT(*) FROM secops_events "
            "GROUP BY LOWER(category) ORDER BY COUNT(*) DESC LIMIT 5"
        ).fetchall()

    msg_col = next((c for c in ("title", "message", "description", "summary") if c in cols), None)
    top_rows = []
    if msg_col:
        all_cols = [r[1] for r in conn.execute("PRAGMA table_info(secops_events)").fetchall()]
        raw_top = conn.execute(
            "SELECT rowid, * FROM secops_events WHERE UPPER(severity) IN ('CRITICAL', 'HIGH')"
        ).fetchall()
        parsed_top = []
        for r in raw_top:
            d = dict(zip(["_rowid"] + all_cols, r))
            rid = d.get("id", d.get("_rowid", 0))
            sev = str(d.get("severity", "")).upper()
            src = str(d.get("source", "")).lower()
            cat = str(d.get("category") or "-").lower()
            msg = d.get(msg_col, "")
            parsed_top.append((0 if sev == "CRITICAL" else 1, rid, (rid, sev, src, cat, msg)))
        parsed_top.sort(key=lambda x: (x[0], -int(x[1]) if str(x[1]).isdigit() else 0))
        top_rows = [item[2] for item in parsed_top[:5]]

    conn.close()

    sev_map = dict(sev_rows)
    crit_count = sev_map.get("CRITICAL", 0)
    high_count = sev_map.get("HIGH", 0)
    crit_high = crit_count + high_count

    if crit_count > 0:
        status_text, status_color = "STATUS: CRITICAL", ACCENT_RED
    elif high_count > 0:
        status_text, status_color = "STATUS: WARN", ACCENT_ORANGE
    else:
        status_text, status_color = "STATUS: OK", ACCENT_GREEN

    fig = plt.figure(figsize=(9, 9), dpi=120, facecolor=BG)

    hdr = FancyBboxPatch(
        (0.04, 0.875),
        0.92,
        0.085,
        boxstyle="round,pad=0.01,rounding_size=0.018",
        transform=fig.transFigure,
        facecolor=CARD,
        edgecolor=BORDER,
        linewidth=1.2,
    )
    fig.patches.append(hdr)
    fig.text(
        0.065,
        0.928,
        "BRIDGEUP-SEG // THREAT-LEDGER",
        color=TEXT,
        fontsize=16,
        fontweight="bold",
        family="monospace",
    )
    fig.text(
        0.065,
        0.892,
        f"TOTAL DE EVENTOS: {total}  •  CRÍTICOS / ALTOS: {crit_high}",
        color=MUTED,
        fontsize=10,
        family="monospace",
    )
    fig.text(
        0.935,
        0.918,
        status_text,
        color=status_color,
        fontsize=10,
        fontweight="bold",
        family="monospace",
        ha="right",
        bbox=dict(
            boxstyle="round,pad=0.35",
            facecolor="#0d1117",
            edgecolor=status_color,
            linewidth=1.0,
        ),
    )

    draw_card(fig, 0.04, 0.475, 0.44, 0.365, f"SEVERIDADE (TOTAL: {total})")
    draw_card(fig, 0.52, 0.475, 0.44, 0.365, "ORIGEM / SCANNER")
    draw_card(fig, 0.04, 0.085, 0.44, 0.355, "CATEGORIAS")
    draw_card(fig, 0.52, 0.085, 0.44, 0.355, "TOP CRITICAL / HIGH")

    order = ["CRITICAL", "HIGH", "MEDIUM", "LOW"]
    sevs = [s for s in order if s in sev_map]
    sev_labels = [LABELS_PT.get(s, s) for s in sevs][::-1]
    sev_counts = [sev_map[s] for s in sevs][::-1]
    sev_colors = [SEVERITY_COLORS.get(s, ACCENT_BLUE) for s in sevs][::-1]

    ax1 = fig.add_axes([0.14, 0.515, 0.31, 0.255], facecolor=CARD)
    bars1 = ax1.barh(sev_labels, sev_counts, color=sev_colors, height=0.52)
    ax1.set_xlim(0, max(sev_counts) * 1.42)
    ax1.tick_params(axis="y", colors=TEXT, labelsize=9.5)
    ax1.tick_params(axis="x", colors=MUTED, labelsize=8)
    for spine in ("top", "right", "bottom"):
        ax1.spines[spine].set_visible(False)
    ax1.spines["left"].set_color(BORDER)
    for bar in bars1:
        w = bar.get_width()
        pct = (w / total) * 100
        ax1.text(
            w + max(sev_counts) * 0.04,
            bar.get_y() + bar.get_height() / 2,
            f"{int(w)} ({pct:.0f}%)",
            va="center",
            color=TEXT,
            fontsize=9,
            fontweight="bold",
        )

    src_labels = [SOURCES_PT.get(s, s.lower()) for s, _ in src_rows]
    src_counts = [c for _, c in src_rows]
    src_colors = [SOURCES_COLORS.get(s, "#8b949e") for s, _ in src_rows]

    ax2 = fig.add_axes([0.55, 0.525, 0.38, 0.265], facecolor=CARD)
    wedges, _ = ax2.pie(
        src_counts,
        colors=src_colors,
        startangle=90,
        wedgeprops=dict(width=0.38, edgecolor=CARD, linewidth=2),
    )
    ax2.text(
        0,
        0,
        str(total),
        ha="center",
        va="center",
        color=TEXT,
        fontsize=18,
        fontweight="bold",
        family="monospace",
    )
    legend_labels = [
        f"{lbl}: {cnt} ({cnt / total * 100:.0f}%)" for lbl, cnt in zip(src_labels, src_counts)
    ]
    ax2.legend(
        wedges,
        legend_labels,
        loc="lower center",
        bbox_to_anchor=(0.5, -0.22),
        ncol=2,
        frameon=False,
        fontsize=8.5,
        labelcolor=TEXT,
    )

    ax3 = fig.add_axes([0.145, 0.125, 0.305, 0.245], facecolor=CARD)
    if cat_rows:
        cat_labels = [str(c) for c, _ in cat_rows][::-1]
        cat_counts = [n for _, n in cat_rows][::-1]
        bars3 = ax3.barh(cat_labels, cat_counts, color=ACCENT_BLUE, height=0.52)
        ax3.set_xlim(0, max(cat_counts) * 1.42)
        ax3.tick_params(axis="y", colors=TEXT, labelsize=9.5)
        ax3.tick_params(axis="x", colors=MUTED, labelsize=8)
        for spine in ("top", "right", "bottom"):
            ax3.spines[spine].set_visible(False)
        ax3.spines["left"].set_color(BORDER)
        for bar in bars3:
            w = bar.get_width()
            pct = (w / total) * 100
            ax3.text(
                w + max(cat_counts) * 0.04,
                bar.get_y() + bar.get_height() / 2,
                f"{int(w)} ({pct:.0f}%)",
                va="center",
                color=TEXT,
                fontsize=9,
                fontweight="bold",
            )
    else:
        ax3.axis("off")
        ax3.text(0.5, 0.5, "Sem coluna category", ha="center", va="center", color=MUTED, fontsize=9)

    y_pos = 0.365
    if top_rows:
        for rid, sev, src, cat, msg in top_rows:
            color = SEVERITY_COLORS.get(sev, ACCENT_RED)
            short_msg = str(msg)
            if len(short_msg) > 40:
                short_msg = short_msg[:37] + "..."
            fig.text(
                0.54,
                y_pos,
                sev,
                color=BG,
                fontsize=7.5,
                fontweight="bold",
                family="monospace",
                bbox=dict(boxstyle="round,pad=0.22", facecolor=color, edgecolor="none"),
            )
            fig.text(
                0.635, y_pos, f"#{rid} ({src}/{cat})", color=MUTED, fontsize=8, family="monospace"
            )
            fig.text(0.54, y_pos - 0.023, short_msg, color=TEXT, fontsize=8.2, family="monospace")
            y_pos -= 0.056
    else:
        fig.text(
            0.54, 0.25, "Nenhum achado CRITICAL/HIGH", color=MUTED, fontsize=9, family="monospace"
        )

    updated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    fig.text(
        0.5,
        0.032,
        f"SECOPS-LAB  •  BRIDGE-UP  •  THREAT-LEDGER  //  ATUALIZADO: {updated_at}",
        ha="center",
        va="center",
        color=MUTED,
        fontsize=8.2,
        family="monospace",
    )

    OUT_IMG.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(OUT_IMG, facecolor=BG, dpi=120)
    plt.close()
    print(f"Dashboard 2x2 salvo em: {OUT_IMG}")


if __name__ == "__main__":
    main()
