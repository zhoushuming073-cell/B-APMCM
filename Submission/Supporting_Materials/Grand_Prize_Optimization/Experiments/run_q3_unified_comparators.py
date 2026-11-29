"""Unified-Protocol Q3 Model & Preprocessing Comparison on H1.

Evaluates historical nonlinear residual learners (HistGradientBoosting, ExtraTrees, MLP)
and the raw un-repaired preprocessing baseline (raw_90_H1) under the EXACT SAME unified
H1 protocol as integrated_90_H1:
- Same H1 clock (1.0 s/row for 6C02057, 0.5 s/row for other 9 heats).
- Same training-fold lead d_g (rounded median of 9 training heats' 90 s lag windows).
- Same raw detector target support (t_det >= 60 s, N = 12,449 observations per gas).
- Same non-anticipative causal design matrix at t_feat = t_det - d_g.
- Same nested inner-LOHO selection of residual strength s in {0.25, 0.5, 1.0} and
  feedback gain gamma in {0.0, 0.1, ..., 1.5} for intervals {0.0, 5.0, 15.0} s.
"""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import subprocess
import sys
import numpy as np
import pandas as pd
from sklearn.ensemble import ExtraTreesRegressor, HistGradientBoostingRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

REPO = Path(__file__).resolve().parents[2]
REPLAY = REPO / "results" / "h1_h2_replay_q3"
OUT = REPO / "results" / "q3" / "unified_comparators_h1"

STEPS = (5.0, 15.0)
GAINS = np.arange(0.0, 1.50001, 0.1)
STRENGTHS = (0.25, 0.5, 1.0)
START_S = 60.0
HEATS = (
    "6B03205", "6B03206", "6B03270", "6B03271", "6C02057",
    "6C02058", "6C02059", "6C02060", "6C02107", "6C02108",
)

sys.path.insert(0, str(REPLAY))
import model_core as mc  # noqa: E402


def trailing(x, n):
    x = np.asarray(x)
    s = np.concatenate([np.zeros_like(x[:1]), np.cumsum(x, axis=0)])
    j = np.arange(1, len(x) + 1)
    k = np.maximum(0, j - n)
    return (s[j] - s[k]) / (j - k).reshape((-1,) + (1,) * (x.ndim - 1))


def lag_arr(x, n):
    return x[np.maximum(0, np.arange(len(x)) - n)]


def load_h1_data():
    mc.D.clear()
    mc.features.cache_clear()
    mc.template.cache_clear()
    mc.prior.cache_clear()
    mc.candidates.cache_clear()
    lag_df = pd.read_csv(REPLAY / "q2_lag_windows_h1.csv")
    lag_df = lag_df[lag_df.window_s == 90]

    for h in HEATS:
        dt = 1.0 if h == "6C02057" else 0.5
        b = np.load((REPLAY / "cache_h1" if dt == 1.0 else REPLAY / "cache") / f"{h}.npz")
        t = np.arange(len(b["O"])) * dt
        n = lambda sec: max(1, int(round(sec / dt)))
        z, c = b["bands"], b["contrast"]
        z8 = z.reshape(-1, 8, 4).mean(2)
        c8 = c.reshape(-1, 8, 4).mean(2)
        x = trailing(z8, n(15))
        sh = x - x.mean(1)[:, None]
        O = np.maximum.accumulate(np.maximum(b["O_fit"] - b["O_fit"][0], 0.0))
        q = b["q"]
        q60 = (O - lag_arr(O, n(60))) / np.maximum(t - lag_arr(t, n(60)), dt)
        S = np.c_[
            x, sh, sh - sh[0], trailing(c8, n(15)),
            x - lag_arr(x, n(10)), x - trailing(z8, n(60)),
            trailing(z8, n(60)), trailing(z8, n(3)) - x,
        ]
        S32 = np.c_[
            trailing(z, n(15)), trailing(c, n(15)),
            trailing(z, n(15)) - lag_arr(trailing(z, n(15)), n(10)), S,
        ]
        pref = np.r_[x[0].mean(), 0.0, q[0], 0.0, sh[0].reshape(4, 2).mean(1), c[0].mean()]
        idx = np.arange(int(round(START_S / dt)), len(t))
        mc.D[h] = dict(
            dt=dt, t=t, O=O, q=q, q60=q60, S=S, S32=S32,
            pref=pref, y=b["gas"], template_y=b["gas_k2"], idx=idx,
        )

    def lead_fn(train, g):
        z = lag_df[(lag_df.heat.isin(train)) & (lag_df.gas == ("CO2", "CO")[g])]
        return int(np.floor(z.lag_s.median() + 0.5))

    mc.lead = lead_fn


def fit_nonlinear_candidates(train, held, d, g):
    """Fit historical HistGB, ExtraTrees, and MLP residual learners on H1 causal features."""
    a0_med = mc.prior(train, held, d, g)["median"]

    X_list, r_med_list, w_list = [], [], []
    for j in train:
        step = max(1, int(round(2.0 / mc.D[j]["dt"])))
        xj = mc.design(j, d, "fusion")[::step]
        yj = mc.D[j]["y"][mc.D[j]["idx"], g][::step]
        others = tuple(k for k in train if k != j)
        pr_j = mc.prior(others, j, d, g)
        X_list.append(xj)
        r_med_list.append(yj - pr_j["median"][::step])
        w_list.append(np.full(len(xj), 1.0 / len(xj)))

    X_tr = np.vstack(X_list)
    y_tr = np.concatenate(r_med_list)
    w_tr = np.concatenate(w_list)
    w_tr = w_tr / w_tr.mean()
    X_te = mc.design(held, d, "fusion")

    out = {}
    # 1. HistGradientBoosting (from src/apmcm/q3/boosted_curve.py)
    hgb = HistGradientBoostingRegressor(
        loss="squared_error", learning_rate=0.04, max_iter=160,
        max_leaf_nodes=7, min_samples_leaf=30, l2_regularization=10.0,
        early_stopping=False, random_state=20261127,
    )
    hgb.fit(X_tr, y_tr, sample_weight=w_tr)
    pred_hgb = hgb.predict(X_te)
    for s in STRENGTHS:
        out[f"histgb_median_s{s}"] = np.maximum(0.0, a0_med + s * pred_hgb)

    # 2. ExtraTrees (from src/apmcm/q3/curve_transfer.py)
    et = ExtraTreesRegressor(
        n_estimators=96, min_samples_leaf=20, max_features=0.65,
        random_state=20261127, n_jobs=1,
    )
    et.fit(X_tr, y_tr, sample_weight=w_tr)
    pred_et = et.predict(X_te)
    for s in STRENGTHS:
        out[f"extratrees_median_s{s}"] = np.maximum(0.0, a0_med + s * pred_et)

    # 3. MLP(16,8) (from src/apmcm/q3/curve_transfer.py)
    scaler = StandardScaler().fit(X_tr, sample_weight=w_tr)
    Xs = np.clip(scaler.transform(X_tr), -5.0, 5.0)
    Xte_s = np.clip(scaler.transform(X_te), -5.0, 5.0)
    y_mean = float(np.average(y_tr, weights=w_tr))
    y_sd = max(float(np.sqrt(np.average((y_tr - y_mean) ** 2, weights=w_tr))), 1e-8)
    net = MLPRegressor(
        hidden_layer_sizes=(16, 8), activation="tanh", alpha=0.1,
        batch_size=min(512, len(Xs)), learning_rate_init=0.008,
        max_iter=60, tol=1e-4, random_state=20261127,
    )
    net.fit(Xs, (y_tr - y_mean) / y_sd, sample_weight=w_tr)
    pred_mlp = y_mean + y_sd * net.predict(Xte_s)
    for s in STRENGTHS:
        out[f"mlp_median_s{s}"] = np.maximum(0.0, a0_med + s * pred_mlp)

    return out


def feedback_vec(v, y, d, step, gain, dt):
    nstep = int(round(step / dt))
    k = np.arange(len(v))
    pub = k - int(round(d / dt))
    last = pub // nstep * nstep
    ok = last >= 0
    r = np.zeros(len(v))
    r[ok] = y[last[ok]] - v[last[ok]]
    return np.maximum(0.0, v + gain * r)


def grid_vec(v, y, d, step, dt):
    nstep = int(round(step / dt))
    k = np.arange(len(y))
    pub = k - int(round(d / dt))
    last = pub // nstep * nstep
    ok = last >= 0
    r = np.zeros_like(v)
    r[:, ok] = y[last[ok]][None, :] - v[:, last[ok]]
    e = np.maximum(0.0, v[:, None, :] + GAINS[None, :, None] * r[:, None, :]) - y
    return 1.0 - (e * e).sum(2) / ((y - y.mean()) ** 2).sum()


def eval_nonlinear_fold(task):
    h, g = task
    with threadpool_limits(limits=1):
        load_h1_data()
        tr = tuple(j for j in HEATS if j != h)
        d = mc.lead(tr, g)
        inner = []
        names = None
        for j in tr:
            sub = tuple(k for k in tr if k != j)
            dj = mc.lead(sub, g)
            ps = fit_nonlinear_candidates(sub, j, dj, g)
            names = sorted(ps)
            v = np.stack([ps[n] for n in names])
            yj = mc.D[j]["y"][mc.D[j]["idx"], g]
            inner.append(np.stack([grid_vec(v, yj, dj, s, mc.D[j]["dt"]) for s in STEPS]))
        scores = np.mean(inner, axis=0)
        ps = fit_nonlinear_candidates(tr, h, d, g)
        assert names == sorted(ps)
        y = mc.D[h]["y"][mc.D[h]["idx"], g]
        dt = mc.D[h]["dt"]
        gas_name = ("CO2", "CO")[g]
        rows = []
        for fam in ("histgb", "extratrees", "mlp"):
            ids = np.array([i for i, n in enumerate(names) if n.startswith(fam + "_")])
            base_idx = ids[int(np.argmax(scores[0, ids, 0]))]
            for step in (0.0,) + STEPS:
                if step == 0.0:
                    b, gain, inn = base_idx, 0.0, float(scores[0, base_idx, 0])
                    vv = ps[names[b]].copy()
                else:
                    si = STEPS.index(step)
                    r = scores[si, ids, :]
                    ii, jj = np.unravel_index(np.argmax(r), r.shape)
                    b, gain, inn = ids[ii], float(GAINS[jj]), float(r[ii, jj])
                    vv = feedback_vec(ps[names[b]], y, d, step, gain, dt)
                rows.append(dict(
                    heat=h, gas=gas_name, family=fam, interval_s=step,
                    model=names[b], gain=gain, lead_s=d, inner_r2=inn,
                    n=len(y), **mc.score(y, vv),
                ))
        print(f"Finished unified nonlinear fold: {h} {gas_name}", flush=True)
        return rows


def run_raw_baseline_h1():
    """Run raw_90_H1 using original prepare_raw_baseline.py + run.py --variant raw --scenario H1."""
    fold_path = REPLAY / "raw_90_H1" / "fold_metrics.csv"
    if not fold_path.exists():
        import os
        raw_prep = REPO / "experiments" / "q3_integrated_validation" / "prepare_raw_baseline.py"
        target = REPLAY / "prepare_raw_baseline.py"
        target.write_bytes(raw_prep.read_bytes())
        env = {**os.environ, "OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1"}
        subprocess.run([sys.executable, str(target)], cwd=REPLAY, env=env, check=True)
        subprocess.run(
            [sys.executable, str(REPLAY / "run.py"), "--variant", "raw", "--scenario", "H1", "--window", "90", "--workers", "2"],
            cwd=REPLAY, env=env, check=True,
        )
    raw_fold = pd.read_csv(fold_path)
    raw_fold = raw_fold[raw_fold.family == "fusion"].copy()
    raw_fold["family"] = "raw_fusion_baseline"
    return raw_fold


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    raw_fold = run_raw_baseline_h1()

    tasks = [(h, g) for h in HEATS for g in (0, 1)]
    nl_rows = []
    with ProcessPoolExecutor(max_workers=2) as ex:
        for rows in ex.map(eval_nonlinear_fold, tasks):
            nl_rows.extend(rows)
    nl_fold = pd.DataFrame(nl_rows)

    # Combine with archived integrated_90_H1 + inner_cv_selected
    base_fold = pd.read_csv(REPLAY / "integrated_90_H1" / "fold_metrics.csv")
    sub = base_fold[base_fold.family.isin(["fusion", "prior", "process", "spectral"])]
    sel_idx = sub.groupby(["heat", "gas", "interval_s"])["inner_r2"].idxmax()
    sel_fold = sub.loc[sel_idx].copy()
    sel_fold["family"] = "inner_cv_selected"

    combined = pd.concat([base_fold, sel_fold, raw_fold, nl_fold], ignore_index=True)
    combined.to_csv(OUT / "unified_h1_all_models_folds.csv", index=False)

    summary = (
        combined.groupby(["gas", "family", "interval_s"])
        .agg(
            macro_r2=("r2", "mean"),
            macro_rmse=("rmse", "mean"),
            macro_mae=("mae", "mean"),
            worst_r2=("r2", "min"),
            median_r2=("r2", "median"),
            heats=("heat", "nunique"),
            total_points=("n", "sum"),
        )
        .reset_index()
        .sort_values(["gas", "interval_s", "macro_r2"], ascending=[True, True, False])
    )
    summary.to_csv(OUT / "unified_h1_all_models_summary.csv", index=False)
    print("=== UNIFIED H1 MODEL COMPARISON SUMMARY ===")
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
