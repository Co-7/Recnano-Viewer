"""python3 -m unittest discover tests"""
import struct, sys, tempfile, unittest
from datetime import datetime
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import recnano, reglages as r

REAL = ROOT / 'docs' / 'exemple-setting'

class Videos(unittest.TestCase):
    def test_noms(self):
        for n in ('2012-02-01-00-00-03.ts', '2012-02-01-00-00-03_G.ts', '2012-02-01-00-00-03_P.ts'):
            self.assertTrue(recnano.NAME.match(n), n)
        self.assertFalse(recnano.NAME.match('film.ts'))

    def test_suppression(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t) / 'c'; (root / 'dcim').mkdir(parents=True)
            names = ['dcim/2016-12-27-12-22-31.ts', 'dcim/2016-12-27-12-25-31_P.ts']
            for n in names: (root / n).write_bytes(b'x')
            (root / 'dcim/garde.txt').write_text('x')
            lib = recnano.Library(root, t)
            self.assertEqual([f['path'] for f in lib.listing()], names)
            ok = {'id': 0, 'path': names[0]}
            for bad in (None, [], [3], [{'id': 0, 'path': names[1]}], [ok, {'id': 9, 'path': names[1]}], [{'id': -1, 'path': names[1]}], [{'id': 0, 'path': '../c/' + names[0]}]):
                with self.assertRaises(ValueError): lib.delete(bad)
            self.assertEqual(len(list((root / 'dcim').iterdir())), 3)
            self.assertEqual(lib.delete([ok, ok]), {'deleted': [0], 'failed': []})
            self.assertEqual(sorted(p.name for p in (root / 'dcim').iterdir()), ['2016-12-27-12-25-31_P.ts', 'garde.txt'])

class Reglages(unittest.TestCase):
    def test_identique_a_la_camera(self):
        self.assertEqual(r.seal(struct.pack('<II', r.AUDIO, 1)), (REAL / 'recaudio.acf').read_bytes())
        self.assertEqual(r.seal(struct.pack('<II', r.LCD, 96)), (REAL / 'lcdbright.acf').read_bytes())
        self.assertEqual(r.unseal((REAL / 'gsensorlv.cfg').read_bytes(), r.GSENSOR)[0], 2)

    def test_heure(self):
        b = r.encode_time(datetime(2026, 12, 25, 19, 30, 5))
        self.assertEqual((len(b), b[:10], tuple(b[10:16])), (20, b'CARBOXTIME', (126, 11, 25, 19, 30, 5)))

    def test_dix_ans_en_arriere(self):
        for a, b in (((2026, 12, 27), (2016, 12, 27)), ((2020, 5, 1), (2020, 5, 1)), ((2031, 1, 1), (2011, 1, 1)), ((2028, 2, 29), (2018, 2, 28))):
            self.assertEqual(r.camera_time(datetime(*a, 8, 9, 10)), datetime(*b, 8, 9, 10))

    def test_ecriture(self):
        with tempfile.TemporaryDirectory() as t, mock.patch.object(r, 'BACKUPS', Path(t) / 'sauvegardes'):
            card = Path(t) / 'carte'
            with self.assertRaises(ValueError): r.write(card, {'lcd': 80})
            (card / 'dcim').mkdir(parents=True); (card / 'setting').mkdir()
            for p in REAL.iterdir(): (card / 'setting' / p.name).write_bytes(p.read_bytes())
            for bad in ({}, {'gsensor': 6}, {'lcd': '80'}, {'audio': 1}, {'delay': -1}):
                with self.assertRaises(ValueError): r.write(card, bad)
            out = r.write(card, {'audio': False, 'gsensor': 3, 'lcd': 80, 'delay': 0})
            self.assertLessEqual((card / 'setting/cartime.cts').read_bytes()[10] + 1900, 2020)
            self.assertEqual(r.read(card), {'audio': False, 'gsensor': 3, 'lcd': 80})
            for p in REAL.iterdir(): self.assertEqual((Path(out['backup']) / p.name).read_bytes(), p.read_bytes())
            self.assertEqual((card / 'setting/camera1.cfg').read_bytes(), (REAL / 'camera1.cfg').read_bytes())

    def test_carte_neuve(self):
        with tempfile.TemporaryDirectory() as t, mock.patch.object(r, 'BACKUPS', Path(t) / 'sauvegardes'):
            card = Path(t) / 'neuve'; card.mkdir()
            self.assertFalse(r.is_new(card))
            with self.assertRaises(ValueError): r.write(card, {'lcd': 80})
            self.assertEqual(list(card.iterdir()), [])
            with mock.patch.object(r, 'mounts', lambda: [card]), mock.patch.object(r, 'is_fat', lambda p: True), \
                 mock.patch.object(r.shutil, 'disk_usage', lambda p: mock.Mock(total=8e9)):
                self.assertEqual(r.find_new(), [card])
                self.assertIsNone(r.write(card, {'lcd': 80})['backup'])
                self.assertEqual((r.find_new(), r.find_cards()), ([], [card]))
            self.assertEqual(r.read(card)['lcd'], 80)

class Capteur(unittest.TestCase):
    def test_retournement_et_melange(self):
        self.assertEqual(recnano.shock([[0, 0, 1, 0], [1, 0, -1, 0]]), 0)
        self.assertEqual(recnano.shock([[0, 0, 1, 0], [1, 0, 1, 0], [2, 0, 3, 0]]), 2)
        self.assertTrue(recnano.mixed([[5, 0, 0, 0], [1, 0, 0, 0]]))

if __name__ == '__main__': unittest.main()
