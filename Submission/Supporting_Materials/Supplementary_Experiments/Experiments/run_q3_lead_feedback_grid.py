"""2D Sensitivity Grid over Forecast Lead d and Analyzer Feedback Interval Delta.

Strictly follows the frozen Q3 nested-LOHO protocol on H1 (and H2 sensitivity):
- Identical scored raw target detector support: t_det >= 60 s (N = 12,449 per gas on H1).
- Non-anticipative features evaluated strictly at t_feat <= t_det - d (verified >= 0 even at d = 60 s).
- Scheduled analyzer feedback strictly obeys t_fb <= t_pub = t_det - d (zero clock violations).
- Candidate model variant and feedback gain gamma in {0.0, 0.1, ..., 1.5} are selected
  exclusively inside the 9-heat inner LOHO loop, never using the held-out heat.
- Distinguishes forecast lead d (algorithmic horizon) from physical transport lag tau.
"""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import argparse
import sys
import numpy as np
import pandas as pd
from scipy.ndimage import uniform_filter1d
from threadpoolctl import threadpool_limits

REPO = Path(__file__).resolve().parents[2]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--replay-dir", type=Path, default=REPO / "results" / "h1_h2_replay_q3")
parser.add_argument("--output-dir", type=Path, default=REPO / "results" / "q3" / "lead_feedback_sensitivity")
parser.add_argument("--workers", type=int, default=2)
parser.add_argument("--h1-only", action="store_true", help="Reproduce the H1 grid used in Figure 15.")
parser.add_argument("--force", action="store_true", help="Recompute the H1 grid even when a summary exists.")
args = parser.parse_args()
REPLAY = args.replay_dir.resolve()
OUT = args.output_dir.resolve()
if not (REPLAY / "model_core.py").is_file() or not (REPLAY / "cache_h1").is_dir():
    parser.error(f"Replay modules or caches absent in {REPLAY}. Run run_validation.py --part q3 first.")

LEADS = (5, 10, 14, 20, 30, 45, 60)
INTERVALS = (0.0, 5.0, 10.0, 15.0, 30.0, 60.0)
POSITIVE_STEPS = tuple(s for s in INTERVALS if s > 0)
GAINS = np.arange(0.0, 1.50001, 0.1)
START_S = 60.0
HEATS = (
    "6B03205", "6B03206", "6B03270", "6B03271", "6C02057",
    "6C02058", "6C02059", "6C02060", "6C02107", "6C02108",
)

sys.path.insert(0, str(REPLAY))
import model_core as mc  # noqa: E402
import model_core_h2 as mc_h2  # noqa: E402


def trailing(x: np.ndarray, n: int) -> np.ndarray:
    x = np.asarray(x)
    s = np.concatenate([np.zeros_like(x[:1]), np.cumsum(x, axis=0)])
    j = np.arange(1, len(x) + 1)
    k = np.maximum(0, j - n)
    return (s[j] - s[k]) / (j - k).reshape((-1,) + (1,) * (x.ndim - 1))


def lag_arr(x: np.ndarray, n: int) -> np.ndarray:
    return x[np.maximum(0, np.arange(len(x)) - n)]


def make_data_h1(O, z, c, y, q, Ofit, template, dt=0.5):
    t = np.arange(len(O)) * dt
    n = lambda sec: max(1, int(round(sec / dt)))
    O = O - O[0]
    z8 = z.reshape(-1, 8, 4).mean(2)
    c8 = c.reshape(-1, 8, 4).mean(2)
    x = trailing(z8, n(15))
    sh = x - x.mean(1)[:, None]
    O = np.maximum.accumulate(np.maximum(Ofit - Ofit[0], 0.0))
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
    return dict(
        dt=dt, t=t, O=O, q=q, q60=q60, S=S, S32=S32,
        pref=pref, y=y, template_y=template, idx=idx,
    )


def make_data_h2(O, z, c, y, q, Ofit, template, dt=0.5, time_grid=None):
    t = np.arange(len(O)) * dt if time_grid is None else np.asarray(time_grid, float)

    def tr(arr, sec):
        arr = np.asarray(arr)
        ss = np.concatenate([np.zeros_like(arr[:1]), np.cumsum(arr, axis=0)])
        j = np.arange(1, len(t) + 1)
        k = np.searchsorted(t, t - sec, side="right")
        return (ss[j] - ss[k]) / (j - k).reshape((-1,) + (1,) * (arr.ndim - 1))

    def lg(arr, sec):
        return arr[np.maximum(0, np.searchsorted(t, t - sec, side="right") - 1)]

    z8 = z.reshape(-1, 8, 4).mean(2)
    c8 = c.reshape(-1, 8, 4).mean(2)
    x = tr(z8, 15)
    sh = x - x.mean(1)[:, None]
    O = np.maximum.accumulate(np.maximum(Ofit - Ofit[0], 0.0))
    q60 = (O - lg(O, 60)) / np.maximum(t - lg(t, 60), dt)
    S = np.c_[x, sh, sh - sh[0], tr(c8, 15), x - lg(x, 10), x - tr(z8, 60), tr(z8, 60), tr(z8, 3) - x]
    S32 = np.c_[tr(z, 15), tr(c, 15), tr(z, 15) - lg(tr(z, 15), 10), S]
    pref = np.r_[x[0].mean(), 0.0, q[0], 0.0, sh[0].reshape(4, 2).mean(1), c[0].mean()]
    idx = np.flatnonzero(t >= START_S)
    target_t = t[idx]
    sel = np.unique(np.floor(target_t), return_index=True)[1]
    return dict(
        dt=dt, t=t, O=O, q=q, q60=q60, S=S, S32=S32, pref=pref,
        y=y, template_y=template, idx=idx, target_t=target_t, train_rows=sel,
    )


def load_h1_into_mc():
    mc.D.clear()
    mc.features.cache_clear()
    mc.template.cache_clear()
    mc.prior.cache_clear()
    mc.candidates.cache_clear()
    for h in HEATS:
        dt = 1.0 if h == "6C02057" else 0.5
        b = np.load((REPLAY / "cache_h1" if dt == 1.0 else REPLAY / "cache") / f"{h}.npz")
        mc.D[h] = make_data_h1(
            b["O"], b["bands"], b["contrast"], b["gas"],
            b["q"], b["O_fit"], b["gas_k2"], dt,
        )


def load_h2_into_mc(scenario: str):
    mc_h2.D.clear()
    mc_h2.features.cache_clear()
    mc_h2.template.cache_clear()
    mc_h2.prior.cache_clear()
    mc_h2.candidates.cache_clear()
    for h in HEATS:
        fifth = h == "6C02057"
        b = np.load((REPLAY / scenario if fifth else REPLAY / "cache") / f"{h}.npz")
        tgrid = b["t"] if fifth else np.arange(len(b["O"])) * 0.5
        mc_h2.D[h] = make_data_h2(
            b["O"], b["bands"], b["contrast"], b["gas"],
            b["q"], b["O_fit"], b["gas_k2"], 0.5, tgrid,
        )


def feedback_h1(v, y, d, step, gain, dt):
    nstep = int(round(step / dt))
    k = np.arange(len(v))
    pub = k - int(round(d / dt))
    last = pub // nstep * nstep
    ok = last >= 0
    # Verify non-anticipativity: START_S + last*dt <= START_S + k*dt - d
    if np.any(ok):
        assert np.all(last[ok] <= pub[ok])
    r = np.zeros(len(v))
    r[ok] = y[last[ok]] - v[last[ok]]
    return np.maximum(0.0, v + gain * r), int(ok.sum())


def grid_h1(v, y, d, step, dt):
    nstep = int(round(step / dt))
    k = np.arange(len(y))
    pub = k - int(round(d / dt))
    last = pub // nstep * nstep
    ok = last >= 0
    r = np.zeros_like(v)
    r[:, ok] = y[last[ok]][None, :] - v[:, last[ok]]
    e = np.maximum(0.0, v[:, None, :] + GAINS[None, :, None] * r[:, None, :]) - y
    return 1.0 - (e * e).sum(2) / ((y - y.mean()) ** 2).sum()


def last_at_clock_h2(t, d, step):
    pub = t - d
    tick = START_S + np.floor((pub - START_S) / step) * step
    last = np.searchsorted(t, tick, side="right") - 1
    last[tick < START_S] = -1
    ok = last >= 0
    if np.any(ok):
        assert np.all(t[last[ok]] <= pub[ok] + 1e-10)
    return last


def feedback_h2(v, y, d, step, gain, t):
    last = last_at_clock_h2(t, d, step)
    ok = last >= 0
    r = np.zeros(len(v))
    r[ok] = y[last[ok]] - v[last[ok]]
    return np.maximum(0.0, v + gain * r), int(ok.sum())


def grid_h2(v, y, d, step, t):
    last = last_at_clock_h2(t, d, step)
    ok = last >= 0
    r = np.zeros_like(v)
    r[:, ok] = y[last[ok]][None, :] - v[:, last[ok]]
    e = np.maximum(0.0, v[:, None, :] + GAINS[None, :, None] * r[:, None, :]) - y
    return 1.0 - (e * e).sum(2) / ((y - y.mean()) ** 2).sum()


def eval_h1_lead_fold(task):
    d, h, g = task
    with threadpool_limits(limits=1):
        load_h1_into_mc()
        mc.lead = lambda train, gas: int(d)
        # Verify feature indices >= 0 for all heats
        for hh in HEATS:
            feat_idx = mc.D[hh]["idx"] - int(round(d / mc.D[hh]["dt"]))
            assert np.all(feat_idx >= 0), f"Negative feature index at lead={d} for {hh}"
        tr = tuple(j for j in HEATS if j != h)
        inner = []
        names = None
        for j in tr:
            sub = tuple(k for k in tr if k != j)
            ps, ds = mc.candidates(sub, j, g)
            assert ds == d
            names = sorted(ps)
            v = np.stack([ps[n] for n in names])
            yj = mc.D[j]["y"][mc.D[j]["idx"], g]
            inner.append(np.stack([grid_h1(v, yj, d, s, mc.D[j]["dt"]) for s in POSITIVE_STEPS]))
        scores = np.mean(inner, axis=0)  # shape: (len(POSITIVE_STEPS), n_models, len(GAINS))
        ps, ds = mc.candidates(tr, h, g)
        assert names == sorted(ps)
        y = mc.D[h]["y"][mc.D[h]["idx"], g]
        dt = mc.D[h]["dt"]
        rows = []
        gas_name = ("CO2", "CO")[g]

        # Fixed families + global inner-CV cross-family selector
        family_groups = {
            fam: np.array([i for i, n in enumerate(names) if mc.family(n) == fam])
            for fam in ("fusion", "prior", "process", "spectral")
        }
        family_groups["inner_cv_selected"] = np.arange(len(names))

        for fam, ids in family_groups.items():
            base_idx = ids[int(np.argmax(scores[0, ids, 0]))]
            for step in INTERVALS:
                if step == 0.0:
                    b = base_idx
                    gain = 0.0
                    inn = float(scores[0, b, 0])
                    vv = ps[names[b]].copy()
                    n_fb = 0
                else:
                    si = POSITIVE_STEPS.index(step)
                    r = scores[si, ids, :]
                    ii, jj = np.unravel_index(np.argmax(r), r.shape)
                    b = ids[ii]
                    gain = float(GAINS[jj])
                    inn = float(r[ii, jj])
                    vv, n_fb = feedback_h1(ps[names[b]], y, d, step, gain, dt)
                rows.append(dict(
                    scenario="H1", heat=h, gas=gas_name, family=fam,
                    selected_family=mc.family(names[b]),
                    lead_s=int(d), interval_s=float(step),
                    analyzer_read_rate_hz=(0.0 if step == 0.0 else 1.0 / step),
                    read_fraction_of_2hz=(0.0 if step == 0.0 else 0.5 / step),
                    model=names[b], gain=gain, inner_r2=inn,
                    n=len(y), n_with_feedback=n_fb,
                    **mc.score(y, vv),
                ))

        # Persistence baseline (applicable only when analyzer readings exist, step > 0)
        fallback = float(np.mean([mc.D[j]["y"][mc.D[j]["idx"], g].mean() for j in tr]))
        for step in POSITIVE_STEPS:
            nstep = int(round(step / dt))
            k = np.arange(len(y))
            last = (k - int(round(d / dt))) // nstep * nstep
            ok = last >= 0
            vv = np.full(len(y), fallback)
            vv[ok] = y[last[ok]]
            rows.append(dict(
                scenario="H1", heat=h, gas=gas_name, family="persistence",
                selected_family="persistence",
                lead_s=int(d), interval_s=float(step),
                analyzer_read_rate_hz=1.0 / step,
                read_fraction_of_2hz=0.5 / step,
                model="last_observed", gain=1.0, inner_r2=np.nan,
                n=len(y), n_with_feedback=int(ok.sum()),
                **mc.score(y, vv),
            ))
        return rows


def eval_h2_scen(scen: str):
    """Evaluate all 4 representative leads (5, 14, 30, 60 s) for one H2 clock scenario."""
    h2_leads = (5, 14, 30, 60)
    rows = []
    with threadpool_limits(limits=1):
        load_h2_into_mc(scen)
        for d in h2_leads:
            mc_h2.features.cache_clear()
            mc_h2.template.cache_clear()
            mc_h2.prior.cache_clear()
            mc_h2.candidates.cache_clear()
            mc_h2.lead = lambda train, gas, dd=d: int(dd)
            for h in HEATS:
                tr = tuple(j for j in HEATS if j != h)
                for g in (0, 1):
                    inner = []
                    names = None
                    for j in tr:
                        sub = tuple(k for k in tr if k != j)
                        ps, _ = mc_h2.candidates(sub, j, g)
                        names = sorted(ps)
                        v = np.stack([ps[n] for n in names])
                        yj = mc_h2.D[j]["y"][mc_h2.D[j]["idx"], g]
                        inner.append(np.stack([grid_h2(v, yj, d, s, mc_h2.D[j]["target_t"]) for s in POSITIVE_STEPS]))
                    scores = np.mean(inner, axis=0)
                    ps, _ = mc_h2.candidates(tr, h, g)
                    y = mc_h2.D[h]["y"][mc_h2.D[h]["idx"], g]
                    t = mc_h2.D[h]["target_t"]
                    gas_name = ("CO2", "CO")[g]
                    for fam in ("fusion", "prior", "inner_cv_selected"):
                        ids = (
                            np.arange(len(names)) if fam == "inner_cv_selected"
                            else np.array([i for i, n in enumerate(names) if mc_h2.family(n) == fam])
                        )
                        base_idx = ids[int(np.argmax(scores[0, ids, 0]))]
                        for step in INTERVALS:
                            if step == 0.0:
                                b, gain, inn = base_idx, 0.0, float(scores[0, base_idx, 0])
                                vv = ps[names[b]].copy()
                                n_fb = 0
                            else:
                                si = POSITIVE_STEPS.index(step)
                                r = scores[si, ids, :]
                                ii, jj = np.unravel_index(np.argmax(r), r.shape)
                                b, gain, inn = ids[ii], float(GAINS[jj]), float(r[ii, jj])
                                vv, n_fb = feedback_h2(ps[names[b]], y, d, step, gain, t)
                            rows.append(dict(
                                scenario=scen, heat=h, gas=gas_name, family=fam,
                                selected_family=mc_h2.family(names[b]),
                                lead_s=int(d), interval_s=float(step),
                                analyzer_read_rate_hz=(0.0 if step == 0.0 else 1.0 / step),
                                read_fraction_of_2hz=(0.0 if step == 0.0 else 0.5 / step),
                                model=names[b], gain=gain, inner_r2=inn,
                                n=len(y), n_with_feedback=n_fb,
                                **mc_h2.score(y, vv),
                            ))
        print(f"Completed H2 sensitivity grid for {scen}", flush=True)
    return rows


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    if args.force or not (OUT / "h1_lead_feedback_summary.csv").exists():
        tasks = [(d, h, g) for d in LEADS for h in HEATS for g in (0, 1)]
        all_rows = []
        with ProcessPoolExecutor(max_workers=args.workers) as ex:
            for i, rows in enumerate(ex.map(eval_h1_lead_fold, tasks), 1):
                all_rows.extend(rows)
                if i % 20 == 0:
                    print(f"H1 grid progress: {i}/{len(tasks)} fold-tasks done", flush=True)

        df_h1 = pd.DataFrame(all_rows)
        df_h1.to_csv(OUT / "h1_lead_feedback_folds.csv", index=False)

        summary_h1 = (
            df_h1.groupby(["scenario", "gas", "family", "lead_s", "interval_s", "analyzer_read_rate_hz", "read_fraction_of_2hz"])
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
        )
        assert (summary_h1["heats"] == 10).all()
        assert (summary_h1["total_points"] == 12449).all()
        summary_h1.to_csv(OUT / "h1_lead_feedback_summary.csv", index=False)
    else:
        print("Reusing existing verified h1_lead_feedback_summary.csv", flush=True)
        summary_h1 = pd.read_csv(OUT / "h1_lead_feedback_summary.csv")

    if args.h1_only:
        return

    h2_scenarios = ("H2_random_711", "H2_random_740", "H2_random_763", "H2_shortcluster_740")
    h2_rows = []
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        for rows in ex.map(eval_h2_scen, h2_scenarios):
            h2_rows.extend(rows)
    df_h2 = pd.DataFrame(h2_rows)
    df_h2.to_csv(OUT / "h2_lead_feedback_folds.csv", index=False)
    summary_h2 = (
        df_h2.groupby(["scenario", "gas", "family", "lead_s", "interval_s"])
        .agg(
            macro_r2=("r2", "mean"),
            macro_rmse=("rmse", "mean"),
            macro_mae=("mae", "mean"),
            worst_r2=("r2", "min"),
            heats=("heat", "nunique"),
        )
        .reset_index()
    )
    summary_h2.to_csv(OUT / "h2_lead_feedback_summary.csv", index=False)

    print("=== H1 2D GRID SUMMARY (FUSION & PRIOR) ===")
    piv = summary_h1[summary_h1.family.isin(["fusion", "prior", "inner_cv_selected"])].pivot_table(
        index=["gas", "family", "lead_s"], columns="interval_s", values="macro_r2"
    )
    print(piv.round(4).to_string())


if __name__ == "__main__":
    main()
