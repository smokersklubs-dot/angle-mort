"""Immutable media ingestion and inspection. No network downloads or shell commands."""
from __future__ import annotations
import hashlib
import json
import mimetypes
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import BinaryIO

EXTENSIONS = {
    '.mp4': 'video', '.mov': 'video', '.mkv': 'video', '.webm': 'video', '.avi': 'video', '.m4v': 'video',
    '.wav': 'audio', '.mp3': 'audio', '.m4a': 'audio', '.aac': 'audio', '.flac': 'audio', '.ogg': 'audio',
    '.png': 'image', '.jpg': 'image', '.jpeg': 'image', '.webp': 'image', '.gif': 'image', '.tif': 'image', '.tiff': 'image',
    '.glb': 'model', '.gltf': 'model', '.blend': 'blend', '.json': 'document', '.md': 'document', '.txt': 'document',
    '.csv': 'document', '.srt': 'document', '.vtt': 'document', '.xlsx': 'document', '.pdf': 'document',
}
MAX_ASSET_BYTES = 8 * 1024**3


def executable(name: str) -> str | None:
    override = os.environ.get('ANGLE_MORT_' + name.upper())
    if override:
        p = Path(override).expanduser()
        return str(p.resolve()) if p.is_file() else None
    return shutil.which(name)


def probe(path: Path, kind: str) -> dict:
    if kind not in {'video', 'audio', 'image'}:
        return {}
    binary = executable('ffprobe')
    if not binary:
        return {'inspectionStatus': 'ffprobe_missing'}
    result = subprocess.run([binary, '-v', 'error', '-show_format', '-show_streams', '-of', 'json', str(path)],
                            capture_output=True, timeout=40, check=False)
    if result.returncode:
        raise ValueError('Le média ne peut pas être décodé par ffprobe : ' + result.stderr.decode(errors='replace')[-700:])
    data = json.loads(result.stdout)
    streams = data.get('streams', [])
    video = next((s for s in streams if s.get('codec_type') == 'video'), None)
    audio = next((s for s in streams if s.get('codec_type') == 'audio'), None)
    def seconds(value):
        try: return float(value)
        except (ValueError, TypeError): return None
    duration = seconds(data.get('format', {}).get('duration'))
    if duration is None:
        duration = max((seconds(s.get('duration')) or 0 for s in streams), default=0)
    meta = {'duration': duration, 'hasAudio': bool(audio), 'hasVideo': bool(video),
            'format': data.get('format', {}).get('format_name'), 'inspectionStatus': 'inspected'}
    if video:
        ratio = video.get('avg_frame_rate') or video.get('r_frame_rate') or '0/1'
        try:
            a, b = map(float, ratio.split('/')); fps = a / b if b else 0
        except (ValueError, ZeroDivisionError): fps = 0
        meta.update(width=video.get('width'), height=video.get('height'), fps=fps, videoCodec=video.get('codec_name'))
    if audio:
        meta.update(sampleRate=int(audio.get('sample_rate') or 0), channels=audio.get('channels'), audioCodec=audio.get('codec_name'))
    return meta


def ingest_stream(stream: BinaryIO, filename: str, workspace: Path, length: int | None = None) -> dict:
    """Hash exactly the bytes copied, then move them to their content-addressed path."""
    filename = Path(filename.replace('\\', '/')).name
    suffix = Path(filename).suffix.lower()
    if suffix not in EXTENSIONS:
        raise ValueError('Format non accepté. Importer une vidéo, un son, une image, un GLB, un .blend ou un document.')
    if length is not None and (length <= 0 or length > MAX_ASSET_BYTES):
        raise ValueError('Taille de média non valide (maximum 8 Go).')
    media_dir = workspace / 'media'; media_dir.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256(); size = 0
    fd, temp_name = tempfile.mkstemp(prefix='.ingest-', dir=media_dir)
    temp = Path(temp_name)
    try:
        with os.fdopen(fd, 'wb') as out:
            remaining = length
            while remaining is None or remaining > 0:
                chunk = stream.read(min(1024 * 1024, remaining) if remaining is not None else 1024 * 1024)
                if not chunk:
                    if remaining is not None and remaining > 0: raise ValueError('Transfert incomplet.')
                    break
                size += len(chunk)
                if size > MAX_ASSET_BYTES: raise ValueError('Le média dépasse 8 Go.')
                digest.update(chunk); out.write(chunk)
                if remaining is not None: remaining -= len(chunk)
            out.flush(); os.fsync(out.fileno())
        if not size: raise ValueError('Fichier vide.')
        sha = digest.hexdigest(); destination = media_dir / (sha + suffix)
        metadata = probe(temp, EXTENSIONS[suffix])
        if destination.exists():
            if destination.stat().st_size != size: raise ValueError('Collision de fichier dans le coffre média.')
            temp.unlink()
        else:
            os.replace(temp, destination)
        mime = mimetypes.guess_type(filename)[0] or {'model':'model/gltf-binary', 'blend':'application/octet-stream'}.get(EXTENSIONS[suffix], 'application/octet-stream')
        return {'id': 'asset_' + sha[:24], 'label': filename, 'kind': EXTENSIONS[suffix],
                'path': destination.relative_to(workspace).as_posix(), 'sha256': sha, 'sizeBytes': size,
                'mime': mime, 'metadata': metadata, 'url': '/media/asset_' + sha[:24]}
    finally:
        if temp.exists(): temp.unlink()


def ingest_path(path: str | Path, workspace: Path) -> dict:
    source = Path(path).expanduser().resolve()
    if not source.is_file(): raise ValueError('Fichier local introuvable.')
    if source.stat().st_size > MAX_ASSET_BYTES: raise ValueError('Le média dépasse 8 Go.')
    with source.open('rb') as stream:
        return ingest_stream(stream, source.name, workspace, source.stat().st_size)


def diagnostics(repo_root=None) -> dict:
    programs = {}
    for name in ('ffmpeg', 'ffprobe', 'blender', 'claude', 'codex', 'higgsfield'):
        path = executable(name)
        programs[name] = {'available': bool(path), 'path': path}
    root = Path(repo_root) if repo_root else Path(__file__).resolve().parents[3]
    static_root = root / 'web/studio-v53/public'
    resources = {name: {'available': (static_root/name).is_dir(), 'path': str(static_root/name)}
                 for name in ('models','previews','legacy/assets','references')}
    resources['frontend'] = {'available': (root/'apps/studio-local/web/dist/index.html').is_file(),
                             'path': str(root/'apps/studio-local/web/dist')}
    return {'programs': programs, 'resources': resources, 'localOnly': True, 'paidGenerationEnabled': False,
            'notes': ['Les programmes de génération nécessitent leur propre connexion locale.',
                      'Le studio ne transfère aucun identifiant de connexion depuis ChatGPT.']}
