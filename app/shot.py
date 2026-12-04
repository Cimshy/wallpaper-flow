# -*- coding: utf-8 -*-
"""用 CDP 截真实渲染图（等页面稳定后再截），可用于验证手机尺寸布局。
用法: python shot.py <url> <out.png> [宽] [高] [等待秒]
"""
import base64, json, subprocess, sys, time, os, urllib.request
import websocket

URL = sys.argv[1]
OUT = sys.argv[2]
W = int(sys.argv[3]) if len(sys.argv) > 3 else 390
H = int(sys.argv[4]) if len(sys.argv) > 4 else 844
WAIT = float(sys.argv[5]) if len(sys.argv) > 5 else 6.0

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
PORT = 9333
PROFILE = os.path.join(os.environ.get('TEMP', '.'), 'cdp_shot_profile')

proc = subprocess.Popen([EDGE, '--headless=new', '--disable-gpu', '--hide-scrollbars',
                         '--remote-debugging-port=%d' % PORT,
                         '--user-data-dir=' + PROFILE,
                         '--window-size=%d,%d' % (W, H), 'about:blank'],
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def wait_devtools(timeout=15):
    end = time.time() + timeout
    while time.time() < end:
        try:
            with urllib.request.urlopen('http://127.0.0.1:%d/json/version' % PORT, timeout=1) as r:
                return json.load(r)
        except Exception:
            time.sleep(0.3)
    raise SystemExit('devtools 未就绪')

wait_devtools()
with urllib.request.urlopen('http://127.0.0.1:%d/json/list' % PORT, timeout=5) as r:
    pages = json.load(r)
ws_url = [p for p in pages if p['type'] == 'page'][0]['webSocketDebuggerUrl']

ws = websocket.create_connection(ws_url, timeout=60)
_id = [0]

def send(method, **params):
    _id[0] += 1
    ws.send(json.dumps({'id': _id[0], 'method': method, 'params': params}))
    while True:
        msg = json.loads(ws.recv())
        if msg.get('id') == _id[0]:
            return msg.get('result', {})

send('Page.enable')
send('Emulation.setDeviceMetricsOverride', width=W, height=H, deviceScaleFactor=2, mobile=True)
send('Page.navigate', url=URL)
time.sleep(WAIT)
shot = send('Page.captureScreenshot', format='png')
with open(OUT, 'wb') as f:
    f.write(base64.b64decode(shot['data']))
print('saved', OUT, os.path.getsize(OUT))
ws.close()
proc.terminate()