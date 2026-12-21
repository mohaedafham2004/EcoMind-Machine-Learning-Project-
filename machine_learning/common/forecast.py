"""One hour ahead, in the source site's local hourly clock."""
import math
from statistics import fmean

BUILDING = 'Eagle_education_Wesley'


def features(hour, history, temperature):
    """history ends immediately before the target hour."""
    if len(history) != 168 or hour.minute or hour.second or hour.microsecond or hour.tzinfo:
        raise ValueError('Expected 168 hourly kWh readings and a local hour boundary')
    h = math.tau * hour.hour / 24
    season = math.tau * (hour.month - 1) / 12
    return dict(lag1=history[-1], lag2=history[-2], lag24=history[-24],
                lag48=history[-48], lag168=history[0], mean6=fmean(history[-6:]),
                mean24=fmean(history[-24:]), hour_sin=math.sin(h), hour_cos=math.cos(h),
                month_sin=math.sin(season), month_cos=math.cos(season),
                weekend=int(hour.weekday() >= 5), temperature=temperature,
                cooling=max(temperature - 18, 0), heating=max(18 - temperature, 0))


def predict(model, row):
    return max(0., model['intercept'] + sum(w * row[k] for k, w in model['weights'].items()))
