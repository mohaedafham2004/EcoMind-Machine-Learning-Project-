import unittest
from datetime import datetime
from fastapi.testclient import TestClient
from backend.app.main import app, model, replay
from machine_learning.common.forecast import features, predict

client = TestClient(app)
sample = dict(target_hour='2017-10-03T10:00:00',history_kwh=list(range(1,169)),previous_temperature_c=20)


class ForecastTests(unittest.TestCase):
    def test_alignment(self):
        row = features(datetime(2017,10,3,10),sample['history_kwh'],20)
        self.assertEqual([row[k] for k in ('lag1','lag24','lag168','mean6','weekend')],[168,145,1,165.5,0])
        self.assertEqual(row['cooling'],2)

    def test_reject_bad_inputs(self):
        for patch in [dict(history_kwh=[1]),dict(history_kwh=[-1]*168),dict(target_hour='2017-10-01T12:30'),
                      dict(previous_temperature_c=80),dict(occupants=12)]:
            self.assertEqual(client.post('/predict',json=sample|patch).status_code,422)

    def test_parity(self):
        response = client.post('/predict',json=sample)
        self.assertEqual(response.status_code,200)
        with client.websocket_connect('/ws') as ws:
            ws.send_json({})
            self.assertIn('error',ws.receive_json())
            ws.send_json(sample)
            self.assertEqual(ws.receive_json(),response.json())
            ws.send_json({'replay':0})
            self.assertEqual(ws.receive_json(),client.get('/replay/0').json())
        self.assertTrue(response.json()['outside_training_range'])
        self.assertGreater(client.get('/monitor').json()['counts']['forecasts'],0)

    def test_simulator(self):
        self.assertIn('/simulation/',client.get('/').text)
        self.assertIn('window.elapsedHours',client.get('/simulation/').text)
        self.assertEqual(client.get('/health').json()['replay_hours'],len(replay))
        self.assertEqual(client.get('/replay/-1').status_code,404)

    def test_holdout(self):
        for record in replay:
            self.assertGreaterEqual(predict(model,record['features']),0)
        self.assertEqual(predict({'intercept':-1,'weights':{}},{}),0)
