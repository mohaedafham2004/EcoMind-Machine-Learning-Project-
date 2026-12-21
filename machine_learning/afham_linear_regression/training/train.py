"""Select OLS features on validation, then evaluate a frozen predictor."""
import json
from pathlib import Path
import time
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score
from machine_learning.common.forecast import BUILDING, predict
from scripts.download import REV


def score(y, p):
    return dict(mae=mean_absolute_error(y,p), rmse=root_mean_squared_error(y,p), r2=r2_score(y,p))


def save(path, obj):
    path.write_text(json.dumps(obj, indent=2, allow_nan=False), encoding='utf8')


def train():
    import mlflow
    out = Path('.runtime/candidate')
    out.mkdir(exist_ok=True, parents=True)
    df = pd.read_csv('datasets/processed/afham.csv', index_col=0, parse_dates=True)
    tr, val, test = [df[df.split == s] for s in ['train','validation','test']]
    if not tr.index.max() < val.index.min() < test.index.min() or not df.index.is_monotonic_increasing:
        raise ValueError('Chronology error')
    cols = df.columns.drop(['kwh','split']).tolist()
    report = {'building': BUILDING, 'source_revision': REV, 'splits': {}, 'validation': {}}
    for part in [tr,val,test]:
        report['splits'][part.split.iloc[0]] = [len(part), str(part.index.min()), str(part.index.max())]
    tr.drop(columns='split').describe().T.to_csv(out/'statistics.csv')
    tr.drop(columns='split').corr().to_csv(out/'correlations.csv')
    candidates = {'lags':cols[:7], 'calendar':cols[:12], 'weather':cols}
    fits = {}
    for name, fields in candidates.items():
        fit = LinearRegression().fit(tr[fields],tr.kwh)
        fits[name] = fit
        report['validation'][name] = score(val.kwh,fit.predict(val[fields]).clip(0))
    best = min(candidates,key=lambda k:report['validation'][k]['mae'])
    fields = candidates[best]
    fit = fits[best]
    model = dict(building=BUILDING, revision=REV, intercept=fit.intercept_,
                 weights=dict(zip(fields,fit.coef_)), bounds={c: [tr[c].min().item(),tr[c].max().item()] for c in cols})
    report['selected'] = best
    report['train'] = score(tr.kwh, fit.predict(tr[fields]).clip(0))
    rows = test[cols].to_dict('records')
    start = time.perf_counter()
    pred = np.array([predict(model,row) for row in rows])
    report['mean_scoring_us'] = (time.perf_counter()-start)*1e6/len(rows)
    np.testing.assert_allclose(pred,fit.predict(test[fields]).clip(0),atol=1e-8)
    report['test'] = score(test.kwh,pred)
    for lag in ['lag1','lag24','lag168']:
        report[lag] = score(test.kwh,test[lag])
    report['p95_absolute_error'] = float(np.percentile(abs(pred-test.kwh),95))
    report['weekend_mae'] = {str(k):float(abs(pred-test.kwh)[test.weekend==k].mean()) for k in [0,1]}
    display = pd.DataFrame({'observed':test.kwh,'forecast':pred})
    display.to_csv(out/'test_predictions.csv')
    save(out/'model.json', model)
    save(out/'metrics.json', report)
    # One continuous holdout segment for the simulator. Store only past inputs.
    continuous = test.index.to_series().diff().ne(pd.Timedelta(hours=1)).cumsum()
    replay = test[continuous==continuous.value_counts().idxmax()].iloc[:168]
    save(out/'replay.json', [{'hour':str(t),'features':row} for t,row in zip(replay.index,replay[cols].to_dict('records'))])
    fig, axes = plt.subplots(2,2,figsize=(12,7),layout='constrained')
    tr.kwh.hist(ax=axes[0,0],bins=40,color='#197263',grid=False)
    axes[0,0].set(title='Training distribution',xlabel='Hourly electricity (kWh)',ylabel='Hours')
    tr.groupby(tr.index.hour).kwh.mean().plot(ax=axes[0,1],color='#197263')
    axes[0,1].set(title='Training day profile',xlabel='Local hour',ylabel='Mean kWh')
    display.loc[replay.index].plot(ax=axes[1,0],color=['#203140','#d47214'])
    axes[1,0].set(title='Held-out hourly forecasts',ylabel='kWh',xlabel='Local date')
    axes[1,1].scatter(pred,test.kwh-pred,s=4,alpha=.28,color='#197263')
    axes[1,1].axhline(0,color='black',lw=.75)
    axes[1,1].set(title='Holdout residuals',xlabel='Forecast (kWh)',ylabel='Observed minus forecast (kWh)')
    fig.suptitle(BUILDING.replace('_',' ')+'  /  One-hour electricity forecast')
    fig.savefig(out/'analysis.png',dpi=140)
    print(json.dumps(report,indent=2))
    mlflow.set_tracking_uri(os.getenv('MLFLOW_TRACKING_URI','sqlite:///.runtime/mlflow.db'))
    mlflow.set_experiment('EcoMind-Afham')
    with mlflow.start_run() as run:
        mlflow.log_params(dict(source=REV,building=BUILDING,features=best,algorithm='OLS'))
        mlflow.log_metrics(report['test'])
        mlflow.log_metrics({'val_'+k:v['mae'] for k,v in report['validation'].items()})
        mlflow.log_artifacts(str(out),'reports')
        mlflow.sklearn.log_model(fit,name='linear',registered_model_name='EcoMind-Afham-candidate',
                                 input_example=tr[fields].head(2))
        print('Candidate run',run.info.run_id)


if __name__ == '__main__':
    train()
