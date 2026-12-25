"""Reglages de la recNANO : petits fichiers du dossier setting/ de la carte SD.

Formats releves dans le logiciel officiel (CarBox2.exe) et sur une vraie carte.
Entiers 32 bits little-endian ; le dernier est le XOR de tous les precedents.
  cartime.cts(+cts2)   "CARBOXTIME", annee-1900, mois-1, jour, h, min, s, xor   (20 octets)
  recaudio.acf(+acf2)  0x115533AA, 0/1, xor
  gsensorlv.cfg        0x448812BA, niveau (16 bits), 0 (16 bits), xor
  lcdbright.acf        0x22CB6758, luminosite, xor   (vu sur la carte seulement)
Les autres fichiers (camera1.cfg = registres du capteur d'image, etc.) ne sont jamais touches."""
import os, shutil, string, struct, sys
from datetime import datetime, timedelta
from functools import reduce
from pathlib import Path

AUDIO, GSENSOR, LCD = 0x115533AA, 0x448812BA, 0x22CB6758
BACKUPS = Path.home() / 'recnano-sauvegardes'

def seal(body):
    return body + struct.pack('<I', reduce(lambda a, b: a ^ b, struct.unpack(f'<{len(body) // 4}I', body)))

def unseal(data, magic):
    """Les 4 octets de valeur, ou None si le fichier n'est pas valide."""
    ok = len(data) == 12 and data[:4] == struct.pack('<I', magic) and seal(data[:8]) == data
    return data[4:8] if ok else None

def encode_time(t):
    return seal(b'CARBOXTIME' + bytes((t.year - 1900, t.month - 1, t.day, t.hour, t.minute, t.second)))

def mounts():
    """Lecteurs et supports branches."""
    if os.name == 'nt':
        return [Path(f'{c}:/') for c in string.ascii_uppercase if c not in 'ABC']
    elif sys.platform == 'darwin':
        return list(Path('/Volumes').glob('*'))
    return [*Path('/run/media').glob('*/*'), *Path('/media').glob('*'), *Path('/media').glob('*/*')]

def find_cards():
    return [r for r in mounts() if is_card(r)]

def is_card(root):
    try:
        return (root / 'dcim').is_dir() and ((root / 'setting').is_dir() or any((root / 'dcim').glob('20*.ts')))
    except OSError:
        return False

def read(root):
    def value(name, magic):
        try:
            return unseal((root / 'setting' / name).read_bytes(), magic)
        except OSError:
            return None
    a, g, l = value('recaudio.acf', AUDIO), value('gsensorlv.cfg', GSENSOR), value('lcdbright.acf', LCD)
    return dict(audio=bool(a[0]) if a else None, gsensor=g[0] if g else None,
                lcd=struct.unpack('<I', l)[0] if l else None)

def write(root, want):
    """Sauvegarde setting/, ecrit seulement les reglages demandes, puis relit."""
    if not is_card(root):
        raise ValueError("Ce dossier n'est pas une carte recNANO")
    files, when = {}, None
    def integer(key, lo, hi):
        v = want[key]
        if type(v) is not int or not lo <= v <= hi:
            raise ValueError(f'Valeur invalide pour {key}')
        return v
    if 'audio' in want:
        if type(want['audio']) is not bool: raise ValueError('Valeur invalide pour audio')
        files['recaudio.acf'] = files['recaudio.acf2'] = seal(struct.pack('<II', AUDIO, want['audio']))
    if 'gsensor' in want:
        files['gsensorlv.cfg'] = seal(struct.pack('<IHH', GSENSOR, integer('gsensor', 0, 5), 0))
    if 'lcd' in want:
        files['lcdbright.acf'] = seal(struct.pack('<II', LCD, integer('lcd', 32, 128)))
    if 'delay' in want:  # heure du PC + le temps de remettre la carte dans la camera
        when = datetime.now() + timedelta(seconds=integer('delay', 0, 3600))
        files['cartime.cts'] = files['cartime.cts2'] = encode_time(when)
    if not files:
        raise ValueError('Rien a enregistrer')
    folder, saved = root / 'setting', None
    if folder.is_dir():
        saved = BACKUPS / datetime.now().strftime('%Y-%m-%d_%H-%M-%S-%f')
        shutil.copytree(folder, saved)
    folder.mkdir(exist_ok=True)
    for name, data in files.items():
        with open(folder / name, 'wb') as f:
            f.write(data); f.flush(); os.fsync(f.fileno())
    for name, data in files.items():
        if (folder / name).read_bytes() != data:
            raise OSError(f'Relecture incorrecte de {name} : carte defectueuse ?')
    return dict(files=sorted(files), backup=str(saved) if saved else None, time=when and when.strftime('%d/%m/%Y %H:%M:%S'))
