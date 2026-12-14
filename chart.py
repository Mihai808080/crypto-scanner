"""Grafice PNG pentru alertele PB6 (decizia lui Mihai, 2026-12-14).

Desenează lumânările 4h cu canalul Donchian 20, EMA200, canalul de
ieșire 10, intrarea, SL-ul și reperele R — aceeași imagine ca în
explicația livrată lui Mihai. Randarea eșuează grațios: apelantul
trimite alerta text dacă graficul nu se poate desena.
"""
import io
import logging
from datetime import datetime, timezone

log = logging.getLogger(__name__)


def _fmt(v):
    return f"{v:,.4g}"


def render_pb6_chart(bars, row, kind="entry"):
    """PNG (bytes) cu trade-ul PB6 pe barele 4h `bars` (doar închise).

    `kind`: "entry" (semnal proaspăt) sau "exit" (rând rezolvat, cu
    marcajul ieșirii). Returnează None la orice eșec de randare.
    """
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from matplotlib.patches import Rectangle

        from backtests.pb6 import signals as pb6s

        sym, d = row["sym"], row["dir"]
        bar_ts = int(row["barTs"])
        sig_i = next((k for k, b in enumerate(bars) if b["t"] == bar_ts), None)
        if sig_i is None or sig_i < 30:
            return None
        ema200, _ = pb6s.indicators(bars)
        entry = row.get("entryExec") or row["entryRef"]
        stop = row["invalidare"]
        risk = abs(entry - stop) or 1e-9
        exit_i = None
        if kind == "exit" and row.get("exitTs"):
            exit_i = next((k for k, b in enumerate(bars)
                           if b["t"] <= row["exitTs"] <= b["t"] + pb6s.H4_MS), None)
        lo = max(0, sig_i - 45)
        hi = min(len(bars), (exit_i + 8) if exit_i is not None else sig_i + 6)
        W = bars[lo:hi]
        xs = list(range(len(W)))
        ei = sig_i + 1 - lo

        fig, ax = plt.subplots(figsize=(11, 6), dpi=130)
        fig.patch.set_facecolor("#101418")
        ax.set_facecolor("#101418")
        ch_hi = [max(b["h"] for b in bars[max(0, lo + k - 20):lo + k]) if lo + k >= 20 else None for k in xs]
        ch_lo = [min(b["l"] for b in bars[max(0, lo + k - 20):lo + k]) if lo + k >= 20 else None for k in xs]
        ax.plot(xs, ch_hi, color="#4da3ff", lw=1.0, alpha=.85, label="Canal Donchian 20")
        ax.plot(xs, ch_lo, color="#4da3ff", lw=1.0, alpha=.85)
        ax.fill_between(xs, [v or 0 for v in ch_lo], [v or 0 for v in ch_hi],
                        color="#4da3ff", alpha=.07)
        ax.plot(xs, [ema200[lo + k] for k in xs], color="#ffb84d", lw=1.2, label="EMA200")
        exc = []
        for k in xs:
            seg = bars[max(0, lo + k - 10):lo + k]
            exc.append((min(b["l"] for b in seg) if d == 1 else max(b["h"] for b in seg)) if seg else None)
        ax.plot(xs, exc, color="#c77dff", lw=1.0, label="Canal ieșire 10")
        for k, b in enumerate(W):
            col = "#2ecc71" if b["c"] >= b["o"] else "#e74c3c"
            ax.plot([k, k], [b["l"], b["h"]], color=col, lw=.8)
            ax.add_patch(Rectangle((k - .35, min(b["o"], b["c"])), .7,
                                   max(abs(b["c"] - b["o"]), 1e-9), color=col))
        xend = (exit_i - lo) if exit_i is not None else len(W) - 1
        ax.scatter([ei], [entry], s=120, marker="v" if d == -1 else "^",
                   color="#ffd93d", zorder=6, edgecolors="black")
        ax.annotate(f"INTRARE {'SHORT' if d == -1 else 'LONG'} {_fmt(entry)}", (ei, entry),
                    xytext=(ei + 1.5, entry + risk * .5), color="#ffd93d", fontsize=9,
                    arrowprops=dict(arrowstyle="->", color="#ffd93d"))
        ax.hlines(stop, ei, xend, color="#e74c3c", lw=1.5)
        ax.text(xend + .3, stop, f"SL {_fmt(stop)}", color="#e74c3c", fontsize=9, va="center")
        for m in (1, 2, 3):
            lvl = entry + d * m * risk
            ax.hlines(lvl, ei, xend, color="#2ecc71", lw=.9, ls="--", alpha=.7)
            ax.text(xend + .3, lvl, f"+{m}R {_fmt(lvl)}", color="#2ecc71", fontsize=9, va="center")
        if exit_i is not None and row.get("exitPx") is not None:
            xi = exit_i - lo
            r = row.get("rMultiple") or 0.0
            ax.scatter([xi], [row["exitPx"]], s=120, marker="o", color="#c77dff",
                       zorder=6, edgecolors="black")
            ax.annotate(f"IEȘIRE {row.get('exitReason')} {_fmt(row['exitPx'])} ({r:+.2f}R)",
                        (xi, row["exitPx"]), xytext=(xi - 15, row["exitPx"] - risk * .8),
                        color="#c77dff", fontsize=9,
                        arrowprops=dict(arrowstyle="->", color="#c77dff"))
        dt = lambda t: datetime.fromtimestamp(t / 1000, timezone.utc).strftime("%d %b")
        ax.set_xticks(xs[::10])
        ax.set_xticklabels([dt(W[k]["t"]) for k in xs[::10]], color="#ccc")
        ax.tick_params(colors="#ccc")
        for s in ax.spines.values():
            s.set_color("#444")
        ax.grid(color="#2a3138", lw=.5)
        when = dt(bars[sig_i]["t"])
        ax.set_title(f"{row.get('playbook', 'PB6')} EXPLORATORIU — {sym} {'SHORT' if d == -1 else 'LONG'} · semnal {when} (4h)\n"
                     "Strategie nevalidată, pe hârtie (sizing 0)", color="white", fontsize=11)
        ax.legend(loc="lower left", fontsize=8.5, facecolor="#1a2027", labelcolor="#ddd")
        ax.set_xlim(-1, len(W) + 6)
        buf = io.BytesIO()
        fig.savefig(buf, format="png", facecolor=fig.get_facecolor(), bbox_inches="tight")
        plt.close(fig)
        return buf.getvalue()
    except Exception as e:
        log.warning(f"Grafic PB6 eșuat ({e}) — alerta pleacă doar text")
        return None
