import numpy as np, pandas as pd
from sklearn.ensemble import IsolationForest

SEED = 42          # fixed random seed (reported in the README)
FIT_WIN = 120      # days of history used to fit the expected-value model
STAT_WIN = 60      # days of past residuals used for IQR fences / robust z
IF_TRAIN = 90      # days of history used to train Isolation Forest
IF_STEP = 30       # Isolation Forest is refitted every 30 days
METRICS = ["volume_mn", "value_cr", "ticket_rs"]

def calendar_design(idx):
    """Calendar features that explain UPI's regular rhythm (known in advance for any date)."""
    X = pd.DataFrame(index=idx)
    X["const"] = 1.0
    X["trend"] = (idx - idx[0]).days / 365.0
    for d in range(1, 7):
        X[f"dow{d}"] = (idx.dayofweek == d).astype(float)
    pos = (idx.day - 1) / idx.days_in_month
    for k in (1, 2, 3):
        X[f"sin{k}"] = np.sin(2 * np.pi * k * pos)
        X[f"cos{k}"] = np.cos(2 * np.pi * k * pos)
    X["first2"] = (idx.day <= 2).astype(float)
    X["last2"] = ((idx.days_in_month - idx.day) <= 1).astype(float)
    return X

def expected_log(y, X, fit_win=FIT_WIN):
    """One-step-ahead expected log value: for each day, fit on the previous fit_win days only."""
    yv, Xv = y.to_numpy(float), X.to_numpy(float)
    out = np.full(len(yv), np.nan)
    for t in range(fit_win, len(yv)):
        Xt, yt = Xv[t - fit_win:t], yv[t - fit_win:t]
        b = np.linalg.lstsq(Xt, yt, rcond=None)[0]
        r = yt - Xt @ b
        s = 1.4826 * np.median(np.abs(r - np.median(r)))
        keep = np.abs(r - np.median(r)) <= 3.5 * s      # drop earlier outliers, refit once
        if keep.sum() > Xt.shape[1] + 10:
            b = np.linalg.lstsq(Xt[keep], yt[keep], rcond=None)[0]
        out[t] = Xv[t] @ b
    return pd.Series(out, index=y.index)

def residuals(df):
    """Log residual = log(observed) - log(expected). 0.05 means about 5% above expected."""
    X = calendar_design(df.index)
    res = pd.DataFrame(index=df.index)
    exp = pd.DataFrame(index=df.index)
    for m in METRICS:
        e = expected_log(np.log(df[m]), X)
        exp[m] = np.exp(e)
        res[m] = np.log(df[m]) - e
    return res, exp

def iqr_score(r, win=STAT_WIN):
    past = r.shift(1).rolling(win, min_periods=win)
    q1, q3 = past.quantile(0.25), past.quantile(0.75)
    iqr = q3 - q1
    return np.maximum((q1 - r) / iqr, (r - q3) / iqr)      # flag if > k

def robust_z(r, win=STAT_WIN):
    past = r.shift(1).rolling(win, min_periods=win)
    med = past.median()
    mad = past.apply(lambda a: np.median(np.abs(a - np.median(a))), raw=True)
    return (r - med) / (1.4826 * mad)                       # flag if |z| > k

def if_features(res):
    f = pd.DataFrame(index=res.index)
    f["res_vol"], f["res_val"], f["res_tkt"] = res["volume_mn"], res["value_cr"], res["ticket_rs"]
    f["sd7_vol"] = res["volume_mn"].rolling(7).std()
    f["sd7_val"] = res["value_cr"].rolling(7).std()
    f["chg_vol"] = res["volume_mn"].diff()
    f["chg_val"] = res["value_cr"].diff()
    return f

def if_percentile(feat, train=IF_TRAIN, step=IF_STEP, seed=SEED, n_estimators=200):
    X = feat.dropna()
    out = pd.Series(np.nan, index=feat.index)
    start = train
    while start < len(X):
        tr, te = X.iloc[start - train:start], X.iloc[start:start + step]
        m = IsolationForest(n_estimators=n_estimators, random_state=seed).fit(tr)
        s_tr = np.sort(-m.score_samples(tr))
        out.loc[te.index] = np.searchsorted(s_tr, -m.score_samples(te), side="right") / len(s_tr)
        start += step
    return out

def all_scores(df):
    res, exp = residuals(df)
    sc = pd.DataFrame(index=df.index)
    for m in METRICS:
        sc["iqr_" + m] = iqr_score(res[m])
        sc["z_" + m] = robust_z(res[m])
    sc["if_pct"] = if_percentile(if_features(res))
    return sc, res, exp

# ---------------- simulation ----------------
EVENT_TYPES = {
    "spike":        {"days": 1,  "mags": {"small": 0.10, "large": 0.25}},   # volume and value up together
    "drop":         {"days": 1,  "mags": {"small": 0.10, "large": 0.30}},   # volume and value down together
    "level_shift":  {"days": 10, "mags": {"small": 0.05, "large": 0.12}},   # volume and value down for 10 days
    "ticket_shift": {"days": 7,  "mags": {"small": 0.10, "large": 0.25}},   # value up, volume unchanged, 7 days
}
GAP_DAYS = 30
DEFAULTS = {"iqr": 3.0, "z": 5.0, "if": 0.98}
GRID = {"iqr": [1.5, 2, 2.5, 3, 4, 5], "z": [2.5, 3, 4, 5, 6, 8], "if": [0.90, 0.95, 0.97, 0.98, 0.99, 1.0]}

def make_events(index, eval_start, rng):
    specs = [(t, m) for t in EVENT_TYPES for m in ("small", "large")]
    order = rng.permutation(len(specs))
    lo = index.get_loc(eval_start)
    placed, events = [], []
    for i in order:
        t, m = specs[i]
        n = EVENT_TYPES[t]["days"]
        for _ in range(2000):
            s = int(rng.integers(lo, len(index) - n))
            e = s + n - 1
            if all(s > pe + GAP_DAYS or e < ps - GAP_DAYS for ps, pe in placed):
                placed.append((s, e))
                events.append({"type": t, "size": m, "magnitude": EVENT_TYPES[t]["mags"][m],
                               "start": index[s], "end": index[e], "n_days": n})
                break
        else:
            raise RuntimeError("could not place event")
    return pd.DataFrame(events).sort_values("start").reset_index(drop=True)

def inject(df, events):
    out = df.copy()
    for ev in events.itertuples():
        days = out.loc[ev.start:ev.end].index
        a = ev.magnitude
        if ev.type == "spike":
            out.loc[days, ["volume_mn", "value_cr"]] *= (1 + a)
        elif ev.type in ("drop", "level_shift"):
            out.loc[days, ["volume_mn", "value_cr"]] *= (1 - a)
        elif ev.type == "ticket_shift":
            out.loc[days, "value_cr"] *= (1 + a)
    out["ticket_rs"] = out["value_cr"] / out["volume_mn"] * 10
    return out

def flags(sc, method, thr):
    if method == "iqr":
        return (sc[[c for c in sc if c.startswith("iqr_")]] > thr).any(axis=1)
    if method == "z":
        return (sc[[c for c in sc if c.startswith("z_")]].abs() > thr).any(axis=1)
    return sc["if_pct"] >= thr

def evaluate(fl, events):
    """fl: boolean Series over the evaluation window. Returns summary and per-event detail."""
    in_event = pd.Series(False, index=fl.index)
    rows = []
    for ev in events.itertuples():
        w = fl.loc[ev.start:ev.end]
        in_event.loc[ev.start:ev.end] = True
        hit = w[w]
        rows.append({"type": ev.type, "size": ev.size, "detected": len(hit) > 0,
                     "delay_days": (hit.index[0] - ev.start).days if len(hit) else np.nan,
                     "days_flagged": len(hit), "event_days": ev.n_days})
    det = pd.DataFrame(rows)
    tp = int((fl & in_event).sum()); fp = int((fl & ~in_event).sum())
    prec = tp / (tp + fp) if tp + fp else np.nan
    rec = det["detected"].mean()
    f1 = 2 * prec * rec / (prec + rec) if prec and rec and not np.isnan(prec) else 0.0
    return {"flagged_days": tp + fp, "tp_days": tp, "fp_days": fp, "events": len(det),
            "events_detected": int(det["detected"].sum()), "precision": prec,
            "event_recall": rec, "f1": f1}, det

def run_simulation(df, eval_start, n_reps=30, seed=SEED):
    summ, detail, events_all = [], [], []
    for r in range(n_reps):
        rng = np.random.default_rng(seed + r)
        ev = make_events(df.index, eval_start, rng)
        events_all.append(ev.assign(rep=r))
        sc, _, _ = all_scores(inject(df, ev))
        sc = sc.loc[eval_start:]
        for method, grid in GRID.items():
            for thr in grid:
                s, d = evaluate(flags(sc, method, thr), ev)
                summ.append({"rep": r, "method": method, "threshold": thr, **s})
                if thr == DEFAULTS[method]:
                    detail.append(d.assign(rep=r, method=method, threshold=thr))
    return (pd.DataFrame(summ), pd.concat(detail, ignore_index=True),
            pd.concat(events_all, ignore_index=True))
