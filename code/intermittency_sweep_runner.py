"""
Intermittency sweep — incremental, resumable version.

Writes each completed cell to a JSONL file. On startup, reads the JSONL to find
which cells are already done and skips them. Optional --max-seconds limits the
chunk size so it terminates gracefully before any external timeout. Run multiple
times until all cells are done.

Usage:
  python3 intermittency_sweep_runner.py [--max-seconds 90]

Output:
  /home/claude/intermittency_sweep.jsonl  — one line per completed cell.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

import numpy as np

import cascade as cas
import measurement as meas


K_VALUES = (4, 8, 12, 16, 20)
LOGNORMAL_LAMBDA2 = (0.01, 0.05, 0.10, 0.15, 0.30, 0.50)
BINOMIAL_P = (0.50, 0.45, 0.40, 0.35, 0.30, 0.20)
N_REALIZATIONS = 30

OUT_PATH = "/home/claude/intermittency_sweep.jsonl"


def cell_key(K, law, intermittency):
    """Stable hashable key per cell."""
    return (int(K), str(law), float(intermittency))


def load_completed():
    """Return set of (K, law, intermittency) tuples already in the JSONL file."""
    done = set()
    if not os.path.exists(OUT_PATH):
        return done
    with open(OUT_PATH) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                d = json.loads(line)
                done.add(cell_key(d["K"], d["law"], d["intermittency"]))
            except (json.JSONDecodeError, KeyError):
                pass
    return done


def center_cut_of(measurement):
    return measurement.cuts[len(measurement.cuts) // 2]


def run_one_cell(K, law, intermittency, n_realizations):
    center_bd_by_eps = {eps: [] for eps in meas.ACCURACY_TARGETS}
    center_entropy = []
    max_entropy_across_cuts = []
    center_cut_index = None
    for r in range(n_realizations):
        seed = cas.seed_for(K, law, intermittency, r)
        masses = cas.make_cascade(K, law, intermittency, seed)
        psi = meas.amplitude_state(masses)
        m = meas.measure_bond_dimensions(psi)
        cc = center_cut_of(m)
        center_cut_index = cc.cut
        for eps in meas.ACCURACY_TARGETS:
            center_bd_by_eps[eps].append(cc.bond_dim_at_accuracy[eps])
        center_entropy.append(cc.entropy_nats)
        max_entropy_across_cuts.append(m.entropy_max_nats)
    max_possible = 2 ** min(center_cut_index, K - center_cut_index)
    return {
        "K": K,
        "law": law,
        "intermittency": intermittency,
        "center_cut": center_cut_index,
        "max_possible_bd": max_possible,
        "n_realizations": n_realizations,
        "center_bd_mean_by_eps": {f"{eps:.0e}": float(np.mean(center_bd_by_eps[eps])) for eps in meas.ACCURACY_TARGETS},
        "center_bd_std_by_eps": {f"{eps:.0e}": float(np.std(center_bd_by_eps[eps])) for eps in meas.ACCURACY_TARGETS},
        "center_bd_all_by_eps": {f"{eps:.0e}": center_bd_by_eps[eps] for eps in meas.ACCURACY_TARGETS},
        "center_entropy_mean": float(np.mean(center_entropy)),
        "max_entropy_mean": float(np.mean(max_entropy_across_cuts)),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-seconds", type=float, default=None,
                        help="Self-terminate before exceeding this many seconds. None = no limit.")
    args = parser.parse_args()

    t_start = time.time()
    completed = load_completed()
    print(f"Already completed: {len(completed)} cells", flush=True)

    # Build the work list: K=4..16 first (fast), then K=20 (slow)
    work = []
    for K in K_VALUES:
        for law, params in [("lognormal", LOGNORMAL_LAMBDA2), ("binomial", BINOMIAL_P)]:
            for p in params:
                key = cell_key(K, law, p)
                if key not in completed:
                    work.append((K, law, p))
    # Sort: small K first (cheap, gets through many cells per chunk)
    work.sort(key=lambda t: (t[0], t[1], t[2]))

    if not work:
        print("All cells already complete.", flush=True)
        return 0

    print(f"Work remaining: {len(work)} cells", flush=True)
    out_f = open(OUT_PATH, "a")
    n_done_this_chunk = 0

    for K, law, intermittency in work:
        elapsed = time.time() - t_start
        if args.max_seconds is not None and elapsed > args.max_seconds:
            print(f"  [time budget hit at {elapsed:.0f}s; stopping after {n_done_this_chunk} cells this chunk]", flush=True)
            break
        cell_start = time.time()
        cell = run_one_cell(K, law, intermittency, N_REALIZATIONS)
        out_f.write(json.dumps(cell) + "\n")
        out_f.flush()
        n_done_this_chunk += 1
        print(f"  done K={K:>2} {law:>10s} intermittency={intermittency:>5.2f}: "
              f"bd@1e-3={cell['center_bd_mean_by_eps']['1e-03']:>7.1f} "
              f"(cell took {time.time()-cell_start:.1f}s, total {time.time()-t_start:.0f}s)", flush=True)

    out_f.close()
    print(f"\nChunk done. {n_done_this_chunk} new cells; total in file: {len(load_completed())}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
