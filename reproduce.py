"""Replay the numerical study in a new directory without changing source files."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile

import pandas as pd

ROOT = Path(__file__).resolve().parent
STUDY = 'transfer_study_v1'


def compare(ref, actual, keys, columns=None):
    expected = pd.read_csv(ref).set_index(keys, verify_integrity=True).sort_index()
    result = actual.set_index(keys, verify_integrity=True).sort_index()
    if columns is None:
        columns = list(expected)
    pd.testing.assert_frame_equal(expected[columns], result[columns],
                                  check_dtype=False, atol=1e-8, rtol=1e-8)
    print(f'Passed {ref.name}: {len(expected)} rows', flush=True)


def validate(out):
    ref = out / 'reference'
    study = out / STUDY
    for name, keys in [('plans.csv', ['case_id']),
                       ('budget_pairs.csv', ['repeat', 'target', 'n_train']),
                       ('model_specific.csv', ['case_id', 'subject'])]:
        compare(ref / name, pd.read_csv(study / 'results' / name), keys)
    name = 'mri_0p01mA_field_metrics.csv'
    compare(ref / name, pd.read_csv(study / 'review_addendum' / name),
            ['case_id', 'subject', 'stage'])
    scores = pd.read_csv(study / 'mri_adaptation_v1/results/evaluations.csv')
    primary = scores.loc[scores.step_mA == 0.01]
    compare(ref / 'primary_with_amplitude_fallback.csv', primary,
            ['case_id', 'subject'], ['baseline_loss', 'adapted_loss', 'amplitude_loss',
                                    'full_recovery', 'current_recovery'])
    weights = pd.read_csv(study / 'lambda_sensitivity_v1/results/summary.csv')
    compare(ref / 'summary.csv', weights, ['lambda'])
    plans = pd.read_csv(study / 'results/plans.csv')
    paired = plans.pivot(index=['repeat','target','n_train'], columns='K')
    wins = int((paired.W0[6] < paired.W0[4]).sum())
    fixed = int((paired.F_upper[6] < paired.F_lower[4]).sum())
    dominant = int((plans.W0 - plans.F_upper > plans.F_upper - plans.O_lower).sum())
    medians = [round(float(100 * primary[c].median()), 1)
               for c in ('current_recovery', 'full_recovery')]
    assert (wins, fixed, dominant, medians) == (36, 93, 180, [98.2, 64.7])
    assert weights.group_current_dominant.tolist() == [174, 180, 177, 163]
    report = dict(direct_wins=wins, fixed_wins=fixed, current_dominant=dominant,
                  median_fixed_percent=medians[0], median_free_percent=medians[1])
    (out / 'verified.json').write_text(json.dumps(report, indent=2) + '\n')
    print(report)


def main():
    if not __debug__:
        raise SystemExit('Re-run without Python optimization so numerical checks are enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=Path('replay'))
    args = parser.parse_args()
    out = args.out.resolve()
    archive = ROOT / 'study-data.zip'
    if hashlib.sha256(archive.read_bytes()).hexdigest() != (ROOT / 'SHA256SUMS').read_text().split()[0]:
        raise SystemExit('Data checksum mismatch. Download the archive from the same revision.')
    if out.exists():
        raise SystemExit('Choose a new directory with --out to preserve previous files.')
    out.mkdir(parents=True)
    study = out / STUDY
    mri = study / 'mri_adaptation_v1'
    for folder in ('code', 'mri_adaptation_v1/code', 'review_addendum', 'lambda_sensitivity_v1'):
        target = study / folder
        target.mkdir(parents=True)
        for script in (ROOT / STUDY / folder).glob('*.py'):
            shutil.copyfile(script, target / script.name)
    shutil.copyfile(ROOT / STUDY / 'mri_adaptation_v1/PROTOCOL.md', mri / 'PROTOCOL.md')
    for d in (study / 'figures', mri / 'audit', mri / 'results'):
        d.mkdir()
    with zipfile.ZipFile(archive) as inputs:
        inputs.extractall(out)
    for script in ('code/analyze.py', 'code/verify.py', 'mri_adaptation_v1/code/run.py',
                   'mri_adaptation_v1/code/verify.py', 'review_addendum/reconstruct_field_metrics.py',
                   'lambda_sensitivity_v1/run.py', 'lambda_sensitivity_v1/plot_summary.py',
                   'code/figures.py', 'review_addendum/plot_recovery_stages.py'):
        print('Running', script, flush=True)
        subprocess.run([sys.executable, str(study / script)], check=True, cwd=out)
    validate(out)


if __name__ == '__main__':
    main()
