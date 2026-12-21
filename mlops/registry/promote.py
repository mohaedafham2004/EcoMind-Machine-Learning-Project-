"""Explicit manual promotion. The API never reads an unreviewed run directory."""
import argparse
import json
from pathlib import Path
import shutil

parser = argparse.ArgumentParser()
parser.add_argument('--reviewed', required=True, action='store_true')
parser.parse_args()
src = Path('.runtime/candidate')
metrics = json.loads((src/'metrics.json').read_text())
if not metrics['test']['mae'] < metrics['lag1']['mae']:
    raise SystemExit('Candidate fails persistence comparison')
for name in ('model.json','replay.json','statistics.csv','correlations.csv','metrics.json','analysis.png'):
    folder = 'trained_models' if name in ('model.json','replay.json') else 'evaluation_reports/afham'
    dest = Path('artifacts')/folder
    dest.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(src/name,dest/name)
