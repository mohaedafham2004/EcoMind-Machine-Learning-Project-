"""Exercise a running service through real HTTP and WebSocket connections."""
import json
import sys
from urllib.request import urlopen
from websockets.sync.client import connect

base = sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8430'


def get(path):
    with urlopen(base+path,timeout=10) as response:
        return response.read()


assert b'/simulation/' in get('/')
assert b'elapsedHours' in get('/simulation/')
hours = json.loads(get('/health'))['replay_hours']
with connect(base.replace('http','ws',1)+'/ws',proxy=None) as ws:
    for i in [0,1,hours-1]:
        ws.send(json.dumps({'replay':i}))
        assert json.loads(ws.recv(timeout=10)) == json.loads(get(f'/replay/{i}'))
print('Simulator and HTTP/WebSocket replay agree across',hours,'available hours')
