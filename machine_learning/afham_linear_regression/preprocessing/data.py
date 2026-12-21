from pathlib import Path

import pandas as pd
from scripts.download import verify
from machine_learning.common.forecast import BUILDING, features


def prepare():
    verify()
    raw = Path('datasets/raw')
    meta = pd.read_csv(raw / 'metadata.csv').set_index('building_id').loc[BUILDING]
    if meta.primaryspaceusage != 'Education' or meta.electricity != 'Yes':
        raise ValueError('Unexpected meter metadata')
    energy = pd.read_csv(raw / 'electricity_cleaned.csv', usecols=['timestamp', BUILDING],
                         parse_dates=['timestamp'], index_col='timestamp')[BUILDING]
    weather = pd.read_csv(raw / 'weather.csv', parse_dates=['timestamp'])
    air = weather[weather.site_id == meta.site_id].set_index('timestamp').airTemperature
    index = pd.date_range('2016-01-01', '2018-01-01', freq='h', inclusive='left')
    if not energy.index.equals(index) or not air.index.is_unique or (energy < 0).any():
        raise ValueError('Invalid hourly index or meter values')
    # Carry short gaps forward for predictors only. Never impute the label.
    observed = energy.ffill(limit=3)
    temp = air.reindex(index).ffill(limit=3).shift(1)
    valid = energy.notna() & temp.notna() & observed.shift().rolling(168).count().eq(168)
    values = observed.tolist()
    rows = [dict(timestamp=t, kwh=energy[t], **features(t, values[j-168:j], temp[t]))
            for j,t in enumerate(index) if valid[t]]
    df = pd.DataFrame(rows).set_index('timestamp')
    if len(df) < 5000 or df.shape[1] < 11 or df.isna().any().any():
        raise ValueError('Insufficient complete training examples')
    a,b = int(.6*len(df)), int(.8*len(df))
    df['split'] = ['train']*a + ['validation']*(b-a) + ['test']*(len(df)-b)
    df.to_csv('datasets/processed/afham.csv')
    df[['split']].to_csv('datasets/splits/afham.csv')
    print('Missing meter hours', energy.isna().sum(), 'Missing temperature hours',
          air.reindex(index).isna().sum(), 'Usable', len(df))


if __name__ == '__main__':
    prepare()
