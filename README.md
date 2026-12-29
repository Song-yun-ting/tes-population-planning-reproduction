# A Fixed-Layout Current Adjustment Method with Quantified Targeting Improvements for Population-Based Transcranial Electrical Stimulation

This repository provides the numerical inputs, reference tables and analysis scripts for a retrospective simulation using 38 MRI-derived head models and two motor targets. The original anatomical resource is [Boayue et al. on OSF](https://doi.org/10.17605/OSF.IO/EXBD5) ([data description](https://doi.org/10.12688/f1000research.15125.2)).

## Reproduce the numerical results

Download the full repository, including [study-data.zip](study-data.zip). Leave that file compressed. From the repository root, use Python 3.13 (tested with 3.13.9) and run the following commands on macOS or Linux.

```sh
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python reproduce.py
```

On Windows, use `py -3.13 -m venv .venv` and activate with `.venv\Scripts\activate.bat` in Command Prompt. Run with assertions enabled. The script verifies the archive against [SHA256SUMS](SHA256SUMS) and extracts it into a new directory. Use `python reproduce.py --out replay-2` for another run. No original MRI files, external drives or further study downloads are needed for this replay.

A successful run writes `replay/verified.json` after checking the six reference tables. The CSV comparisons use absolute and relative tolerances of 1e-8 for floating-point values. The individual adaptation comparison covers the baseline, selected and scaling losses and both recovery fractions.

| Check | Expected result |
| --- | --- |
| Six electrodes lower the worst loss with frozen currents | 36 of 100 matched pairs |
| Six electrodes lower the worst loss after shared fixed-layout optimization | 93 of 100 pairs |
| Shared current gain exceeds the additional relocation gain | 180 of 200 plans |
| Median individual gain retained at 0.01 mA | 98.2% of fixed-layout gain and 64.7% of free-layout gain |
| Shared current gain exceeds relocation gain at weights 0.005, 0.01, 0.05 and 0.1 | 174, 180, 177 and 163 of 200 |

## Find the data

Open study-data.zip directly to inspect the six CSVs in `reference/`. After a run, paths below are relative to `replay/transfer_study_v1/`.

| File or directory | Contents |
| --- | --- |
| `data/frozen/external_replication_v1/qa_exclude_fz_v2/coefficients_38_no_Fz.npz` | Quadratic loss coefficients, candidate order, target names and neutral model IDs. For non-Cz currents x in mA, loss is xᵀQx − 2rᵀx + 1. Cz balances the other currents. |
| `results/plan_sources.json` | Training and held-out IDs, layouts and current vectors for each plan |
| `results/plans.csv`, `results/budget_pairs.csv` | Shared losses, numerical bounds, and six-minus-four paired differences |
| `results/model_specific.csv` | Continuous benchmarks for 1,600 plan–model evaluations |
| `mri_adaptation_v1/results/evaluations.csv` | Three grid spacings and 4,800 simulated evaluations |
| `review_addendum/mri_0p01mA_field_metrics.csv` | Target and off-target metrics in mV/m and composite loss for four prescription stages |
| `lambda_sensitivity_v1/results/` | Group and individual records by weight and the summary for Table S1 |
| `audit/verification.json`, `mri_adaptation_v1/audit/verification.json` | Numerical checks and integer current replay |

W0, S, F and O denote direct transfer, scaling, fixed-layout optimization and free-layout optimization. C = W0 − F and L = F − O. The split index is `repeat`. The two budgets share a target, training size and split. Repeated splits reuse models. Shared optimization uses held-out anatomy retrospectively. Individual recovery fractions use the quantized original as the baseline.

## Scope of the replay

The pipeline scores archived planning solutions, verifies bounds and current feasibility, rechecks individual optima, reruns grid adaptation, and reconstructs field metrics from separate target and off-target coefficients in `replay/external_replication_v1/fields/`. It rebuilds the sensitivity summaries from 160 archived group checkpoints. It generates numerical plots and the supplementary weight figure. Plot filenames retain earlier numbering and may differ from manuscript numbering.

The replay starts after finite-element modeling and group optimization. It does not rerun SimNIBS, repeat the complete group search or reproduce the anatomical illustrations and cortical surface maps. The separate search scripts use CVXPY and Clarabel. The surface maps require anatomy records and vertex-level lead fields outside this release.

The derived data use project-specific model codes. The package omits the source ID mapping, diagnostic labels, MRI volumes and identifiable head geometry. These results describe computational scenarios only.
