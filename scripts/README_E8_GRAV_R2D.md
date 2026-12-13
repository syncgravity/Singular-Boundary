# E8-X-GRAV-R2D runbook: checkpointed boundary-to-interior hierarchy

Scope: exact local moments of the zero-field Dirac operator on the infinite E8 -> H4+H4' model set, and statistics of its 2I x 2I orbit classes. No continuum Yang-Mills, OS positivity, mass-gap or gravity claim. The Clay problem is open and unclaimed. Every pre-registered definition of E8-X-GRAV-R2C is unchanged; the new gates and tests are fixed in the script docstring before any R2D run.

Status: the script has been tested only on small radii (|x|^2 <= 18) in the cloud container. **No R2D result exists yet**, so nothing about R2D is in the ledger.

## Files
- `run_e8_boundary_hierarchy_r2d.py` the script (numpy and scipy only).
- `e8_r2d_inputs.json` the 240 roots, the 1200 window facets, r_in and the gamma matrices. Extracted from `research/verification/e8_exact/12_grav_common.py` and `02_zero_modes_symmetry.py`; the 3218 facet rows of the original table contain duplicates, and the 1200 distinct rows give identical depths (checked on 20000 random points, difference 0.0).

## Run
```
pip3 install numpy scipy
cd scripts
python3 run_e8_boundary_hierarchy_r2d.py --checkpoint-dir ../R2D_RUN --max-x2 250 --step-x2 25 --workers 6 --time-limit-sec 28800
```
Resume after a pause, a crash or a closed laptop (same `--step-x2` and `--with-m10`):
```
python3 run_e8_boundary_hierarchy_r2d.py --checkpoint-dir ../R2D_RUN --max-x2 250 --step-x2 25 --workers 6 --resume
```
Final statistics from whatever is checkpointed (20000 permutations, the pre-registered count):
```
python3 run_e8_boundary_hierarchy_r2d.py --checkpoint-dir ../R2D_RUN --analyze-only --nperm 20000
```
Flags: `--max-x2` upper bound of |x|^2; `--step-x2` block width; `--checkpoint-dir`; `--time-limit-sec` (0 = none; checked between layers, classes and blocks, and a block is not started if its estimated time exceeds the budget); `--resume`; `--workers` processes for the class moments; `--with-m10` adds m10 = ||H^5 V||^2 (a 5-hop ball, much more memory and time; withheld per class if the two representatives differ by 1e-12 or more); `--nperm` permutations for provisional statistics.

A good first run: `--max-x2 100 --step-x2 25`. It reproduces the 72 R2C classes and the R2C pooled values, which checks your machine and the script against the record. Then continue to 250 with `--resume --max-x2 250`.

## What is saved (checkpoint dir)
- `state.json` progress, block table with N, N/R^4 and late finds per block.
- `blocks/block_XXXX.npz` and `.json` sites and class table of each finished block. An unfinished block is discarded, so a stop never loses a completed block.
- `classes.jsonl` one line per class with m2..m8 (and m10), ratios, representative spread and the D2 residual. Appended and fsynced per class; a half-written last line after a crash is ignored.
- `families_summary.json` D1/D2 gates, completeness audit, hierarchy bands B0-B4, the dW locus, the within-degree tests for families with >= 3, >= 4 and >= 5 classes, the partial test S1 and the cross-degree test S2. It is provisional (nperm 2000) after each block.

## Measured on the cloud container (2 cores), for planning
- Blocks to |x|^2 <= 18: seconds. Moments: 10 to 12 s per class with two representatives.
- The extension to |x|^2 <= 250 is larger than R2C (184,321 sites took 1724 s there). The site count grows like |x|^2 (N/R^4 is about 19), so expect roughly six times as many sites as at 100. That is an estimate, not a measurement; the block table in `state.json` records the real times.

## How to read the output
- `completeness.stable` is true only if the last four block-bound values of N/R^4 lie within 1.5% of their mean. `late_finds_total > 0` means an earlier shell was not closed when it was recorded. The enumeration is radius-restricted; exhaustiveness beyond |x| = 5.09 is not proved.
- Per threshold, `verdict` follows the R2C rule (CONFIRMED, REFUTED-BOUNDED, MIXED, or INCOMPLETE with fewer than 4 families). `abs_pooled_rho_progression` and `strictly_increasing_with_moment_order` answer whether q4 stays null while q6, q8 (q10) strengthen.
- `partial_omega_given_y2_x2` and `cross_degree_S2` say whether Omega can be separated from |y|^2 and |x|^2. `NOT_SEPARABLE` and `INSUFFICIENT` are findings, not failures.
- The cos 36 deg identity is not tested: its definition for this operator is not fixed in the record. The raw m2..m8 are kept so it can be tested later.
- Send the final `families_summary.json` and `state.json` back and I will record the result under E8-X-GRAV-R2D with the verdict the rule gives, including a negative or MIXED one.

Do not commit the checkpoint directory: it holds .npz block files (this repository tracks *.npz with Git LFS) and is large. Keep it outside the repository or in .gitignore.
