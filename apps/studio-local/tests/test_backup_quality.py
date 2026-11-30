import hashlib
import importlib.util
import json
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest
import zipfile

APP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP))
from studio.quality import audit_project

spec = importlib.util.spec_from_file_location('backup_workspace', APP / 'scripts/backup_workspace.py')
backup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(backup)


class BackupAndQualityTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.workspace = self.root / 'work'
        (self.workspace / 'media').mkdir(parents=True)
        content = b'original media fixture'
        (self.workspace / 'media/source.bin').write_bytes(content)
        self.asset = {'id': 'a', 'path': 'media/source.bin', 'sha256': hashlib.sha256(content).hexdigest(), 'metadata': {'duration': 2, 'hasAudio': True}}
        self.project = {'fps': 24, 'totalFrames': 96, 'shots': [{'id': 's1'}], 'timeline': {'tracks': [{'id': 'V1', 'kind': 'video'}, {'id': 'A1', 'kind': 'audio'}], 'clips': [
            {'id': 'v', 'trackId': 'V1', 'assetId': 'a', 'startFrame': 0, 'inFrame': 0, 'durationFrames': 48, 'speed': 1},
            {'id': 'a', 'trackId': 'A1', 'assetId': 'a', 'startFrame': 0, 'inFrame': 0, 'durationFrames': 48, 'speed': 1}]}}
        with sqlite3.connect(self.workspace / 'studio.sqlite3') as db:
            db.executescript('CREATE TABLE current_project(id INTEGER,revision INTEGER,data TEXT); CREATE TABLE assets(id TEXT,data TEXT);')
            db.execute('INSERT INTO current_project VALUES(1,7,?)', (json.dumps(self.project),))
            db.execute('INSERT INTO assets VALUES(?,?)', ('a', json.dumps(self.asset)))

    def tearDown(self):
        self.tmp.cleanup()

    def test_backup_restore_preserves_database_and_media(self):
        archive = self.root / 'backup.zip'
        result = backup.create_backup(self.workspace, archive)
        self.assertEqual(result['revision'], 7)
        restored = self.root / 'restored'
        backup.restore_backup(archive, restored)
        self.assertEqual((restored / 'media/source.bin').read_bytes(), b'original media fixture')
        with sqlite3.connect(restored / 'studio.sqlite3') as db:
            self.assertEqual(db.execute('SELECT revision FROM current_project').fetchone()[0], 7)
        with self.assertRaises(ValueError):
            backup.restore_backup(archive, restored)

    def test_tampered_backup_is_rejected(self):
        archive = self.root / 'backup.zip'
        backup.create_backup(self.workspace, archive)
        bad = self.root / 'tampered.zip'
        with zipfile.ZipFile(archive) as source, zipfile.ZipFile(bad, 'w') as destination:
            for name in source.namelist():
                payload = source.read(name)
                if name == 'media/source.bin':
                    payload = b'changed media fixture'
                destination.writestr(name, payload)
        with self.assertRaises(ValueError):
            backup.verify_backup(bad)
        with self.assertRaises(ValueError):
            backup.safe_name('../outside.db')

    def test_changed_original_blocks_backup(self):
        (self.workspace / 'media/source.bin').write_bytes(b'changed')
        archive = self.root / 'backup.zip'
        with self.assertRaises(ValueError):
            backup.create_backup(self.workspace, archive)
        self.assertFalse(archive.exists())

    def test_audit_distinguishes_planned_duration_from_real_film(self):
        result = audit_project(self.project, [self.asset], self.workspace, True)
        self.assertEqual(result['durations']['plannedSeconds'], 4)
        self.assertEqual(result['durations']['videoCoveredSeconds'], 2)
        self.assertEqual(result['status'], 'needs_review')
        self.assertTrue(any(c['code'] == 'shots_without_take' for c in result['checks']))
        self.project['timeline']['clips'][0]['durationFrames'] = 72
        result = audit_project(self.project, [self.asset], self.workspace)
        self.assertEqual(result['status'], 'blocked')
        self.assertTrue(any(c['code'] == 'clip_source_exceeded' for c in result['checks']))


if __name__ == '__main__':
    unittest.main()
