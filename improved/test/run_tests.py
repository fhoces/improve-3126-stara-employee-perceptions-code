"""Checks of our code on made-up files, planted errors that must fail, and one diagnostic on printed values.
usage: python3 test/run_tests.py <folder of the 120-row made-up file> <folder of the 50,000-row continuous file> <out folder>"""
import copy, csv, glob, json, os, sys, tempfile
import numpy as np
import pandas as pd
import statsmodels.api as sm
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "code"))
import stara

small, large, out = sys.argv[1:4]
SCRATCH = tempfile.mkdtemp()
S0 = stara.default_settings()
lines = []

def rec(name, a, b, ok):
    lines.append(f"{'PASS' if ok else 'FAIL'}\t{name}\t{a}\t{b}")
    return ok

def independent(inputs_dir):
    """Our second computation, written apart from code/stara.py: csv module, plain pandas, statsmodels."""
    rows = []
    for f in sorted(glob.glob(os.path.join(inputs_dir, "survey_*.csv"))):
        with open(f, newline="") as fh:
            rows += list(csv.DictReader(fh))
    df = pd.DataFrame(rows).replace("", np.nan).drop(columns=["mode"]).astype(float)
    for c in S0["REVERSE_ITEMS"]:
        df[c] = 6 - df[c]
    for s, cols in S0["SCALES"].items():
        df[s] = df[cols].mean(axis=1)
    df["education"] = df["education"].where(df["education"].between(1, 4))
    return df, len(rows)

def ind_models(df, outcome):
    ctrl = S0["CONTROLS_SETS"][S0["CONTROLS"]]
    d = df[[outcome] + ctrl + ["stara", "age"]].dropna()
    z = lambda s: (s - s.mean()) / s.std()
    d = d.assign(stara_x_age=z(d.stara) * z(d.age))
    dz = d.apply(z)
    sets = {"step1": ctrl, "step2": ctrl + ["stara"], "step3": ctrl + ["stara", "age"], "step4": ctrl + ["stara", "age", "stara_x_age"]}
    return {s: sm.OLS(dz[outcome], sm.add_constant(dz[v])).fit() for s, v in sets.items()}, len(d)

def checks(S, small_dir, large_dir, tag, quiet=False):
    """Returns True when every check passes."""
    global lines
    keep = lines; lines = []
    ok = True
    r = stara.run(small_dir, os.path.join(SCRATCH, "small_" + tag), S)
    df_i, nrows = independent(small_dir)
    # T3: rows stacked and regression N
    ok &= rec(f"{tag} T3 rows stacked", len(r["raw"]), nrows, len(r["raw"]) == nrows)
    entry = {"step1": S0["CONTROLS_SETS"][S0["CONTROLS"]], "step2": ["stara"], "step3": ["age"], "step4": ["stara_x_age"]}
    for o in S0["OUTCOMES"]:
        mods, n_i = ind_models(df_i, o)
        ok &= rec(f"{tag} T3 N {o}", r["res"][o]["n"], n_i, r["res"][o]["n"] == n_i)
        # T1: each shown coefficient against the independent model of its entry step; R2 change too
        worst = 0.0
        for st, vs in entry.items():
            for v in vs:
                worst = max(worst, abs(r["res"][o]["shown"][v][0] - mods[st].params[v]))
        ok &= rec(f"{tag} T1 coefficients {o} (largest gap)", f"{worst:.2e}", "1e-10", worst < 1e-10)
        g = abs(r["res"][o]["models"]["step2"]["r2_change"] - (mods["step2"].rsquared - mods["step1"].rsquared))
        ok &= rec(f"{tag} T1 R2 change step 2 {o}", f"{g:.2e}", "1e-10", g < 1e-10)
    # T5 (added at the second check): after reverse coding, every item correlates positively with the rest of its
    # scale (corrected item-total correlation > 0). Catches a wrong list of reversed items that keeps the net sign.
    worst_itc = (1.0, "")
    for s_name, cols in S0["SCALES"].items():
        Xs = r["df"][cols].dropna().to_numpy(float)
        tot = Xs.sum(axis=1)
        for j, c in enumerate(cols):
            v = np.corrcoef(Xs[:, j], tot - Xs[:, j])[0, 1]
            worst_itc = min(worst_itc, (v, c))
    ok &= rec(f"{tag} T5 lowest corrected item-total correlation ({worst_itc[1]})", round(worst_itc[0], 4), "> 0", worst_itc[0] > 0)
    # T6 (added at the second check): regression N against an independent count on a copy of the small file with
    # blanks also in age, gender and tenure (the made-up file has none there), so that the listwise rule is tested.
    bl_dir = os.path.join(SCRATCH, "blanks_" + tag)
    os.makedirs(bl_dir, exist_ok=True)
    for f in sorted(glob.glob(os.path.join(small_dir, "survey_*.csv"))):
        d0 = pd.read_csv(f)
        d0.loc[d0.index[:3], "age"] = np.nan
        d0.loc[d0.index[3:5], "gender"] = np.nan
        d0.loc[d0.index[5:7], "tenure"] = np.nan
        d0.to_csv(os.path.join(bl_dir, os.path.basename(f)), index=False)
    rb = stara.run(bl_dir, os.path.join(SCRATCH, "blanksout_" + tag), S)
    df_b, _ = independent(bl_dir)
    for o in S0["OUTCOMES"]:
        _, n_b = ind_models(df_b, o)
        ok &= rec(f"{tag} T6 N with blanks in age, gender, tenure {o}", rb["res"][o]["n"], n_b, rb["res"][o]["n"] == n_b)
    # T4: alpha and first eigenvalue
    X = r["df"][S0["SCALES"]["stara"]].dropna().to_numpy(float)
    C = np.cov(X, rowvar=False); k = C.shape[0]
    a2 = k / (k - 1) * (1 - np.trace(C) / C.sum())
    ok &= rec(f"{tag} T4 alpha STARA", round(r["t1"]["alpha"], 6), round(a2, 6), abs(r["t1"]["alpha"] - a2) < 1e-10)
    ev = max(np.linalg.eigvals(np.corrcoef(X, rowvar=False)).real)
    ok &= rec(f"{tag} T4 first eigenvalue", round(r["t1"]["eigenvalue"], 6), round(ev, 6), abs(r["t1"]["eigenvalue"] - ev) < 1e-10)
    # T2: recovery on the large continuous file
    rl = stara.run(large_dir, os.path.join(SCRATCH, "large_" + tag), S)
    truth = json.load(open(os.path.join(large_dir, "truth.json")))["planted_beta_full_model"]
    for o in S0["OUTCOMES"]:
        m4 = rl["res"][o]["models"]["step4"]
        gaps = [abs(m4["beta"][i] - truth[o][v]) for i, v in enumerate(m4["vars"])]
        ok &= rec(f"{tag} T2a full model {o} (largest gap)", round(max(gaps), 4), "0.03", max(gaps) < 0.03)
        s2 = rl["res"][o]["shown"]["stara"][0]
        t2 = truth[o]["step2_stara_latent"]
        ok &= rec(f"{tag} T2b step 2 STARA {o}", round(s2, 4), round(t2, 4), abs(s2 - t2) < 0.03)
    mine = lines; lines = keep + ([] if quiet else mine)
    return ok, mine

all_ok, _ = checks(S0, small, large, "base")
plants = {
    "P1 no reverse coding": dict(REVERSE_ITEMS=[]),
    "P2 only the online copy": dict(INPUT_GLOB="survey_online.csv"),
    "P3 STARA from the Step 4 model": dict(COEF_FROM="final"),
    "P4 unstandardized b": dict(COEF_KIND="b"),
    "P5 wrong reversed items (4, 5, 6)": dict(REVERSE_ITEMS=["commit_4", "commit_5", "commit_6"]),
}
plant_ok = True
for name, change in plants.items():
    S = copy.deepcopy(S0); S.update(change)
    ok, mine = checks(S, small, large, name.split()[0], quiet=True)
    failed = [l.split("\t")[1] for l in mine if l.startswith("FAIL")]
    plant_ok &= rec(f"planted {name} caught", f"{len(failed)} checks failed", "at least 1", not ok)
    lines.append(f"\t  first failures: {failed[:3]}")

# Diagnostic (not a match test): Table 2 as printed, Beta of STARA with the four controls Table 2 prints
t2 = pd.read_csv(os.path.join(HERE, "table2_as_printed.tsv"), sep="\t")
diag = []
for o in ["commit", "depress"]:
    xs = ["education", "tenure", "hours", "jobinsec", "stara"]
    R = np.eye(len(xs)); ry = np.zeros(len(xs))
    look = {frozenset((a, b)): r for a, b, r in t2.itertuples(index=False)}
    for i, a in enumerate(xs):
        ry[i] = look[frozenset((a, o))]
        for j, b in enumerate(xs):
            if i != j:
                R[i, j] = look[frozenset((a, b))]
    beta = np.linalg.solve(R, ry)
    diag.append(f"DIAGNOSTIC\tTable 2 as printed, Beta of STARA on {o}, controls education, tenure, hours, job insecurity only\t{beta[-1]:.3f}")

os.makedirs(out, exist_ok=True)
with open(os.path.join(out, "checks.txt"), "w") as f:
    f.write("result\tcheck\tours\tagainst\n" + "\n".join(lines + diag) + "\n")
    f.write(f"\nALL BASE CHECKS {'PASS' if all_ok else 'FAIL'}; PLANTED ERRORS {'ALL CAUGHT' if plant_ok else 'NOT ALL CAUGHT'}\n")
print(open(os.path.join(out, "checks.txt")).read())
