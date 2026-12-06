# -*- coding: utf-8 -*-
"""壁纸流 桌面版启动器
内置一个只监听 127.0.0.1 的静态服务，再用 Edge/Chrome 的 App 模式窗口打开，
没有地址栏、没有标签页，双击就是一个独立应用。
"""
import os, sys, socket, threading, subprocess, time, tempfile, urllib.request, urllib.parse
from datetime import datetime
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

LOG_DIR = os.path.join(os.environ.get('LOCALAPPDATA', tempfile.gettempdir()), 'BiZhiLiu')
LOG = os.path.join(LOG_DIR, 'launcher.log')

# 本地图库：新抓的壁纸都存这里，程序包不再随图库变大
LIB_DIR = os.environ.get('BZL_LIB') or r'D:\壁纸流图库\pics'
LAST_HIT = time.time()


def log(msg):
    try:
        os.makedirs(LOG_DIR, exist_ok=True)
        with open(LOG, 'a', encoding='utf-8') as f:
            f.write('[%s] %s\n' % (datetime.now().strftime('%Y-%m-%d %H:%M:%S'), msg))
    except Exception:
        pass


def base_dir():
    return getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))


def site_dir():
    here = os.path.dirname(os.path.abspath(__file__))
    cands = [
        os.path.join(base_dir(), 'site'),
        os.path.join(base_dir(), 'x_site'),
        os.path.join(here, '..', 'x_site'),
        here,
    ]
    for c in cands:
        c = os.path.abspath(c)
        if os.path.isfile(os.path.join(c, '壁纸.html')):
            return c
    for c in cands:
        c = os.path.abspath(c)
        if os.path.isdir(c):
            return c
    return here


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()

    # /pics/<name>：优先本地图库 D:\壁纸流图库\pics，找不到再回落到包内的 site/pics
    def translate_path(self, path):
        raw = urllib.parse.unquote(path.split('?', 1)[0])
        if raw.startswith('/pics/'):
            name = os.path.basename(raw)
            local = os.path.join(LIB_DIR, name)
            if os.path.isfile(local):
                return local
        return super().translate_path(path)

    def do_GET(self):
        global LAST_HIT
        LAST_HIT = time.time()
        if self.path.split('?', 1)[0] in ('/api/library', '/api/library.json'):
            self.send_library()
            return
        super().do_GET()

    def send_library(self):
        import json
        rows = []
        try:
            for fn in os.listdir(LIB_DIR):
                if fn.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')):
                    try:
                        mt = os.path.getmtime(os.path.join(LIB_DIR, fn))
                    except Exception:
                        mt = 0
                    rows.append((mt, fn))
        except Exception:
            pass
        # 最新入库的排最前，打开就是今天新抓的图
        rows.sort(reverse=True)
        names = ['pics/' + fn for _, fn in rows]
        body = json.dumps({'dir': LIB_DIR, 'count': len(names), 'items': names},
                          ensure_ascii=False).encode('utf-8')
        self.send_response(200)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def free_port():
    s = socket.socket()
    s.bind(('127.0.0.1', 0))
    p = s.getsockname()[1]
    s.close()
    return p


def find_browser():
    cands = [
        r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
        r'C:\Program Files\Microsoft\Edge\Application\msedge.exe',
        os.path.expandvars(r'%LOCALAPPDATA%\Microsoft\Edge\Application\msedge.exe'),
        r'C:\Program Files\Google\Chrome\Application\chrome.exe',
        r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe',
        os.path.expandvars(r'%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe'),
    ]
    for c in cands:
        if os.path.isfile(c):
            return c
    return None


def wait_ready(url, timeout=10):
    end = time.time() + timeout
    while time.time() < end:
        try:
            with urllib.request.urlopen(url, timeout=1) as r:
                if r.status == 200:
                    return True
        except Exception:
            time.sleep(0.15)
    return False


def main():
    try:
        root = site_dir()
        entry = '壁纸.html'
        if not os.path.isfile(os.path.join(root, entry)):
            entry = 'index.html'
        log('root=%s entry=%s frozen=%s' % (root, entry, getattr(sys, 'frozen', False)))

        port = free_port()
        handler = lambda *a, **kw: QuietHandler(*a, directory=root, **kw)
        httpd = ThreadingHTTPServer(('127.0.0.1', port), handler)
        threading.Thread(target=httpd.serve_forever, daemon=True).start()

        url = 'http://127.0.0.1:%d/%s' % (port, urllib.parse.quote(entry))
        if not wait_ready(url):
            log('server not ready: %s' % url)
        else:
            log('server ready: %s' % url)

        browser = find_browser()
        log('browser=%s' % browser)

        if not browser:
            import webbrowser
            webbrowser.open(url)
            time.sleep(3600 * 6)
            return

        profile = os.path.join(LOG_DIR, 'profile')
        os.makedirs(profile, exist_ok=True)

        args = [
            browser,
            '--app=' + url,
            '--window-size=460,900',
            '--window-position=120,60',
            '--user-data-dir=' + profile,
            '--no-first-run',
            '--no-default-browser-check',
            '--disable-features=Translate,PrivacySandboxSettings4',
            '--disable-sync',
        ]
        log('launch: %s' % ' '.join(args))
        proc = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        log('pid=%s' % proc.pid)
        t0 = time.time()
        try:
            proc.wait()
            el = time.time() - t0
            log('browser exited code=%s after %.1fs' % (proc.returncode, el))
            if el < 5:
                # 已有 Edge 实例接管了这次 --app 请求，本进程立即退出会让页面变白
                log('delegated to running edge, keep serving')
                while time.time() - LAST_HIT < 1800:
                    time.sleep(20)
        except KeyboardInterrupt:
            pass
        finally:
            httpd.shutdown()
    except Exception:
        import traceback
        log('FATAL\n' + traceback.format_exc())


if __name__ == '__main__':
    main()