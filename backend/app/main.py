import json
from datetime import datetime
from pathlib import Path
from typing import Annotated
from threading import Lock
from collections import Counter

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, ConfigDict, ValidationError
from machine_learning.common.forecast import features, predict, BUILDING

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / 'artifacts/trained_models'
model, replay = [json.loads((ART / name).read_text()) for name in ('model.json','replay.json')]
if model['building'] != BUILDING or not replay:
    raise RuntimeError('Invalid forecasting bundle')
app = FastAPI(title='EcoMind hourly electricity', version='1.0')
app.mount('/simulation',StaticFiles(directory=ROOT/'simulation',html=True))
counts = Counter()
lock = Lock()


class Request(BaseModel):
    model_config = ConfigDict(extra='forbid',allow_inf_nan=False)
    target_hour: datetime
    history_kwh: list[Annotated[float, Field(ge=0, le=1e6)]] = Field(min_length=168,max_length=168)
    previous_temperature_c: float = Field(ge=-80,le=65)


def result(hour, row):
    outside = [k for k,(lo,hi) in model['bounds'].items() if not lo <= row[k] <= hi]
    value = predict(model,row)
    with lock:
        counts['forecasts'] += 1
        counts['outside_training_range'] += int(bool(outside))
    return dict(building=BUILDING,target_hour=hour,forecast_kwh=round(value,3),
                outside_training_range=outside,status='provisional')


@app.get('/')
def home():
    return FileResponse(ROOT/'backend/app/replay.html')


@app.get('/health')
def health():
    return dict(status='ok',building=BUILDING,source=model['revision'],replay_hours=len(replay))


@app.get('/monitor')
def monitor():
    with lock:
        total = counts['forecasts']
        rate = counts['outside_training_range']/max(total,1)
        return dict(counts=dict(counts),out_of_range_rate=rate,review=total>=24 and rate>.2)


@app.get('/replay/{hour}')
def historical(hour:int):
    if not 0 <= hour < len(replay):
        raise HTTPException(404,'Hour outside replay')
    sample = replay[hour]
    return result(sample['hour'],sample['features'])


@app.post('/predict')
def forecast(req:Request):
    try:
        row = features(req.target_hour,req.history_kwh,req.previous_temperature_c)
    except ValueError as exc:
        raise HTTPException(422,str(exc)) from exc
    return result(req.target_hour.isoformat(),row)


@app.websocket('/ws')
async def stream(ws:WebSocket):
    await ws.accept()
    try:
        while True:
            try:
                message = await ws.receive_json()
                if isinstance(message,dict) and set(message)=={'replay'} and type(message['replay']) is int:
                    response = historical(message['replay'])
                else:
                    response = forecast(Request.model_validate(message))
                await ws.send_json(response)
            except (ValidationError,HTTPException,ValueError):
                await ws.send_json({'error':'Invalid hour or forecast input'})
    except WebSocketDisconnect:
        pass
