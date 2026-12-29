"""Made-up answer files shaped like the survey of Brougham and Haar (2018): two copies (online and paper, p. 245),
item columns on 1-5, blanks, demographics as the paper describes them. The planted effects below are ours, chosen
freely; no number printed in the paper is used.
usage: python3 code/make_fake.py <out folder> [--n 120] [--seed 1] [--continuous]
--continuous: items not rounded and with little noise (for the recovery test on a large file)."""
import argparse, json, os
import numpy as np
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--n", type=int, default=120)
ap.add_argument("--seed", type=int, default=1)
ap.add_argument("--continuous", action="store_true")
a = ap.parse_args()
rng = np.random.default_rng(a.seed)
n = a.n

# demographics
gender = rng.binomial(1, 0.65, n).astype(float)
age = np.clip(np.round(18 + rng.gamma(2.2, 6.5, n)), 17, 70)
tenure = np.clip(np.round((age - 17) * rng.beta(1.2, 3.5, n), 1), 0, None)
hours = np.clip(np.round(rng.normal(33, 11, n)), 4, 70)
ethnicity = rng.binomial(1, 0.7, n).astype(float)
education = rng.choice([1, 2, 3, 4], n, p=[0.4, 0.22, 0.29, 0.09]).astype(float)

def zs(x):
    return (x - x.mean()) / x.std()

# latent attitudes (standardized), correlated with age as a young-worker effect of our own choosing
jobinsec_l = zs(rng.normal(size=n) + 0.15 * zs(age))
stara_l = zs(-0.35 * zs(age) + 0.2 * jobinsec_l + rng.normal(size=n))
inter_l = zs(stara_l) * zs(age)
X = {"gender": zs(gender), "education": zs(education), "tenure": zs(tenure), "hours": zs(hours),
     "ethnicity": zs(ethnicity), "jobinsec": jobinsec_l, "stara": stara_l, "age": zs(age), "stara_x_age": inter_l}
# planted coefficients on the standardized latents (ours)
G = {
    "commit":   {"gender": 0.1, "hours": 0.2, "tenure": 0.1, "jobinsec": -0.1, "stara": -0.4, "age": 0.1, "stara_x_age": 0.15},
    "carsat":   {"hours": 0.25, "jobinsec": -0.2, "stara": -0.3, "stara_x_age": 0.1},
    "turnover": {"hours": -0.2, "stara": 0.35, "age": -0.1, "stara_x_age": -0.15},
    "depress":  {"jobinsec": 0.2, "stara": 0.3, "education": -0.1},
    "cynic":    {"gender": -0.15, "jobinsec": 0.2, "stara": 0.45},
}
lat, truth = {}, {}
for o, g in G.items():
    y = sum(c * X[v] for v, c in g.items())
    y = y + rng.normal(scale=np.sqrt(max(0.3, 1 - y.var())), size=n)
    lat[o] = y
    sdx = {v: X[v].std() for v in X}
    truth[o] = {v: g.get(v, 0.0) * sdx[v] / y.std() for v in X}  # population Beta of the full model
    # Step 2 coefficient of STARA on the latent values themselves (controls + STARA, no item noise)
    Z = np.column_stack([np.ones(n)] + [zs(X[v]) for v in ["gender", "education", "tenure", "hours", "ethnicity", "jobinsec", "stara"]])
    truth[o]["step2_stara_latent"] = float(np.linalg.lstsq(Z, zs(y), rcond=None)[0][-1])
lat["stara"], lat["jobinsec"] = stara_l, jobinsec_l

k = {"stara": 4, "commit": 6, "carsat": 5, "turnover": 4, "depress": 3, "cynic": 5, "jobinsec": 3}
center = {"stara": 1.9, "commit": 3.4, "carsat": 3.3, "turnover": 2.8, "depress": 1.6, "cynic": 2.2, "jobinsec": 2.1}
reverse = {"commit": [3, 4, 5]}
cols = {}
for s, m in k.items():
    for i in range(1, m + 1):
        noise = rng.normal(scale=0.05 if a.continuous else 0.6, size=n)
        x = (3 + 0.5 * lat[s] + noise) if a.continuous else (center[s] + 0.75 * lat[s] + noise)
        x = np.clip(x, 1, 5) if a.continuous else np.clip(np.round(x), 1, 5)
        if i in reverse.get(s, []):
            x = 6 - x  # negatively worded item, as answered
        cols[f"{s}_{i}"] = x

df = pd.DataFrame({"id": np.arange(1, n + 1), "gender": gender, "age": age, "ethnicity": ethnicity,
                   "education": education, "tenure": tenure, "hours": hours, **cols})
if not a.continuous:
    items = list(cols)
    blank = rng.random((n, len(items))) < 0.02           # scattered skipped items
    df[items] = df[items].mask(blank)
    skip = rng.choice(n, 3, replace=False)               # three respondents skip the whole depression block
    df.loc[skip, [c for c in items if c.startswith("depress_")]] = np.nan
    other = rng.choice(n, 9, replace=False)              # outside the four education codes: blank or "other"
    df.loc[other[:5], "education"] = np.nan
    df.loc[other[5:], "education"] = 5
    df.loc[rng.choice(n, 2, replace=False), "hours"] = np.nan
os.makedirs(a.out, exist_ok=True)
online = rng.random(n) < 0.6
df.insert(1, "mode", np.where(online, "online", "paper"))
df[online].to_csv(os.path.join(a.out, "survey_online.csv"), index=False)
df[~online].to_csv(os.path.join(a.out, "survey_paper.csv"), index=False)
json.dump({"n": n, "n_online": int(online.sum()), "planted_beta_full_model": truth},
          open(os.path.join(a.out, "truth.json"), "w"), indent=1)
print(f"wrote {n} rows ({online.sum()} online, {(~online).sum()} paper) to {a.out}")
