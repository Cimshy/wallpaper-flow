# -*- coding: utf-8 -*-
"""抓页面 JS 异常。用法: python errs.py <url> [等待秒]"""
import json, subprocess, sys, time, os, urllib.request
import websocket

URL = sys.argv[1]
WAIT = float(sys.argv[2]) if len(sys.argv) > 2 else 6.0
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
PORT = 9335
PROFILE = os.path.join(os.environ.get('TEMP', '.'), 'cdp_err_profile')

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
ws = websocket.create_connection([p for p in pages if p['type'] == 'page'][0]['webSocketDebuggerUrl'], timeout=30)
_id = [0]

def send(method, **params):
    _id[0] += 1
    ws.send(json.dumps({'id': _id[0], 'method': method, 'params': params}))

send('Runtime.enable')
send('Log.enable')
send('Page.enable')
send('Page.navigate', url=URL)

end = time.time() + WAIT
while time.time() < end:
    try:
        msg = json.loads(ws.recv())
    except Exception:
        break
    m = msg.get('method')
    if m == 'Runtime.exceptionThrown':
        d = msg['params']['exceptionDetails']
        print('EXCEPTION line', d.get('lineNumber'), d.get('text'))
        print('  ', (d.get('exception') or {}).get('description', '')[:400])
    elif m == 'Log.entryAdded':
        e = msg['params']['entry']
        if e.get('level') in ('error', 'warning'):
            print('LOG', e.get('level'), e.get('text', '')[:300])
print('done')
ws.close()
proc.terminate()