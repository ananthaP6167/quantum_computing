"""
Step 2.1 acceptance tests for cascade.py.

Runs the Gate-C sanity checks in the prescribed order, plus reproducibility and
seed-distinctness. Per Gate C, the deterministic-limit check is the load-bearing
gate: any failure halts execution.
"""
import sys

import numpy as np

import cascade as cas


PASS = "\033[32m✓\033[0m"
FAIL = "\033[31m✗\033[0m"


def banner(text):
    print()
    print("=" * 72)
    print(text)
    print("=" * 72)


def run_check(name, ok, detail=""):
    mark = PASS if ok else FAIL
    print(f"  {mark} {name}" + (f"   [{detail}]" if detail else ""))
    return ok


def main():
    all_passed = True

    # ---------------------------------------------------------------
    # SANITY 1 — Mass conservation (cheap; runs on every realization)
    # ---------------------------------------------------------------
    banner("SANITY CHECK 1 — Mass conservation across realizations and parameters")
    cells = [
        (4, "lognormal", 0.15),
        (8, "lognormal", 0.30),
        (12, "lognormal", 0.50),
        (16, "lognormal", 0.05),
        (20, "lognormal", 0.30),
        (4, "binomial", 0.40),
        (12, "binomial", 0.30),
        (20, "binomial", 0.20),
    ]
    for K, law, intermittency in cells:
        worst_dev = 0.0
        for r in range(20):  # 20 realizations per cell
            seed = cas.seed_for(K, law, intermittency, r)
            masses = cas.make_cascade(K, law, intermittency, seed)
            ok, total = cas.check_mass_conservation(masses)
            worst_dev = max(worst_dev, abs(total - 1.0))
            if not ok:
                all_passed &= run_check(
                    f"K={K}, {law}, intermittency={intermittency}, realization {r}",
                    False,
                    f"sum={total!r}",
                )
                break
        else:
            all_passed &= run_check(
                f"K={K}, {law}, intermittency={intermittency} (20 realizations)",
                True,
                f"max |sum-1| = {worst_dev:.2e}",
            )

    # ---------------------------------------------------------------
    # SANITY 2 — Deterministic-limit uniformity (LOAD-BEARING GATE)
    # ---------------------------------------------------------------
    banner("SANITY CHECK 2 — Deterministic limit (LOAD-BEARING GATE, halt on failure)")
    for K in [4, 8, 12, 16, 20]:
        for law in ["lognormal", "binomial"]:
            intermittency = cas.deterministic_limit_value(law)
            # Use a few different seeds — in the deterministic limit, the seed
            # should not matter (no randomness is consumed).
            for r in range(3):
                seed = cas.seed_for(K, law, intermittency, r)
                masses = cas.make_cascade(K, law, intermittency, seed)
                ok, mn, mx = cas.check_deterministic_uniform(masses, K)
                detail = f"min={mn:.6e}, max={mx:.6e}, expected={1.0/2**K:.6e}"
                if not run_check(
                    f"K={K}, {law}, deterministic-limit, realization {r}", ok, detail
                ):
                    all_passed = False
                    print()
                    print(f"  {FAIL} HALT: deterministic-limit gate failed. Stopping.")
                    return 1

    # ---------------------------------------------------------------
    # SANITY 1b — Reproducibility (same seed → same cascade)
    # ---------------------------------------------------------------
    banner("REPRODUCIBILITY — Same (K, law, intermittency, seed) → identical cascade")
    for K, law, intermittency in [(12, "lognormal", 0.30), (12, "binomial", 0.30)]:
        for r in range(3):
            seed = cas.seed_for(K, law, intermittency, r)
            ok = cas.check_reproducibility(K, law, intermittency, seed)
            all_passed &= run_check(
                f"K={K}, {law}, intermittency={intermittency}, realization {r}", ok
            )

    # ---------------------------------------------------------------
    # SEED DISTINCTNESS — Different realizations → different cascades
    # ---------------------------------------------------------------
    banner("SEED DISTINCTNESS — Different realization indices → different cascades")
    for K, law, intermittency in [(8, "lognormal", 0.30), (8, "binomial", 0.30)]:
        ok = cas.check_seed_distinctness(K, law, intermittency)
        all_passed &= run_check(f"K={K}, {law}, intermittency={intermittency}", ok)

    # ---------------------------------------------------------------
    # CROSS-SESSION SEED STABILITY — seed_for() is deterministic across calls
    # ---------------------------------------------------------------
    banner("CROSS-SESSION SEED STABILITY — seed_for() is deterministic")
    cases = [
        (12, "lognormal", 0.30, 0),
        (12, "lognormal", 0.30, 47),
        (20, "binomial", 0.20, 99),
    ]
    for K, law, intermittency, r in cases:
        s1 = cas.seed_for(K, law, intermittency, r)
        s2 = cas.seed_for(K, law, intermittency, r)
        all_passed &= run_check(
            f"seed_for({K}, {law!r}, {intermittency}, {r}) = {s1}", s1 == s2
        )

    # ---------------------------------------------------------------
    # Summary
    # ---------------------------------------------------------------
    banner("SUMMARY")
    print(f"  Overall: {PASS + ' ALL PASSED' if all_passed else FAIL + ' SOME FAILED'}")
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
