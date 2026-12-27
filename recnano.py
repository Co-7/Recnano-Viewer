#!/usr/bin/env python3
"""Lecteur et reglages libres pour les dashcams RoadEyes recNANO (Windows, Linux).
Usage : recnano.py [dossier] [--port 8765] [--no-browser]
Sans dossier, cherche la carte SD. Les videos ne sont jamais modifiees.
ffmpeg est requis pour lire/exporter les videos (sous Windows : ffmpeg.exe a cote suffit).

Format : MPEG-TS, video H.264 (PID 0x1011), son AAC (0x1100) et accelerometre en
texte clair "X:..Y:..Z:.." dans des PES prives (PID 0x1600), environ 1 mesure/s.
Echelle deduite, non documentee : au repos la norme vaut ~0.5, donc 1 unite = 2 g."""
import argparse, hashlib, json, os, re, shutil, signal, statistics, subprocess, sys, tempfile, threading, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse, quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reglages

HERE = Path(__file__).resolve().parent
FFMPEG = next((str(HERE / n) for n in ("ffmpeg.exe", "ffmpeg") if (HERE / n).is_file()), None) or shutil.which("ffmpeg")

NAME = re.compile(r'^(\d{4})-(\d\d)-(\d\d)-(\d\d)-(\d\d)-(\d\d)(_[A-Z]+)?\.ts$', re.I)  # suffixes vus : _G, _P
SENSOR = re.compile(rb'\x00\x00\x01\xbd..\x85\x80\x05(.{5})X:(-?\d+\.\d+)Y:(-?\d+\.\d+)Z:(-?\d+\.\d+)', re.S)
VIDEO = re.compile(rb'\x00\x00\x01[\xe0-\xef]..[\x80-\x8f][\x80-\xff].(.{5})', re.S)

DEPTH = 3  # niveaux de sous-dossiers explores : ouvrir son dossier personnel reste rapide

SCALE = 2  # unites brutes -> g

def pts(b):
    return (((b[0] >> 1) & 7) << 30 | b[1] << 22 | (b[2] >> 1) << 15 | b[3] << 7 | b[4] >> 1) / 90000

def read_sensor(path):
    """[[secondes, x, y, z], ...] ; lu par blocs pour ne pas bloquer les autres requetes."""
    rows, first, tail = [], None, b''
    with open(path, 'rb') as f:
        while True:
            try: chunk = f.read(1 << 20)
            except OSError:
                if not rows: raise
                break  # enregistrement coupe avant la fin : on garde le debut
            if not chunk: break
            buf = tail + chunk
            first = first or VIDEO.search(buf)
            end = 0
            for m in SENSOR.finditer(buf, 0):
                if m.end() == len(buf):
                    break  # nombre peut-etre coupe : relu avec le bloc suivant
                rows.append([pts(m[1]), *(round(float(m[k]) * SCALE, 6) for k in (2, 3, 4))])
                end = m.end()
            tail = buf[max(end, len(buf) - 256):]
    start = pts(first[1]) if first else (rows[0][0] if rows else 0)
    return [[round(max(0, r[0] - start), 3), *r[1:]] for r in rows]

def mixed(rows):
    """Vrai si le temps recule : morceaux d'autres enregistrements dans le fichier."""
    return any(b[0] < a[0] for a, b in zip(rows, rows[1:]))

def shock(rows):
    """Plus grand ecart (en g) de la force totale par rapport au repos.
    Independant de l'orientation : retourner la camera ne compte pas comme un choc."""
    if len(rows) < 2:
        return 0
    force = [(x * x + y * y + z * z) ** .5 for _, x, y, z in rows]
    rest = statistics.median(force)
    return round(max(abs(f - rest) for f in force), 3)

def find_videos(folder):
    out = []
    for here, dirs, names in os.walk(folder):
        deep = len(Path(here).relative_to(folder).parts) >= DEPTH
        dirs[:] = [] if deep else [d for d in dirs if not d.startswith(('.', '$'))]
        out += [Path(here, n) for n in names if NAME.match(n)]
    return sorted((p for p in out if p.is_file()), key=lambda p: p.name)

def browse(text):
    """Contenu d'un dossier pour la fenetre « Ouvrir un dossier » : noms de sous-dossiers seulement."""
    here = Path(text).expanduser() if text else Path.home()
    if not here.is_absolute() or not here.is_dir():
        raise ValueError('Dossier introuvable')
    here = here.resolve()
    dirs, count = [], 0
    try:
        with os.scandir(here) as entries:
            for e in entries:
                try:
                    if e.is_dir():
                        if not e.name.startswith(('.', '$')): dirs.append(e.name)
                    elif NAME.match(e.name): count += 1
                except OSError: pass
    except PermissionError:
        raise ValueError("Tu n'as pas le droit d'ouvrir ce dossier")
    home = Path.home()
    places = [('Dossier personnel', home)] + [(n, home / n) for n in ('Vidéos', 'Videos', 'Documents', 'Téléchargements', 'Downloads') if (home / n).is_dir()]
    places += [(str(r), r) for r in reglages.mounts() if r.is_dir()] if os.name == 'nt' else [(r.name, r) for r in reglages.mounts() if r.is_dir()]
    return dict(path=str(here), parent=str(here.parent) if here.parent != here else None, videos=count,
                dirs=[dict(name=n, path=str(here / n)) for n in sorted(dirs, key=str.casefold)],
                places=[dict(name=n, path=str(p)) for n, p in places])

class Library:
    def __init__(self, folder, tmp):
        self.root, self.tmp, self.lock, self.recent = folder, Path(tmp), threading.Lock(), []
        self.files = find_videos(folder)
        self.sensor = {}

    def rows(self, i):
        if i not in self.sensor:
            self.sensor[i] = read_sensor(self.files[i])
        return self.sensor[i]

    def listing(self):
        out = []
        for i, p in enumerate(self.files):
            g = NAME.match(p.name).groups()
            try: size = p.stat().st_size
            except OSError: size = 0
            out.append(dict(id=i, name=p.name, path=p.relative_to(self.root).as_posix(), date='-'.join(g[:3]), time=':'.join(g[3:6]),
                            clock=g[0] != '2012', event=bool(g[6]), size=size))
        return out

    def stats(self, i):
        rows = self.rows(i); bad = mixed(rows)
        return dict(samples=len(rows), mixed=bad, shock=0 if bad else shock(rows))

    def cached(self, i):
        """Copie MP4 temporaire de cette video (elle change si le fichier change)."""
        p, st = self.files[i].resolve(), self.files[i].stat()
        return hashlib.sha1(f'{p}|{st.st_size}|{st.st_mtime_ns}'.encode()).hexdigest()

    def delete(self, items):
        """Supprime definitivement des videos. Le chemin doit correspondre au numero :
        si la liste a change entre-temps, rien n'est supprime."""
        if not isinstance(items, list) or not items: raise ValueError('Aucune video choisie')
        ids = []
        for x in items:
            i = x.get('id') if isinstance(x, dict) else None
            if type(i) is not int or not 0 <= i < len(self.files) or self.files[i].relative_to(self.root).as_posix() != x.get('path'):
                raise ValueError('La liste a changé : clique sur « Rechercher la carte » puis recommence')
            ids.append(i)
        done, failed = [], []
        with self.lock:
            for i in dict.fromkeys(ids):
                try:
                    try: copy = self.tmp / f'{self.cached(i)}.mp4'
                    except FileNotFoundError: copy = None
                    if copy is None and not self.root.is_dir(): raise OSError('carte ou dossier introuvable')
                    self.files[i].unlink(missing_ok=True)
                    done.append(i)
                except OSError as e:
                    failed.append(dict(id=i, error=e.strerror or str(e))); continue
                try: copy and copy.unlink(missing_ok=True)
                except OSError: pass  # Windows : encore ouvert, efface a la fermeture
        return dict(deleted=done, failed=failed)

    def mp4(self, i):
        """Reemballe en MP4 sans reencoder ; ne garde que les 3 derniers sur disque."""
        with self.lock:
            if not FFMPEG:
                raise RuntimeError('ffmpeg est introuvable : installe-le pour lire les videos ici, ou ouvre les .ts avec VLC.')
            p, key = self.files[i].resolve(), self.cached(i)
            out = self.tmp / f'{key}.mp4'
            if not out.exists():
                part = self.tmp / f'{key}.part.mp4'
                r = subprocess.run([FFMPEG, '-v', 'error', '-nostdin', '-y', '-i', str(p),
                                    '-map', '0:v:0', '-map', '0:a:0?', '-c', 'copy', '-movflags', '+faststart', str(part)],
                                   capture_output=True, text=True, timeout=300)
                if r.returncode or not part.exists():
                    part.unlink(missing_ok=True)
                    raise RuntimeError('Video illisible : ' + (r.stderr.strip()[-300:] or 'ffmpeg a echoue'))
                part.rename(out)
            self.recent = [x for x in self.recent if x != key] + [key]
            while len(self.recent) > 3:
                try: (self.tmp / f'{self.recent.pop(0)}.mp4').unlink(missing_ok=True)
                except OSError: pass  # Windows : encore ouvert
            return open(out, 'rb')

class Sources:
    """Dossiers ouverts + cartes detectees ; l'indice d'un chemin ne change jamais."""
    def __init__(self, folder, tmp):
        self.folders, self.tmp, self.paths, self.libs, self.lock = [folder] if folder else [], tmp, [], {}, threading.Lock()
    def open(self, text):
        """Ajoute un dossier choisi dans la page et renvoie son indice."""
        p = Path(text).expanduser()
        if not text or not p.is_absolute() or not p.is_dir(): raise ValueError('Dossier introuvable')
        p = p.resolve()
        with self.lock:
            if p not in self.folders: self.folders.append(p)
            if p not in self.paths: self.paths.append(p)
            return dict(id=self.paths.index(p))
    def listing(self):
        with self.lock:
            now = [f for f in self.folders if f.is_dir()]
            now += [c for c in reglages.find_cards() + reglages.find_new() if c not in now]
            self.paths += [p for p in now if p not in self.paths]
            return [dict(id=self.paths.index(p), path=str(p), card=reglages.is_card(p), new=reglages.is_new(p)) for p in now]
    def lib(self, s, fresh=False):
        with self.lock:
            if fresh or s not in self.libs:
                self.libs[s] = Library(self.paths[s], self.tmp)
            return self.libs[s]

def handler(src, port):
    page = (HERE / 'index.html').read_bytes()
    hosts = (f'127.0.0.1:{port}', f'localhost:{port}')
    class H(BaseHTTPRequestHandler):
        protocol_version = 'HTTP/1.1'
        def log_message(self, *a): pass
        def send(self, body, kind, code=200, name=None):
            self.send_response(code)
            self.send_header('Content-Type', kind)
            self.send_header('Content-Length', str(len(body)))
            if name:
                self.send_header('Content-Disposition', "attachment; filename*=UTF-8''" + quote(name))
            self.end_headers()
            self.wfile.write(body)
        def stream(self, f, name):
            size = f.seek(0, 2); a, b, code = 0, size - 1, 200
            m = re.fullmatch(r'bytes=(\d*)-(\d*)', self.headers.get('Range', ''))
            if m and (m[1] or m[2]):
                a, b = (int(m[1]), min(int(m[2] or b), b)) if m[1] else (max(0, size - int(m[2])), b)
                code = 206
                if a > b:
                    self.send_response(416); self.send_header('Content-Range', f'bytes */{size}')
                    self.send_header('Content-Length', '0'); self.end_headers(); return
            self.send_response(code)
            self.send_header('Content-Type', 'video/mp4'); self.send_header('Accept-Ranges', 'bytes')
            self.send_header('Content-Length', str(b - a + 1))
            if code == 206: self.send_header('Content-Range', f'bytes {a}-{b}/{size}')
            if name: self.send_header('Content-Disposition', "attachment; filename*=UTF-8''" + quote(name))
            self.end_headers(); f.seek(a); left = b - a + 1
            while left > 0 and (chunk := f.read(min(left, 1 << 18))):
                self.wfile.write(chunk); left -= len(chunk)
        def json(self, obj, code=200):
            self.send(json.dumps(obj).encode(), 'application/json', code)
        def do_POST(self):
            # Refuse toute page web tierce : hote, origine et type JSON obligatoires.
            self.close_connection = True
            origin = self.headers.get('Origin')
            if (self.headers.get('Host') not in hosts or (origin and origin not in ['http://' + h for h in hosts])
                    or self.headers.get('Content-Type') != 'application/json'):
                return self.json({'error': 'refuse'}, 403)
            m = re.fullmatch(r'/(settings|delete)/(\d{1,3})', self.path)
            pick = {'/api/browse': browse, '/api/open': src.open}.get(self.path)
            if not pick and (not m or int(m[2]) >= len(src.paths)): return self.json({'error': 'introuvable'}, 404)
            erase = bool(m) and m[1] == 'delete'
            try:
                want = json.loads(self.rfile.read(min(int(self.headers.get('Content-Length', 0)), 1 << 20 if erase else 4096)))
                if not isinstance(want, dict): raise ValueError('Requete invalide')
                if pick: return self.json(pick(str(want.get('path') or '')))
                if erase: return self.json(src.lib(int(m[2])).delete(want.get('items')))
                self.json(reglages.write(src.paths[int(m[2])], want))
            except ValueError as e: self.json({'error': str(e)}, 400)
            except OSError as e: self.json({'error': f'Lecture impossible : {e}' if pick else f'Ecriture impossible : {e}'}, 500)
        def do_GET(self):
            if self.headers.get('Host') not in hosts:
                return self.send(b'refuse', 'text/plain', 403)
            path = urlparse(self.path).path
            try:
                if path == '/': return self.send(page, 'text/html; charset=utf-8')
                if path == '/api/sources': return self.json(src.listing())
                m = re.fullmatch(r'/(list|settings|stats|sensor|csv|video|export)/(\d{1,3})(?:/(\d{1,6}))?', path)
                if not m or int(m[2]) >= len(src.paths): return self.send(b'introuvable', 'text/plain', 404)
                kind, s = m[1], int(m[2])
                if kind == 'settings': return self.json(reglages.read(src.paths[s]))
                lib = src.lib(s, fresh=kind == 'list')
                if kind == 'list': return self.json(lib.listing())
                if m[3] is None or int(m[3]) >= len(lib.files): return self.send(b'introuvable', 'text/plain', 404)
                i = int(m[3]); stem = lib.files[i].stem
                if kind == 'stats': return self.json(lib.stats(i))
                if kind == 'sensor': return self.send(json.dumps(lib.rows(i)).encode(), 'application/json')
                if kind == 'csv':
                    text = 'secondes,x_g,y_g,z_g\n' + ''.join(','.join(map(str, r)) + '\n' for r in lib.rows(i))
                    return self.send(text.encode(), 'text/csv; charset=utf-8', name=stem + '.csv')
                with lib.mp4(i) as f: self.stream(f, stem + '.mp4' if kind == 'export' else None)
            except (BrokenPipeError, ConnectionResetError): self.close_connection = True
            except (RuntimeError, OSError, subprocess.TimeoutExpired) as e:
                self.send(str(e).encode(), 'text/plain; charset=utf-8', 500)
    return H

def main():
    ap = argparse.ArgumentParser(description='Lecteur pour videos RoadEyes recNANO')
    ap.add_argument('dossier', nargs='?', type=Path, help='dossier de videos ou carte SD')
    ap.add_argument('--port', type=int, default=8765); ap.add_argument('--no-browser', action='store_true')
    a = ap.parse_args()
    if a.dossier and not a.dossier.is_dir(): sys.exit(f'Dossier introuvable : {a.dossier}')
    with tempfile.TemporaryDirectory(prefix='recnano-', dir='/var/tmp' if Path('/var/tmp').is_dir() else None, ignore_cleanup_errors=True) as tmp:
        src = Sources(a.dossier and a.dossier.resolve(), tmp)
        url = f'http://127.0.0.1:{a.port}/'
        try: srv = ThreadingHTTPServer(('127.0.0.1', a.port), handler(src, a.port))
        except OSError:
            if not a.no_browser: webbrowser.open(url)
            sys.exit(f'Le port {a.port} est deja pris. Si recnano tourne deja, sa page est ici : {url}\nSinon, choisis un autre port : --port {a.port + 1}')
        srv.daemon_threads = True
        print(f'{url} (Ctrl+C pour quitter)', flush=True)
        if not a.no_browser: threading.Timer(.3, webbrowser.open, [url]).start()
        signal.signal(signal.SIGTERM, signal.default_int_handler); signal.signal(signal.SIGINT, signal.default_int_handler)
        try: srv.serve_forever()
        except KeyboardInterrupt: pass

if __name__ == '__main__': main()
