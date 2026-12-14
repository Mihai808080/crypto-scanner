"""Măsurare v2: posterior bayesian per playbook + sizing proporțional cu evidența.

Estimandul primar e expectancy-ul în R net per playbook, cu incertitudine.
În locul unui verdict binar unic, capitalul se expune proporțional cu
dovezile acumulate (masurare-v2 §1.2): prior sceptic N(0, 0,15R), actualizat
după fiecare trade rezolvat, cu clustering pe bară reflectat în varianța
efectivă (trade-urile aceleiași bare nu sunt observații independente).

Formule (documentate aici ca să poată fi auditate):
- medie eșantion m, varianță eșantion s² (ddof=1);
- varianța cluster-robust CR1 a mediei: clustere g după bar_ts,
  u_g = Σ_{i∈g}(r_i − m), Var = [G/(G−1)] · Σu_g² / n²;
  cu un singur cluster varianța cluster e nedefinită → cădem pe varianța
  naivă s²/n, marcat prin cluster_fallback=True;
- n_efectiv = s²/Var (câți trade-uri independente ar da aceeași precizie),
  plafonat la n (nu pretindem mai multă informație decât trade-uri);
- posterior normal-normal: post_var = 1/(1/prior_var + n_ef/s²),
  post_mean = post_var · (prior_mean/prior_var + n_ef·m/s²);
- p_edge = P(edge>0) = Φ(post_mean/post_sd), via math.erf.
"""

import math

PRIOR_SD = 0.15
SIZING_CAP = 0.005     # plafon risc per trade: 0,5% (decizia lui Mihai)
PAUSE_P_EDGE = 0.6     # pauză dacă P(edge>0) < 0,6 ...
PAUSE_MIN_N = 30       # ... după cel puțin 30 de trade-uri


def _phi(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


class PlaybookPosterior:
    """Posterior sceptic asupra expectancy-ului (R net) al unui playbook."""

    def __init__(self, prior_mean=0.0, prior_sd=PRIOR_SD):
        self.prior_mean = prior_mean
        self.prior_sd = prior_sd
        self._trades = []          # [(bar_ts, r)]
        self.n = 0
        self.mean_r = 0.0
        self.post_mean = prior_mean
        self.post_sd = prior_sd
        self.p_edge = _phi(prior_mean / prior_sd)
        self.n_eff = 0.0
        self.cluster_fallback = False

    def update(self, trades):
        """Adaugă trade-uri rezolvate [(bar_ts, r), ...] și recalculează."""
        self._trades.extend(trades)
        self._recompute()
        return self

    def _recompute(self):
        rs = [r for _, r in self._trades]
        n = len(rs)
        self.n = n
        if n == 0:
            self.mean_r = 0.0
            self.post_mean, self.post_sd = self.prior_mean, self.prior_sd
            self.p_edge = _phi(self.post_mean / self.post_sd)
            self.n_eff = 0.0
            return
        m = sum(rs) / n
        self.mean_r = m
        prior_var = self.prior_sd ** 2
        if n == 1:
            # Un singur trade: varianța eșantionului e nedefinită; folosim
            # prior_var ca varianță de observație presupusă (documentat).
            obs_var = prior_var
            n_eff = 1.0
            self.cluster_fallback = True
        else:
            s2 = sum((r - m) ** 2 for r in rs) / (n - 1)
            if s2 <= 0:
                s2 = prior_var  # gardă anti-degenerare (varianță zero)
            clusters = {}
            for ts, r in self._trades:
                clusters.setdefault(ts, []).append(r)
            g = len(clusters)
            if g < 2:
                var_mean = s2 / n
                self.cluster_fallback = True
            else:
                ss = sum(sum(r - m for r in vals) ** 2 for vals in clusters.values())
                var_mean = (g / (g - 1)) * ss / (n ** 2)
                self.cluster_fallback = False
            if var_mean <= 0:
                var_mean = s2 / n
            obs_var = s2
            n_eff = min(float(n), max(1.0, s2 / var_mean))
        self.n_eff = n_eff
        post_var = 1 / (1 / prior_var + n_eff / obs_var)
        self.post_mean = post_var * (self.prior_mean / prior_var + n_eff * m / obs_var)
        self.post_sd = math.sqrt(post_var)
        self.p_edge = _phi(self.post_mean / self.post_sd)


def sizing_fraction(posterior, cap=SIZING_CAP):
    """Fracțiunea de risc per trade, proporțională cu evidența, plafonată.

    0 dacă posteriorul nu e pozitiv; altfel cap × min(1, post_mean/0,15)
    × (2·p_edge − 1): crește cu mărimea edge-ului estimat ȘI cu încrederea
    (p_edge), plafonat la cap (0,5%). Fără evidență (prior), sizing = 0.
    """
    if posterior.post_mean <= 0:
        return 0.0
    return cap * min(1.0, posterior.post_mean / PRIOR_SD) * max(0.0, 2 * posterior.p_edge - 1)


def paused(posterior):
    """Regula de pauză pre-angajată: P(edge>0)<0,6 după >=30 de trade-uri."""
    return posterior.n >= PAUSE_MIN_N and posterior.p_edge < PAUSE_P_EDGE


def shrink_cell(cell_mean, cell_n, playbook_mean, k=20):
    """Shrinkage ierarhic: celulele cu puține date sunt trase spre media playbook-ului."""
    return (cell_n * cell_mean + k * playbook_mean) / (cell_n + k)


def report(posterior, band):
    """Raport per playbook; band ∈ {exploratory, confirmatory} (etichetat, nu amestecat)."""
    if band not in ("exploratory", "confirmatory"):
        raise ValueError(f"band necunoscut: {band}")
    return {
        "n": posterior.n,
        "mean_r": posterior.mean_r,
        "post_mean": posterior.post_mean,
        "post_sd": posterior.post_sd,
        "p_edge": posterior.p_edge,
        "sizing_pct": sizing_fraction(posterior) * 100,
        "paused": paused(posterior),
        "band": band,
    }


PROMOTE_MIN_N = 50       # PB6 lane exploratoriu: poarta de promovare pre-angajată
PROMOTE_P_EDGE = 0.90


def promotion_status(posterior):
    """Starea porților forward pre-angajate (brief PB6-live).

    - "pause": P(edge>0) < 0,6 la n >= 30 (regula de pauză, `paused`);
    - "candidate": n >= 50 ȘI P(edge>0) >= 0,90 ȘI expectancy > 0 — doar
      CANDIDAT: sizingul rămâne 0 până decide Mihai (confirmatoriu, <= 0,5%);
    - "accumulating": altfel.
    Pauza are prioritate. Expectancy = media R net observată.
    """
    if paused(posterior):
        return "pause"
    if (posterior.n >= PROMOTE_MIN_N and posterior.p_edge >= PROMOTE_P_EDGE
            and posterior.mean_r > 0):
        return "candidate"
    return "accumulating"
