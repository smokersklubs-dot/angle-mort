#!/usr/bin/env python3
"""Portable, consistent backups of SQLite plus its immutable media vault."""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import sqlite3
import tempfile
import zipfile


def digest_file(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def safe_name(name):
    path = PurePosixPath(name)
    if path.is_absolute() or '..' in path.parts or '\\' in name or ':' in name or not path.parts:
        raise ValueError('Chemin d’archive invalide : ' + name)
    return path


def create_backup(workspace, output):
    workspace, output = Path(workspace).resolve(), Path(output).resolve()
    if output.exists():
        raise ValueError('Le fichier de destination existe déjà ; choisir un nouveau nom.')
    source_db = workspace / 'studio.sqlite3'
    if not source_db.is_file():
        raise ValueError('Base studio.sqlite3 introuvable.')
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='angle-mort-backup-') as scratch:
        copied_db = Path(scratch) / 'studio.sqlite3'
        with sqlite3.connect(source_db.as_uri() + '?mode=ro', uri=True) as source, sqlite3.connect(copied_db) as target:
            source.backup(target)
        with sqlite3.connect(copied_db) as db:
            revision, serialized = db.execute('SELECT revision,data FROM current_project WHERE id=1').fetchone()
            assets = [json.loads(row[0]) for row in db.execute('SELECT data FROM assets')]
        files = [('studio.sqlite3', copied_db, None)]
        for asset in assets:
            relative = str(safe_name(asset['path']))
            path = (workspace / relative).resolve()
            if not path.is_relative_to(workspace / 'media') or not path.is_file():
                raise ValueError('Média absent ou situé hors du coffre : ' + relative)
            files.append((relative, path, asset['sha256']))
        # A readable snapshot accompanies the database; histories live in SQLite.
        snapshot = Path(scratch) / 'project.json'
        snapshot.write_text(serialized, encoding='utf-8')
        files.append((f'snapshots/project-{revision:06d}.json', snapshot, None))
        manifest = {'format': 'angle-mort-workspace-backup', 'version': 1, 'createdAt': datetime.now(timezone.utc).isoformat(), 'revision': revision, 'files': []}
        temporary = output.with_name(output.name + '.partial-' + os.urandom(4).hex())
        try:
            with zipfile.ZipFile(temporary, 'w', compression=zipfile.ZIP_STORED, allowZip64=True) as archive:
                for relative, path, expected in files:
                    digest = digest_file(path)
                    if expected and digest != expected:
                        raise ValueError('Média modifié depuis son import : ' + relative)
                    archive.write(path, relative)
                    manifest['files'].append({'path': relative, 'sha256': digest, 'sizeBytes': path.stat().st_size})
                archive.writestr('backup-manifest.json', json.dumps(manifest, ensure_ascii=False, indent=2))
            verify_backup(temporary)
            # Exclusive creation prevents accidentally replacing another backup.
            with temporary.open('rb') as source, output.open('xb') as destination:
                shutil.copyfileobj(source, destination, length=1024 * 1024)
        finally:
            temporary.unlink(missing_ok=True)
    return {'path': str(output), 'revision': revision, 'files': len(manifest['files']), 'sha256': digest_file(output), 'sizeBytes': output.stat().st_size}


def verify_backup(archive_path):
    with zipfile.ZipFile(archive_path) as archive:
        names = archive.namelist()
        if len(set(names)) != len(names):
            raise ValueError('L’archive contient des noms de fichiers dupliqués.')
        for name in names:
            safe_name(name)
        manifest = json.loads(archive.read('backup-manifest.json'))
        if manifest.get('format') != 'angle-mort-workspace-backup' or manifest.get('version') != 1:
            raise ValueError('Format de sauvegarde non reconnu.')
        entries = manifest['files']
        if {item['path'] for item in entries} | {'backup-manifest.json'} != set(names):
            raise ValueError('Le contenu de l’archive diffère de son manifeste.')
        if 'studio.sqlite3' not in names:
            raise ValueError('Base de projet absente de la sauvegarde.')
        for entry in entries:
            info = archive.getinfo(entry['path'])
            if info.file_size != entry['sizeBytes']:
                raise ValueError('Taille incorrecte : ' + entry['path'])
            digest = hashlib.sha256()
            with archive.open(info) as stream:
                for block in iter(lambda: stream.read(1024 * 1024), b''):
                    digest.update(block)
            if digest.hexdigest() != entry['sha256']:
                raise ValueError('Empreinte incorrecte : ' + entry['path'])
    return manifest


def restore_backup(archive_path, destination):
    destination = Path(destination).expanduser().resolve()
    if destination.exists() and (not destination.is_dir() or any(destination.iterdir())):
        raise ValueError('Restaurer dans un dossier vide ou nouveau, jamais sur un projet existant.')
    manifest = verify_backup(archive_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='angle-mort-restore-', dir=destination.parent) as temp:
        staging = Path(temp) / 'workspace'
        staging.mkdir()
        with zipfile.ZipFile(archive_path) as archive:
            for entry in manifest['files']:
                target = staging.joinpath(*safe_name(entry['path']).parts)
                target.parent.mkdir(parents=True, exist_ok=True)
                with archive.open(entry['path']) as source, target.open('xb') as output:
                    shutil.copyfileobj(source, output, length=1024 * 1024)
        if destination.exists():
            destination.rmdir()
        staging.rename(destination)
    return {'workspace': str(destination), 'revision': manifest['revision'], 'files': len(manifest['files'])}


def main():
    parser = argparse.ArgumentParser(description='Sauvegarder et restaurer le studio avec vérification SHA-256.')
    commands = parser.add_subparsers(dest='command', required=True)
    create = commands.add_parser('create')
    create.add_argument('--workspace', required=True, type=Path)
    create.add_argument('--output', required=True, type=Path)
    verify = commands.add_parser('verify')
    verify.add_argument('archive', type=Path)
    restore = commands.add_parser('restore')
    restore.add_argument('archive', type=Path)
    restore.add_argument('--workspace', required=True, type=Path)
    args = parser.parse_args()
    try:
        if args.command == 'create':
            result = create_backup(args.workspace, args.output)
        elif args.command == 'verify':
            manifest = verify_backup(args.archive)
            result = {'verified': True, 'revision': manifest['revision'], 'files': len(manifest['files'])}
        else:
            result = restore_backup(args.archive, args.workspace)
    except (ValueError, OSError, sqlite3.Error, zipfile.BadZipFile, KeyError) as error:
        parser.exit(2, 'Sauvegarde : ' + str(error) + '\n')
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
