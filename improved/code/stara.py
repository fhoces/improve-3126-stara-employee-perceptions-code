"""The chain of Brougham and Haar (2018), from item answers to the numbers of Tables 1 to 3. Our code, written from
the paper; never run on the authors' data (which are private)."""
import glob, os, sys
import numpy as np
import pandas as pd
from scipy import stats


def default_settings():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import settings
    return {k: getattr(settings, k) for k in dir(settings) if k.isupper()}


def load(inputs_dir, S):
    files = sorted(glob.glob(os.path.join(inputs_dir, S["INPUT_GLOB"])))
    if not files:
        sys.exit(f"STOP: no input file matching {S['INPUT_GLOB']} in the inputs folder")
    df = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
    items = [c for cols in S["SCALES"].values() for c in cols]
    need = items + ["gender", "education", "ethnicity", "tenure", "hours", "age"]
    missing = [c for c in need if c not in df.columns]
    if missing:
        sys.exit(f"STOP: columns missing in the input: {missing}")
    lo, hi = S["ITEM_RANGE"]
    bad = df[items].stack()
    bad = bad[(bad < lo) | (bad > hi)]
    if len(bad):
        sys.exit(f"STOP: {len(bad)} item answers outside {lo}-{hi}")
    return df, files


def build_scales(df, S):
    df = df.copy()
    lo, hi = S["ITEM_RANGE"]
    for c in S["REVERSE_ITEMS"]:
        df[c] = lo + hi - df[c]
    for name, cols in S["SCALES"].items():
        if S["SCALE_RULE"] == "any":
            df[name] = df[cols].mean(axis=1, skipna=True)
        elif S["SCALE_RULE"] == "complete":
            df[name] = df[cols].mean(axis=1, skipna=False)
        else:
            raise ValueError(S["SCALE_RULE"])
    df.loc[~df["education"].isin(S["EDUCATION_CODES"]), "education"] = np.nan
    return df


def cronbach_alpha(X):
    X = X.dropna().to_numpy(float)
    k = X.shape[1]
    return k / (k - 1) * (1 - X.var(axis=0, ddof=1).sum() / X.sum(axis=1).var(ddof=1))


def stara_table1(df, S):
    X = df[S["SCALES"]["stara"]].dropna().to_numpy(float)
    R = np.corrcoef(X, rowvar=False)
    w, v = np.linalg.eigh(R)
    w, v = w[::-1], v[:, ::-1]
    load = v[:, 0] * np.sqrt(w[0])
    load = load * np.sign(load.sum())
    tot = X.sum(axis=1)
    itc = [np.corrcoef(X[:, j], tot - X[:, j])[0, 1] for j in range(X.shape[1])]
    return {"n": len(X), "eigenvalue": w[0], "share_variance": w[0] / len(w), "n_eig_above_1": int((w > 1).sum()),
            "loadings": load, "itc": np.array(itc), "alpha": cronbach_alpha(df[S["SCALES"]["stara"]])}


def _ols(y, X):
    Xc = np.column_stack([np.ones(len(y)), X])
    b, *_ = np.linalg.lstsq(Xc, y, rcond=None)
    resid = y - Xc @ b
    n, p = Xc.shape
    sse = resid @ resid
    sst = ((y - y.mean()) ** 2).sum()
    s2 = sse / (n - p)
    se = np.sqrt(np.diag(s2 * np.linalg.inv(Xc.T @ Xc)))
    return b[1:], se[1:], 1 - sse / sst, n, p - 1


def hierarchical(df, outcome, S):
    ctrl = S["CONTROLS_SETS"][S["CONTROLS"]]
    pred, mod = S["PREDICTOR"], S["MODERATOR"]
    d = df[[outcome] + ctrl + [pred, mod]].dropna().copy()
    z = lambda s: (s - s.mean()) / s.std(ddof=1)
    d["stara_x_age"] = z(d[pred]) * z(d[mod])  # Aiken and West: interacting variables z-scored (p. 247)
    blocks = [("step1", ctrl), ("step2", [pred]), ("step3", [mod]), ("step4", ["stara_x_age"])]
    y = d[outcome].to_numpy(float)
    rows, cols, r2_prev, models = [], [], 0.0, {}
    for step, blk in blocks:
        cols = cols + blk
        X = d[cols].to_numpy(float)
        b, se, r2, n, k = _ols(y, X)
        sdx = d[cols].std(ddof=1).to_numpy()
        beta = b * sdx / y.std(ddof=1)
        q = len(blk)
        f_ch = ((r2 - r2_prev) / q) / ((1 - r2) / (n - k - 1))
        p_ch = stats.f.sf(f_ch, q, n - k - 1)
        tval = b / se
        pval = 2 * stats.t.sf(np.abs(tval), n - k - 1)
        models[step] = {"vars": list(cols), "b": b, "beta": beta, "se": se, "p": pval, "r2": r2,
                        "r2_change": r2 - r2_prev, "p_change": p_ch, "n": n, "k": k}
        r2_prev = r2
    last = models["step4"]
    n, k, r2 = last["n"], last["k"], last["r2"]
    last["adj_r2"] = 1 - (1 - r2) * (n - 1) / (n - k - 1)
    last["F"] = (r2 / k) / ((1 - r2) / (n - k - 1))
    last["F_p"] = stats.f.sf(last["F"], k, n - k - 1)
    # the coefficient shown in each row of Table 3 (C3, C4)
    shown = {}
    for step, blk in blocks:
        m = models[step] if S["COEF_FROM"] == "entry" else models["step4"]
        for v in blk:
            i = m["vars"].index(v)
            shown[v] = (m["beta"][i] if S["COEF_KIND"] == "beta" else m["b"][i], m["p"][i])
    return {"models": models, "shown": shown, "n": len(d), "data": d}


def run(inputs_dir, out_dir, S=None):
    S = S or default_settings()
    raw, files = load(inputs_dir, S)
    df = build_scales(raw, S)
    os.makedirs(out_dir, exist_ok=True)
    t1 = stara_table1(df, S)
    rel = pd.DataFrame([{"scale": k, "items": len(v), "alpha": cronbach_alpha(df[v]),
                         "mean": df[k].mean(), "sd": df[k].std(ddof=1)} for k, v in S["SCALES"].items()])
    rel.to_csv(os.path.join(out_dir, "reliability.tsv"), sep="\t", index=False, float_format="%.4f")
    with open(os.path.join(out_dir, "table1_stara.txt"), "w") as f:
        f.write(f"rows used {t1['n']}\nfirst eigenvalue {t1['eigenvalue']:.3f}\nshare of variance {t1['share_variance']:.3f}\n"
                f"eigenvalues above 1: {t1['n_eig_above_1']}\nloadings {np.round(t1['loadings'], 3).tolist()}\n"
                f"corrected item-total correlations {np.round(t1['itc'], 3).tolist()}\nalpha {t1['alpha']:.3f}\n")
    res, rows = {}, []
    for o in S["OUTCOMES"]:
        r = hierarchical(df, o, S)
        res[o] = r
        for v, (c, p) in r["shown"].items():
            rows.append({"outcome": o, "row": v, "coef": c, "p": p})
        for s in ["step1", "step2", "step3", "step4"]:
            m = r["models"][s]
            rows.append({"outcome": o, "row": f"R2 change {s}", "coef": m["r2_change"], "p": m["p_change"]})
        m = r["models"]["step4"]
        rows += [{"outcome": o, "row": "total R2", "coef": m["r2"], "p": np.nan},
                 {"outcome": o, "row": "adjusted R2", "coef": m["adj_r2"], "p": np.nan},
                 {"outcome": o, "row": "F", "coef": m["F"], "p": m["F_p"]},
                 {"outcome": o, "row": "N", "coef": r["n"], "p": np.nan}]
    t3 = pd.DataFrame(rows)
    t3.to_csv(os.path.join(out_dir, "table3_ours.tsv"), sep="\t", index=False, float_format="%.4f")
    return {"raw": raw, "df": df, "files": files, "t1": t1, "rel": rel, "t3": t3, "res": res, "S": S}
