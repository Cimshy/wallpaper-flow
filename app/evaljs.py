# -*- coding: utf-8 -*-
"""CDP 页面内求值，排查用。用法: python evaljs.py <url> "<js表达式>" [等待秒]"""
import json, subprocess, sys, time, os, urllib.request
import websocket

URL, EXPR = sys.argv[1], sys.argv[2]
WAIT = float(sys.argv[3]) if len(sys.argv) > 3 else 5.0
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
PORT = 9334
PROFILE = os.path.join(os.environ.get('TEMP', '.'), 'cdp_eval_profile')

proc = subprocess.Popen([EDGE, '--headless=new', '--disable-gpu', '--remote-debugging-port=%d' % PORT,
                         '--user-data-dir=' + PROFILE, 'about:blank'],
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
end = time.time() + 15
while time.time() < end:
    try:
        urllib.request.urlopen('http://127.0.0.1:%d/json/version' % PORT, timeout=1).read()
        break
    except Exception:
        time.sleep(0.3)
pages = json.load(urllib.request.urlopen('http://127.0.0.1:%d/json/list' % PORT, timeout=5))
ws = websocket.create_connection([p for p in pages if p['type'] == 'page'][0]['webSocketDebuggerUrl'], timeout=60)
_id = [0]

def send(method, **params):
    _id[0] += 1
    ws.send(json.dumps({'id': _id[0], 'method': method, 'params': params}))
    while True:
        msg = json.loads(ws.recv())
        if msg.get('id') == _id[0]:
            return msg

send('Runtime.enable')
send('Page.enable')
send('Page.navigate', url=URL)
time.sleep(WAIT)
r = send('Runtime.evaluate', expression=EXPR, returnByValue=True, awaitPromise=True)
print(json.dumps(r.get('result', {}).get('result', {}).get('value'), ensure_ascii=False, indent=1))
ws.close()
proc.terminate()