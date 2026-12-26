#!/usr/bin/env python3
"""Deterministic page -> mp4 renderer. Pure standard library + Chrome/Chromium + ffmpeg.

usage: render.py pub/combo.html out.mp4 pub/combo.mp3 SECONDS [--fps 30] [--workers 4]

Each worker drives its own headless browser over the DevTools protocol (a tiny built-in WebSocket client, no pip
packages): window.seek(t) + Page.captureScreenshot for its share of the frames. Output is frame-exact and does not depend
on machine speed. Flatpak Chrome note: every instance leaves a dir in /run/user/$UID/.flatpak; prefer a native Chromium
on small-tmpfs setups and keep --workers modest."""
import argparse, base64, functools, http.server, json, os, shutil, socket, struct, subprocess, sys
import tempfile, threading, time, urllib.request
from concurrent.futures import ThreadPoolExecutor

CHROME_CANDIDATES = ['google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser', 'chrome', 'brave-browser', 'microsoft-edge',
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/Applications/Chromium.app/Contents/MacOS/Chromium',
    '/Applications/Brave Browser.app/Contents/MacOS/Brave Browser', '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge']

def find_chrome():
    for c in CHROME_CANDIDATES:
        p = shutil.which(c) or (c if os.path.exists(c) else None)
        if p: return p
    return None

class WS:
    """Minimal RFC6455 client: text frames only, enough for CDP."""
    def __init__(self, url):
        assert url.startswith('ws://'), url
        hostport, _, path = url[5:].partition('/'); host, _, port = hostport.partition(':')
        self.s = socket.create_connection((host, int(port)), timeout=60)
        key = base64.b64encode(os.urandom(16)).decode()
        self.s.sendall((f'GET /{path} HTTP/1.1\r\nHost: {hostport}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n'
                        f'Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n').encode())
        buf = b''
        while b'\r\n\r\n' not in buf: buf += self.s.recv(4096)
        head, _, self.rest = buf.partition(b'\r\n\r\n')
        if b' 101 ' not in head.split(b'\r\n')[0]: raise RuntimeError('ws handshake failed: ' + head.decode(errors='ignore'))
    def _read(self, n):
        out = b''
        while len(out) < n:
            if self.rest:
                take = self.rest[:n - len(out)]; self.rest = self.rest[len(take):]; out += take; continue
            chunk = self.s.recv(max(65536, n - len(out)))
            if not chunk: raise ConnectionError('ws closed')
            self.rest = chunk
        return out
    def send(self, text):
        data = text.encode(); n = len(data); mask = os.urandom(4)
        hdr = b'\x81' + (bytes([0x80 | n]) if n < 126 else b'\xfe' + struct.pack('>H', n) if n < 65536 else b'\xff' + struct.pack('>Q', n))
        # first byte of length field must carry the mask bit: patch accordingly
        if n < 126: pass
        elif n < 65536: hdr = b'\x81' + bytes([0x80 | 126]) + struct.pack('>H', n)
        else: hdr = b'\x81' + bytes([0x80 | 127]) + struct.pack('>Q', n)
        self.s.sendall(hdr + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(data)))
    def recv(self):
        msg = b''
        while True:
            b1, b2 = self._read(2); op = b1 & 15; fin = b1 & 128; n = b2 & 127
            if n == 126: n = struct.unpack('>H', self._read(2))[0]
            elif n == 127: n = struct.unpack('>Q', self._read(8))[0]
            payload = self._read(n)
            if op == 8: raise ConnectionError('ws closed by peer')
            if op == 9: continue
            msg += payload
            if fin: return msg.decode()
    def close(self):
        try: self.s.close()
        except Exception: pass

class CDP:
    def __init__(self, ws): self.ws = ws; self.i = 0
    def call(self, method, **params):
        self.i += 1; self.ws.send(json.dumps(dict(id=self.i, method=method, params=params)))
        while True:
            r = json.loads(self.ws.recv())
            if r.get('id') == self.i:
                if 'error' in r: raise RuntimeError(r['error'])
                return r.get('result', {})

def flatpak_cleanup(before):
    """Chrome installed as a Flatpak leaves one dir per instance in /run/user/UID/.flatpak; remove the dead ones we created."""
    base = f'/run/user/{os.getuid()}/.flatpak'
    if not os.path.isdir(base): return
    try:
        live = set(subprocess.run(['flatpak', 'ps', '--columns=instance'], capture_output=True, text=True, timeout=20).stdout.split())
    except Exception:
        return
    for d in set(os.listdir(base)) - before:
        if d.replace('-private', '') not in live: shutil.rmtree(os.path.join(base, d), ignore_errors=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('page'); ap.add_argument('out'); ap.add_argument('audio'); ap.add_argument('seconds', type=float)
    ap.add_argument('--fps', type=int, default=30); ap.add_argument('--workers', type=int, default=4)
    ap.add_argument('--quiet', action='store_true')
    a = ap.parse_args()
    chrome = find_chrome()
    if not chrome: sys.exit('No Chrome/Chromium/Edge/Brave found. Install one, or use --no-video (the HTML page is already shareable).')
    if not shutil.which('ffmpeg'): sys.exit('ffmpeg not found (brew install ffmpeg / apt install ffmpeg).')
    page = os.path.abspath(a.page); root = os.path.dirname(page)
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *x, **k): pass
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=root))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f'http://127.0.0.1:{srv.server_address[1]}/{os.path.basename(page)}?cap=1'
    fd = a.out + '.frames'; shutil.rmtree(fd, ignore_errors=True); os.makedirs(fd)
    fpbase = f'/run/user/{os.getuid()}/.flatpak'; before = set(os.listdir(fpbase)) if os.path.isdir(fpbase) else set()
    nf = int(a.seconds * a.fps); done = [0]; lock = threading.Lock()
    def free_port():
        s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p
    def worker(w):
        port = free_port(); ud = tempfile.mkdtemp(prefix='rewind-chrome-')
        ch = subprocess.Popen([chrome, '--headless=new', f'--remote-debugging-port={port}', f'--user-data-dir={ud}', '--no-sandbox',
            '--hide-scrollbars', '--force-device-scale-factor=1', '--window-size=1280,720', '--disable-gpu', '--disable-dev-shm-usage',
            '--no-first-run', 'about:blank'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        ws = None
        try:
            tabs = None
            for _ in range(100):
                try: tabs = json.load(urllib.request.urlopen(f'http://127.0.0.1:{port}/json', timeout=2)); break
                except Exception: time.sleep(.3)
            if not tabs: raise RuntimeError('chrome did not start')
            tab = [t for t in tabs if t['type'] == 'page'][0]
            ws = WS(tab['webSocketDebuggerUrl']); c = CDP(ws)
            c.call('Page.enable'); c.call('Emulation.setDeviceMetricsOverride', width=1280, height=720, deviceScaleFactor=1, mobile=False)
            c.call('Page.navigate', url=url)
            for _ in range(200):
                if c.call('Runtime.evaluate', expression='window.CAP_READY===true', returnByValue=True)['result'].get('value'): break
                time.sleep(.2)
            else: raise RuntimeError('page never became ready')
            for f in range(w, nf, a.workers):
                c.call('Runtime.evaluate', expression=f'seek({f / a.fps})')
                r = c.call('Page.captureScreenshot', format='jpeg', quality=92)
                open(f'{fd}/{f:06d}.jpg', 'wb').write(base64.b64decode(r['data']))
                with lock:
                    done[0] += 1
                    if not a.quiet and done[0] % 300 == 0: print(f'  frames {done[0]}/{nf}', flush=True)
        finally:
            if ws: ws.close()
            ch.terminate()
            try: ch.wait(timeout=10)
            except Exception: ch.kill()
            shutil.rmtree(ud, ignore_errors=True)
    with ThreadPoolExecutor(a.workers) as ex: list(ex.map(worker, range(a.workers)))
    flatpak_cleanup(before)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(a.fps), '-i', fd + '/%06d.jpg', '-i', a.audio, '-c:v', 'libx264',
                    '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', a.out], check=True)
    shutil.rmtree(fd)
    print('rendered', a.out)

if __name__ == '__main__':
    main()
