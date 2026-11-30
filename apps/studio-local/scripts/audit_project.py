#!/usr/bin/env python3
"""Read-only project audit, usable by a human, Claude or Codex."""
import argparse
import json
from pathlib import Path
import sqlite3
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from studio.quality import audit_project


def main():
    parser = argparse.ArgumentParser(description='Contrôles du montage local sans modifier le projet.')
    parser.add_argument('--workspace', type=Path, required=True)
    parser.add_argument('--verify-hashes', action='store_true')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    workspace = args.workspace.expanduser().resolve()
    database = workspace / 'studio.sqlite3'
    if not database.is_file():
        parser.error('Projet local introuvable : lancer d’abord le studio sur ce workspace.')
    with sqlite3.connect(database.as_uri() + '?mode=ro', uri=True) as db:
        db.execute('BEGIN')
        revision, data = db.execute('SELECT revision,data FROM current_project WHERE id=1').fetchone()
        assets = [json.loads(row[0]) for row in db.execute('SELECT data FROM assets')]
    report = audit_project(json.loads(data), assets, workspace, args.verify_hashes)
    report['revision'] = revision
    encoded = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(encoded + '\n', encoding='utf-8')
    print(encoded)
    return 2 if report['status'] == 'blocked' else 0


if __name__ == '__main__':
    sys.exit(main())
