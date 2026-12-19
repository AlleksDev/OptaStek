import base64
import io
import math

COLORS = ["#ff5e3a", "#38bdf8", "#10b981"]


def graficar_radar_top_3_b64(top_3):
    try:
        import numpy as np
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        variables = [
            "Compatibilidad",
            "Popularidad",
            "Mantenimiento",
            "Tendencia",
            "Talento",
            "Coincidencia Req.",
            "Seguridad",
        ]
        num_vars = len(variables)
        angulos = np.linspace(0, 2 * np.pi, num_vars, endpoint=False).tolist()
        angulos += angulos[:1]

        fig, ax = plt.subplots(figsize=(7, 7), subplot_kw=dict(polar=True), facecolor="#11131a")
        ax.set_facecolor("#11131a")

        for idx, ind in enumerate(top_3):
            valores = [
                ind.compatibilidad,
                ind.popularidad,
                ind.mantenimiento,
                ind.tendencia,
                ind.talento,
                ind.coincidencia_req,
                ind.seguridad,
            ]
            valores += valores[:1]
            color = COLORS[idx % len(COLORS)]
            ax.plot(angulos, valores, "o-", linewidth=2.4, label=f"Top {idx + 1} ({ind.aptitud:.3f})", color=color)
            ax.fill(angulos, valores, alpha=0.16, color=color)

        ax.set_theta_offset(np.pi / 2)
        ax.set_theta_direction(-1)
        ax.set_thetagrids(np.degrees(angulos[:-1]), variables, fontsize=10, color="#cbd5e1")
        ax.set_ylim(0, 1)
        ax.grid(True, linewidth=0.8, color="#334155")
        ax.tick_params(colors="#94a3b8")
        for spine in ax.spines.values():
            spine.set_color("#334155")

        plt.title("Comparativa Multidimensional Top 3", size=13, fontweight="bold", pad=20, color="#f8fafc")
        plt.legend(
            loc="upper right",
            bbox_to_anchor=(1.28, 1.12),
            fontsize=9.5,
            facecolor="#1e2230",
            edgecolor="#334155",
            labelcolor="#f8fafc",
        )
        plt.tight_layout()
        return _fig_to_base64(fig, plt)
    except Exception:
        return ""


def graficar_aptitudes_b64(historial):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        generaciones = [h["generacion"] for h in historial]
        mejores = [h["mejor_aptitud"] for h in historial]
        promedios = [h["promedio"] for h in historial]

        fig, ax = plt.subplots(figsize=(10, 5.2), facecolor="#11131a")
        ax.set_facecolor("#171a24")

        ax.plot(generaciones, mejores, "o-", linewidth=2.4, markersize=4.5, label="Mejor Aptitud", color="#ff5e3a")
        ax.plot(generaciones, promedios, "s--", linewidth=2.0, markersize=3.5, label="Promedio Población", color="#38bdf8")

        ax.set_xlabel("Generación", fontsize=11, fontweight="bold", color="#cbd5e1")
        ax.set_ylabel("Aptitud", fontsize=11, fontweight="bold", color="#cbd5e1")
        ax.set_title("Convergencia Evolutiva del Stack Tecnológico", fontsize=13, fontweight="bold", pad=14, color="#f8fafc")
        ax.legend(fontsize=10, loc="lower right", facecolor="#1e2230", edgecolor="#334155", labelcolor="#f8fafc")
        ax.grid(True, alpha=0.25, linewidth=0.8, color="#334155")
        ax.tick_params(colors="#94a3b8")
        for spine in ax.spines.values():
            spine.set_color("#334155")

        plt.tight_layout()
        return _fig_to_base64(fig, plt)
    except Exception:
        return ""


def _fig_to_base64(fig, plt):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=120, bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return base64.b64encode(buf.getvalue()).decode("utf-8")
