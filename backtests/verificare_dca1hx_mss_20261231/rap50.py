"""Raport pentru scara 50/50 (varianta noua a lui Mihai), alaturi de 30/30/40."""
import json
R = json.load(open("verificare_dca1hx_mss_50.json")); R0 = json.load(open("verificare_dca1hx_mss.json"))
op = lambda x: x and x.get("r") is not None and "deschis" in (x.get("why") or "").lower()
def tot(RR, key, closed):
    v = [r[key]["r"] for r in RR if r[key] and r[key].get("r") is not None and (not closed or not op(r[key]))]
    return len(v), sum(v)
f = lambda x: "—" if not x or x.get("r") is None else f"{x['r']:+.2f}"
out = ["# Verificare DCA1HX contra varianta MSS a lui Mihai cu DOUĂ intrări (50% la 0,618, 50% la 0,786), 31 dec. 2026", "",
       "**Atenție: verificare pe aceleași date, NU dovadă.** Aceleași 71 de setup-uri reconstruite, aceeași metodă și aceleași costuri ca în `raport-verificare-dca1hx-mss.md`. Se schimbă doar scara: fără 0,886.", "",
       "## Totaluri (bani pe risc total alocat)", "", "| | Tranz. | Total | Închise: tranz. | Închise: total |", "|---|---|---|---|---|"]
for RR, k, name in [(R, "lane", "Lane DCA1HX"), (R0, "mihai_b", "Mihai 30/30/40, trailing b (pentru comparație)")] + [(R, "mihai_" + m, f"Mihai 50/50, trailing {m}") for m in "abcd"]:
    n, s = tot(RR, k, False); n2, s2 = tot(RR, k, True)
    out.append(f"| {name} | {n} | {s:+.2f} | {n2} | {s2:+.2f} |")
out += ["", "## Pe setup", "", "| Monedă | Armare (UTC) | Sens | Lane | Mihai a | Mihai b | Mihai c | Mihai d | Ieșire (b) |", "|---|---|---|---|---|---|---|---|---|"]
for r in R:
    out.append(f"| {r['sym']} | {r['t']} | {r['dir']} | {f(r['lane'])} | {f(r['mihai_a'])} | {f(r['mihai_b'])} | {f(r['mihai_c'])} | {f(r['mihai_d'])} | {r['mihai_b'].get('why')} |")
open("raport-verificare-dca1hx-mss-50.md", "w", encoding="utf8").write("\n".join(out) + "\n"); print("\n".join(out[5:13]))
