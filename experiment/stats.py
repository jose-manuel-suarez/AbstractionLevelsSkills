from __future__ import annotations

import math
import random
from typing import Any, Dict, List, Optional, Sequence, Tuple

from experiment import util

ZERO_EPS = 1e-12


def _betacf(a: float, b: float, x: float) -> float:
    max_iter = 200
    eps = 3.0e-14
    fpmin = 1.0e-300
    qab = a + b
    qap = a + 1.0
    qam = a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < fpmin:
        d = fpmin
    d = 1.0 / d
    h = d
    for m in range(1, max_iter + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def betainc(a: float, b: float, x: float) -> float:
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    ln_bt = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log1p(-x)
    bt = math.exp(ln_bt)
    if x < (a + 1.0) / (a + b + 2.0):
        return max(0.0, min(1.0, bt * _betacf(a, b, x) / a))
    return max(0.0, min(1.0, 1.0 - bt * _betacf(b, a, 1.0 - x) / b))


def normal_cdf(z: float) -> float:
    return 0.5 * math.erfc(-z / math.sqrt(2.0))


def normal_sf(z: float) -> float:
    return 0.5 * math.erfc(z / math.sqrt(2.0))


def normal_ppf(p: float) -> float:
    if p <= 0.0:
        return -math.inf
    if p >= 1.0:
        return math.inf
    a = [-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02, 1.383577518672690e+02, -3.066479806614716e+01, 2.506628277459239e+00]
    b = [-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02, 6.680131188771972e+01, -1.328068155288572e+01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00, -2.549732539343734e+00, 4.374664141464968e+00, 2.938163982698783e+00]
    d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00, 3.754408661907416e+00]
    plow = 0.02425
    phigh = 1.0 - plow
    if p < plow:
        q = math.sqrt(-2.0 * math.log(p))
        x = (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1.0)
    elif p <= phigh:
        q = p - 0.5
        r = q * q
        x = (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1.0)
    else:
        q = math.sqrt(-2.0 * math.log1p(-p))
        x = -(((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1.0)
    for _ in range(2):
        err = normal_cdf(x) - p
        u = err * math.sqrt(2.0 * math.pi) * math.exp(x * x / 2.0)
        x = x - u / (1.0 + x * u / 2.0)
    return x


def student_t_cdf(t: float, df: float) -> float:
    if df <= 0:
        return float("nan")
    if math.isnan(t):
        return float("nan")
    if t == 0.0:
        return 0.5
    x = df / (df + t * t)
    ib = betainc(0.5 * df, 0.5, x)
    return 1.0 - 0.5 * ib if t > 0 else 0.5 * ib


def student_t_ppf(p: float, df: float) -> float:
    if p <= 0.0:
        return -math.inf
    if p >= 1.0:
        return math.inf
    lo = -1.0e6
    hi = 1.0e6
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if student_t_cdf(mid, df) < p:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def rankdata(xs: Sequence[float]) -> List[float]:
    n = len(xs)
    order = sorted(range(n), key=lambda i: xs[i])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i + 1
        while j < n and xs[order[j]] == xs[order[i]]:
            j += 1
        avg = 0.5 * ((i + 1) + j)
        for k in range(i, j):
            ranks[order[k]] = avg
        i = j
    return ranks


def _tie_sizes(abs_vals: Sequence[float]) -> List[int]:
    s = sorted(abs_vals)
    sizes: List[int] = []
    i = 0
    while i < len(s):
        j = i + 1
        while j < len(s) and s[j] == s[i]:
            j += 1
        sizes.append(j - i)
        i = j
    return sizes


def wilcoxon_signed_rank(diffs: Sequence[float]) -> Dict[str, Any]:
    nz = [float(d) for d in diffs if abs(d) > ZERO_EPS]
    n_eff = len(nz)
    med_diff = util.median(diffs)
    out: Dict[str, Any] = {
        "n_pairs_total": len(diffs),
        "n_eff_nonzero": n_eff,
        "median_diff": med_diff,
    }
    if n_eff == 0:
        out.update({
            "W_plus": 0.0,
            "W_minus": 0.0,
            "W_stat": 0.0,
            "p_exact": 1.0 if diffs else None,
            "p_normal": 1.0 if diffs else None,
            "rank_biserial": 0.0,
            "hodges_lehmann": 0.0,
        })
        return out

    abs_vals = [abs(d) for d in nz]
    ranks = rankdata(abs_vals)
    r2 = [int(round(r * 2.0)) for r in ranks]
    w_plus2 = sum(r2[i] for i in range(n_eff) if nz[i] > 0)
    w_minus2 = sum(r2) - w_plus2
    w_plus = w_plus2 / 2.0
    w_minus = w_minus2 / 2.0

    total_sum = sum(r2)
    dp = [0] * (total_sum + 1)
    dp[0] = 1
    current_max = 0
    for r in r2:
        current_max += r
        for s in range(current_max - r, -1, -1):
            if dp[s]:
                dp[s + r] += dp[s]
    total_subsets = float(2 ** n_eff)
    p_le = sum(dp[:w_plus2 + 1]) / total_subsets
    p_ge = sum(dp[w_plus2:]) / total_subsets
    p_exact = min(1.0, 2.0 * min(p_le, p_ge))

    mu = n_eff * (n_eff + 1) / 4.0
    tie_sum = sum(t ** 3 - t for t in _tie_sizes(abs_vals))
    var = (n_eff * (n_eff + 1) * (2 * n_eff + 1) - tie_sum / 2.0) / 24.0
    if var > 0:
        z = max(0.0, abs(w_plus - mu) - 0.5) / math.sqrt(var)
        p_norm = math.erfc(z / math.sqrt(2.0))
    else:
        p_norm = 1.0

    walsh: List[float] = []
    for i in range(n_eff):
        di = nz[i]
        for j in range(i, n_eff):
            walsh.append(0.5 * (di + nz[j]))
    hl = util.median(walsh)
    rb = (w_plus - w_minus) / (n_eff * (n_eff + 1) / 2.0)

    out.update({
        "W_plus": w_plus,
        "W_minus": w_minus,
        "W_stat": min(w_plus, w_minus),
        "p_exact": p_exact,
        "p_normal": p_norm,
        "rank_biserial": rb,
        "hodges_lehmann": hl,
    })
    return out


def paired_t_test(diffs: Sequence[float]) -> Dict[str, Any]:
    n = len(diffs)
    m = util.mean(diffs)
    sd = util.sample_sd(diffs)
    out: Dict[str, Any] = {"n": n, "mean_diff": m, "sd_diff": sd}
    if n < 2:
        out.update({"t": None, "df": max(0, n - 1), "p": None, "ci95_low": None, "ci95_high": None, "cohen_dz": None})
        return out
    se = sd / math.sqrt(n)
    if se == 0.0:
        t_val = 0.0 if abs(m) <= ZERO_EPS else (math.inf if m > 0 else -math.inf)
        p_val = 1.0 if abs(m) <= ZERO_EPS else 0.0
        lo_ci = hi_ci = m
        dz = 0.0 if abs(m) <= ZERO_EPS else math.copysign(math.inf, m)
    else:
        t_val = m / se
        df = n - 1
        p_val = max(0.0, min(1.0, betainc(0.5 * df, 0.5, df / (df + t_val * t_val))))
        tcrit = student_t_ppf(0.975, df)
        lo_ci = m - tcrit * se
        hi_ci = m + tcrit * se
        dz = m / sd
    out.update({"t": t_val, "df": n - 1, "p": p_val, "ci95_low": lo_ci, "ci95_high": hi_ci, "cohen_dz": dz})
    return out


def signflip_permutation(diffs: Sequence[float], seed: int = 0, n_mc: int = 20000, exact_limit: int = 18) -> Dict[str, Any]:
    n = len(diffs)
    if n == 0:
        return {"method": "none", "n_permutations": 0, "p": None, "stat_mean_diff": 0.0}
    obs = abs(util.mean(diffs))
    if n <= exact_limit:
        sums = [0.0]
        for d in diffs:
            sums = sums + [s + d for s in sums]
        count = 0
        inv_n = 1.0 / n
        threshold = obs - 1e-12
        for s in sums:
            if abs(s) * inv_n >= threshold:
                count += 1
        total = 2 ** n
        return {"method": "exact", "n_permutations": total, "p": count / float(total), "stat_mean_diff": util.mean(diffs)}
    rng = random.Random(seed)
    count = 0
    threshold = obs - 1e-12
    inv_n = 1.0 / n
    for _ in range(n_mc):
        s = 0.0
        for d in diffs:
            s += d if rng.random() < 0.5 else -d
        if abs(s) * inv_n >= threshold:
            count += 1
    return {"method": "monte_carlo", "n_permutations": n_mc, "p": (count + 1) / float(n_mc + 1), "stat_mean_diff": util.mean(diffs)}


def bootstrap_paired_ci(diffs: Sequence[float], seed: int = 0, n_boot: int = 10000, alpha: float = 0.05) -> Dict[str, Any]:
    n = len(diffs)
    if n == 0:
        return {"mean_ci95_low": None, "mean_ci95_high": None, "median_ci95_low": None, "median_ci95_high": None, "n_boot": 0}
    if n == 1:
        v = diffs[0]
        return {"mean_ci95_low": v, "mean_ci95_high": v, "median_ci95_low": v, "median_ci95_high": v, "n_boot": n_boot}
    rng = random.Random(seed)
    means: List[float] = []
    medians: List[float] = []
    idx_pool = list(range(n))
    for _ in range(n_boot):
        sample = [diffs[i] for i in rng.choices(idx_pool, k=n)]
        means.append(util.mean(sample))
        medians.append(util.median(sample))
    lo_q = alpha / 2.0
    hi_q = 1.0 - alpha / 2.0
    return {
        "mean_ci95_low": util.quantile(means, lo_q),
        "mean_ci95_high": util.quantile(means, hi_q),
        "median_ci95_low": util.quantile(medians, lo_q),
        "median_ci95_high": util.quantile(medians, hi_q),
        "n_boot": n_boot,
    }


def descriptive(xs: Sequence[float], seed: int = 0, n_boot: int = 5000) -> Dict[str, Any]:
    vals = [float(x) for x in xs]
    n = len(vals)
    if n == 0:
        return {
            "n": 0, "mean": None, "sd": None, "median": None, "q1": None, "q3": None, "iqr": None,
            "min": None, "max": None, "ci95_mean_low": None, "ci95_mean_high": None,
            "ci95_median_low": None, "ci95_median_high": None,
        }
    m = util.mean(vals)
    sd = util.sample_sd(vals)
    q1 = util.quantile(vals, 0.25)
    q3 = util.quantile(vals, 0.75)
    if n >= 2 and sd > 0:
        tcrit = student_t_ppf(0.975, n - 1)
        se = sd / math.sqrt(n)
        ci_lo = m - tcrit * se
        ci_hi = m + tcrit * se
    else:
        ci_lo = ci_hi = m
    rng = random.Random(seed)
    med_boot = [util.median([vals[i] for i in rng.choices(range(n), k=n)]) for _ in range(n_boot)] if n >= 2 else [vals[0]]
    return {
        "n": n,
        "mean": m,
        "sd": sd,
        "median": util.median(vals),
        "q1": q1,
        "q3": q3,
        "iqr": q3 - q1,
        "min": min(vals),
        "max": max(vals),
        "ci95_mean_low": ci_lo,
        "ci95_mean_high": ci_hi,
        "ci95_median_low": util.quantile(med_boot, 0.025),
        "ci95_median_high": util.quantile(med_boot, 0.975),
    }


def holm_adjust(pvals: Sequence[Optional[float]]) -> List[Optional[float]]:
    indexed = [(i, p) for i, p in enumerate(pvals) if p is not None]
    m = len(indexed)
    out: List[Optional[float]] = [None] * len(pvals)
    if m == 0:
        return out
    indexed.sort(key=lambda t: t[1])
    running = 0.0
    for rank_i, (orig_i, p) in enumerate(indexed):
        adj = min(1.0, (m - rank_i) * float(p))
        running = max(running, adj)
        out[orig_i] = min(1.0, running)
    return out


def bh_adjust(pvals: Sequence[Optional[float]]) -> List[Optional[float]]:
    indexed = [(i, float(p)) for i, p in enumerate(pvals) if p is not None]
    m = len(indexed)
    out: List[Optional[float]] = [None] * len(pvals)
    if m == 0:
        return out
    indexed.sort(key=lambda t: t[1], reverse=True)
    running = 1.0
    for rank_from_top, (orig_i, p) in enumerate(indexed):
        rank_asc = m - rank_from_top
        q = min(1.0, p * m / rank_asc)
        running = min(running, q)
        out[orig_i] = running
    return out


def mcnemar_exact(b: int, c: int) -> Dict[str, Any]:
    n_disc = int(b) + int(c)
    if n_disc == 0:
        return {"b": b, "c": c, "n_discordant": 0, "p_exact": 1.0}
    k = min(int(b), int(c))
    tail = sum(math.comb(n_disc, i) for i in range(k + 1)) / float(2 ** n_disc)
    return {"b": b, "c": c, "n_discordant": n_disc, "p_exact": min(1.0, 2.0 * tail)}


def _logcomb(n: int, k: int) -> float:
    if k < 0 or k > n or n < 0:
        return -math.inf
    if n <= 500:
        return math.log(math.comb(n, k))
    return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)


def fisher_exact_2x2(a: int, b: int, c: int, d: int) -> Dict[str, Any]:
    a, b, c, d = int(a), int(b), int(c), int(d)
    n = a + b + c + d
    r1 = a + b
    r2 = c + d
    c1 = a + c
    if n == 0:
        return {"a": a, "b": b, "c": c, "d": d, "odds_ratio": None, "p_exact": 1.0}
    denom_log = _logcomb(n, c1)
    lo = max(0, c1 - r2)
    hi = min(r1, c1)

    def logpmf(x: int) -> float:
        return _logcomb(r1, x) + _logcomb(r2, c1 - x) - denom_log

    lp_obs = logpmf(a)
    p_log_terms = [logpmf(x) for x in range(lo, hi + 1) if logpmf(x) <= lp_obs + 1e-7]
    m_lp = max(p_log_terms)
    p_exact = min(1.0, math.exp(m_lp) * sum(math.exp(lp - m_lp) for lp in p_log_terms))
    if b == 0 and c == 0:
        or_val: Optional[float] = None if a == 0 or d == 0 else 1.0
        if a > 0 and d > 0:
            or_val = math.inf
    elif b == 0 or c == 0:
        or_val = math.inf if (b == 0 and a > 0 and d > 0) else (0.0 if c == 0 else None)
        if b == 0 and c > 0:
            or_val = math.inf
        elif c == 0 and b > 0:
            or_val = 0.0
    else:
        or_val = (a * d) / float(b * c)
    p1 = a / float(r1) if r1 else None
    p2 = c / float(r2) if r2 else None
    return {
        "a": a, "b": b, "c": c, "d": d,
        "prop_group1": p1, "prop_group2": p2,
        "prop_diff": (p1 - p2) if (p1 is not None and p2 is not None) else None,
        "odds_ratio": or_val,
        "p_exact": p_exact,
    }


def mann_whitney_u(x: Sequence[float], y: Sequence[float]) -> Dict[str, Any]:
    x = [float(v) for v in x]
    y = [float(v) for v in y]
    n1, n2 = len(x), len(y)
    if n1 == 0 or n2 == 0:
        return {"n1": n1, "n2": n2, "U": None, "p_approx": None, "cliffs_delta": None}
    combined = x + y
    ranks = rankdata(combined)
    r1 = sum(ranks[:n1])
    u1 = r1 - n1 * (n1 + 1) / 2.0
    u2 = n1 * n2 - u1
    mu = n1 * n2 / 2.0
    n = n1 + n2
    tie_sum = sum(t ** 3 - t for t in _tie_sizes(combined))
    var = n1 * n2 / 12.0 * ((n + 1) - tie_sum / float(n * (n - 1))) if n > 1 else 0.0
    if var > 0:
        z = max(0.0, abs(u1 - mu) - 0.5) / math.sqrt(var)
        p = math.erfc(z / math.sqrt(2.0))
    else:
        p = 1.0
    greater = 0
    less = 0
    for xi in x:
        for yi in y:
            if xi > yi:
                greater += 1
            elif xi < yi:
                less += 1
    delta = (greater - less) / float(n1 * n2)
    return {"n1": n1, "n2": n2, "U": min(u1, u2), "U1": u1, "p_approx": p, "cliffs_delta": delta}


def pearsonr(x: Sequence[float], y: Sequence[float]) -> Dict[str, Any]:
    n = len(x)
    if n != len(y) or n < 3:
        return {"n": n, "r": None, "p": None}
    mx, my = util.mean(x), util.mean(y)
    sxx = sum((v - mx) ** 2 for v in x)
    syy = sum((v - my) ** 2 for v in y)
    if sxx <= 0 or syy <= 0:
        return {"n": n, "r": None, "p": None}
    cov = sum((x[i] - mx) * (y[i] - my) for i in range(n))
    r = max(-1.0, min(1.0, cov / math.sqrt(sxx * syy)))
    df = n - 2
    if abs(r) >= 1.0 - 1e-15:
        p = 0.0
    else:
        t = r * math.sqrt(df / max(1e-30, 1.0 - r * r))
        p = 1.0 - student_t_cdf(abs(t), df) + student_t_cdf(-abs(t), df)
        p = max(0.0, min(1.0, 2.0 * (1.0 - student_t_cdf(abs(t), df))))
    return {"n": n, "r": r, "p": p}


def spearmanr(x: Sequence[float], y: Sequence[float]) -> Dict[str, Any]:
    if len(x) != len(y) or len(x) < 3:
        return {"n": min(len(x), len(y)), "rho": None, "p_approx": None}
    rx = rankdata(x)
    ry = rankdata(y)
    pr = pearsonr(rx, ry)
    return {"n": pr["n"], "rho": pr["r"], "p_approx": pr["p"]}


def paired_full_analysis(diffs: Sequence[float], seed: int = 0) -> Dict[str, Any]:
    diffs_f = [float(d) for d in diffs]
    wil = wilcoxon_signed_rank(diffs_f)
    tt = paired_t_test(diffs_f)
    perm = signflip_permutation(diffs_f, seed=seed)
    boot = bootstrap_paired_ci(diffs_f, seed=seed)
    desc = descriptive(diffs_f, seed=seed)
    return {
        "n_pairs": len(diffs_f),
        "mean_diff": desc["mean"],
        "sd_diff": desc["sd"],
        "median_diff": desc["median"],
        "diff_ci95_t_low": tt["ci95_low"],
        "diff_ci95_t_high": tt["ci95_high"],
        "diff_ci95_boot_low": boot["mean_ci95_low"],
        "diff_ci95_boot_high": boot["mean_ci95_high"],
        "median_ci95_boot_low": boot["median_ci95_low"],
        "median_ci95_boot_high": boot["median_ci95_high"],
        "hodges_lehmann": wil["hodges_lehmann"],
        "W_plus": wil["W_plus"],
        "W_minus": wil["W_minus"],
        "W_stat": wil["W_stat"],
        "p_wilcoxon": wil["p_exact"],
        "p_wilcoxon_normal": wil["p_normal"],
        "rank_biserial": wil["rank_biserial"],
        "t": tt["t"],
        "t_df": tt["df"],
        "p_t": tt["p"],
        "cohen_dz": tt["cohen_dz"],
        "p_perm": perm["p"],
        "perm_method": perm["method"],
        "perm_n": perm["n_permutations"],
    }
