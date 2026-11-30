#!/usr/bin/env python3
"""Build the portable source+frontend+reference distribution, without user data."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile

APP = Path(__file__).resolve().parents[1]
REPO = APP.parents[1]
PREFIX = 'ANGLE_MORT_STUDIO_LOCAL_V54'
OMIT = {'node_modules', '__pycache__', '.venv', '.git', '.vite'}


def sha256(path):
    value = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            value.update(chunk)
    return value.hexdigest()


def main():
    parser = argparse.ArgumentParser(description='Créer le pack local complet, sans secrets ni données de travail.')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    if output.exists():
        parser.error('Choisir un nouveau fichier de destination.')
    if not (APP / 'web/dist/index.html').is_file():
        parser.error('Construire web/dist avant de préparer la distribution.')
    selection = [
        APP,
        REPO / 'projects/studio-v53/content',
        REPO / 'projects/studio-v53/blender/ANGLE_MORT_STUDIO_V53.blend',
        REPO / 'projects/studio-v53/blender/scripts',
        REPO / 'projects/studio-v53/blender/assets',
        REPO / 'web/studio-v53/public/models',
        REPO / 'web/studio-v53/public/previews',
        REPO / 'web/studio-v53/public/legacy/assets',
        REPO / 'web/studio-v53/public/references',
        REPO / 'episodes/ep01/versions/v52/outputs/ANGLE_MORT_EP01_YOUTUBE_16x9_V52.mp4',
        REPO / 'episodes/ep01/versions/v52/outputs/ANGLE_MORT_EP01_NOTES_V52.md',
        REPO / 'assets/characters/marvin/references',
        REPO / 'AGENTS.md',
        REPO / 'CLAUDE.md',
        REPO / 'DEMARRER_STUDIO_LOCAL.cmd',
        REPO / 'START_STUDIO_LOCAL.sh',
    ]
    files = set()
    for selected in selection:
        if not selected.exists():
            parser.error('Source requise absente : ' + str(selected.relative_to(REPO)))
        candidates = selected.rglob('*') if selected.is_dir() else [selected]
        for path in candidates:
            relative = path.relative_to(REPO)
            if not path.is_file() or path.is_symlink():
                continue
            if any(part in OMIT or part.startswith('workspace-') for part in relative.parts):
                continue
            if path.name.startswith('.env') or path.suffix in {'.pyc', '.log', '.sqlite3'}:
                continue
            if path.name in {'credentials.json', 'auth.json'}:
                continue
            files.add(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    manifest = {'format': 'angle-mort-local-distribution', 'version': '0.54.0', 'containsUserWorkspace': False, 'files': []}
    with zipfile.ZipFile(output, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=6, allowZip64=True) as archive:
        for path in sorted(files):
            relative = path.relative_to(REPO).as_posix()
            archive.write(path, PREFIX + '/' + relative)
            manifest['files'].append({'path': relative, 'sizeBytes': path.stat().st_size, 'sha256': sha256(path)})
        archive.writestr(PREFIX + '/LIRE_MOI_STUDIO.md', '# ANGLE MORT — Studio local V54\n\nExtraire le dossier complet, puis ouvrir `DEMARRER_STUDIO_LOCAL.cmd` sous Windows ou lancer `sh START_STUDIO_LOCAL.sh` sous Linux/macOS. Python 3.10+ est requis ; FFmpeg et Blender servent aux exports et aux rendus.\n\n[Guide complet de démarrage](apps/studio-local/README.md)\n\n[Conception du studio](apps/studio-local/docs/STUDIO_COMPLET.md)\n\n[Connexions Claude, Codex et Higgsfield](apps/studio-local/docs/INTEGRATIONS.md)\n\n[Tests effectués et limites](apps/studio-local/docs/VERIFICATION.md)\n\nLe pack inclut le montage V52 de 150 secondes et le conducteur de 600 secondes. Il ne contient pas une nouvelle correction cinéma de la bouche de Marvin.\n')
        archive.writestr(PREFIX + '/distribution-manifest.json', json.dumps(manifest, ensure_ascii=False, indent=2))
    with zipfile.ZipFile(output) as archive:
        failed = archive.testzip()
        if failed:
            raise RuntimeError('Archive corrompue : ' + failed)
    print(json.dumps({'file': str(output), 'sizeBytes': output.stat().st_size, 'sha256': sha256(output), 'sourceFiles': len(files)}, indent=2))


if __name__ == '__main__':
    main()
