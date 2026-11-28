"""Rebuild V5 input bands with the archived B-pilot adapter, then run V5.

This is a submission adapter, not the original q3_eda cache. Numerical
equivalence to the historical V5 scores has not yet been established.
"""
import argparse
import os
from pathlib import Path
import subprocess
import sys
import numpy as np
from apmcm.common.paths import ROOT
from apmcm.q3.data import load_archive

HEATS = ('6B03205','6B03206','6B03270','6B03271','6C02057',
         '6C02058','6C02059','6C02060','6C02107','6C02108')


def build_cache(archive, cache):
    # Adapted from experiments/q3_b_holdout/run.py, blob 6297ff740e9532a6e7fa956684649ee2863ea4cc.
    raw = load_archive(archive)
    cache.mkdir(parents=True, exist_ok=True)
    edges = np.linspace(345, 1015, 33)
    for heat, a in raw.items():
        wl, x = a['wl'], a['x']
        bands, contrast = [], []
        for lo, hi in zip(edges[:-1], edges[1:]):
            b = x[:, (wl >= lo) & (wl < hi)].astype(np.float64)
            if b.shape[1] == 0:
                raise ValueError(f'Empty wavelength band: {heat}, {lo}, {hi}')
            bands.append(np.log1p(b.mean(axis=1)))
            contrast.append(np.log1p(np.quantile(b, .95, axis=1)) - np.log1p(np.median(b, axis=1)))
        np.savez_compressed(cache / (heat + '.npz'),
                            O=a['oxygen'].astype('f4'), gas=a['gas'].astype('f4'),
                            bands=np.stack(bands, axis=1).astype('f4'),
                            contrast=np.stack(contrast, axis=1).astype('f4'),
                            wl=wl, sat=(x >= 65535).mean(axis=1))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument('--archive', type=Path)
    group.add_argument('--cache', type=Path, help='Exact original q3_eda, if available')
    p.add_argument('--output', type=Path, default=ROOT/'data'/'reruns'/'q3_v5')
    p.add_argument('--lag-scheme', choices=['q2_fixed','spectral_lag'], default='q2_fixed')
    args = p.parse_args()
    out = args.output.resolve()
    cache = args.cache.resolve() if args.cache else ROOT/'data'/'interim'/'q3_v5_cache'
    if args.archive:
        build_cache(args.archive.resolve(), cache)
    if tuple(sorted(p.stem for p in cache.glob('6*.npz'))) != HEATS:
        raise ValueError('Expected all ten official heat cache files')
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        raise ValueError('Use an empty output directory to preserve archived results')
    env = dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1')
    subprocess.run([sys.executable, str(ROOT/'Source_Code/src/apmcm/q3/v5_causal_spectral.py'),
                    '--cache', str(cache), '--out', str(out),
                    '--lag-scheme', args.lag_scheme], cwd=ROOT, env=env, check=True)


if __name__ == '__main__':
    main()
