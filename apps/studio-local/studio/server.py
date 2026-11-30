"""Loopback-only HTTP service with CSRF tokens, guarded files and byte-range media."""
from __future__ import annotations
import hmac
import json
import mimetypes
import re
import secrets
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit
from . import media
from .store import StudioError, dumps


class LocalServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def make_server(store, jobs, port=8765, host='127.0.0.1'):
    if host not in ('127.0.0.1','localhost'):raise ValueError('Le studio écoute uniquement sur 127.0.0.1.')
    server=LocalServer(('127.0.0.1',port),Handler)
    server.store=store;server.jobs=jobs;server.session_token=secrets.token_urlsafe(32)
    server.dist=store.repo_root/'apps/studio-local/web/dist'
    server.static_root=store.repo_root/'web/studio-v53/public'
    return server


class Handler(BaseHTTPRequestHandler):
    server_version='AngleMortLocal/0.54'
    protocol_version='HTTP/1.1'

    def log_message(self, fmt, *args):
        if self.path not in ('/api/jobs','/api/project','/api/state'):
            sys.stderr.write('[studio] '+fmt%args+'\n')

    def _guard(self, mutation=False):
        try:host=urlsplit('http://'+self.headers.get('Host',''))
        except ValueError:raise StudioError('Host invalide.',403,'invalid_host')
        if host.hostname not in ('localhost','127.0.0.1') or (host.port or 80)!=self.server.server_port or host.username or host.path:
            raise StudioError('Ce serveur accepte uniquement son adresse locale.',403,'invalid_host')
        origin=self.headers.get('Origin')
        allowed={f'http://127.0.0.1:{self.server.server_port}',f'http://localhost:{self.server.server_port}'}
        if origin and origin not in allowed:raise StudioError('Origine externe refusée.',403,'invalid_origin')
        if self.headers.get('Sec-Fetch-Site')=='cross-site':raise StudioError('Requête intersite refusée.',403,'invalid_origin')
        if mutation and not hmac.compare_digest(self.headers.get('X-Studio-Token',''),self.server.session_token):
            raise StudioError('Jeton local requis. Relire /api/session.',403,'invalid_token')

    def _headers(self,status,content_type,length,headers=None):
        self.send_response(status);self.send_header('Content-Type',content_type);self.send_header('Content-Length',str(length))
        self.send_header('X-Content-Type-Options','nosniff');self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Cross-Origin-Resource-Policy','same-origin')
        self.send_header('X-Frame-Options','DENY')
        for name,value in (headers or {}).items():self.send_header(name,str(value))
        self.end_headers()

    def _bytes(self,data,content_type='application/json; charset=utf-8',status=200,headers=None):
        self._headers(status,content_type,len(data),headers)
        if self.command!='HEAD':self.wfile.write(data)

    def _json(self,value,status=200):
        self._bytes(dumps(value).encode(),status=status,headers={'Cache-Control':'no-store'})

    def _body(self):
        if self.headers.get('Transfer-Encoding'):raise StudioError('Transfert chunked non accepté.',400)
        if self.headers.get('Content-Type','').split(';')[0].strip()!='application/json':raise StudioError('Content-Type application/json requis.',415)
        try:length=int(self.headers.get('Content-Length','0'))
        except ValueError:raise StudioError('Content-Length invalide.')
        if length<=0 or length>4*1024*1024:raise StudioError('JSON vide ou supérieur à 4 Mo.',413)
        def invalid(value):raise ValueError('Nombre JSON non fini : '+value)
        try:
            value=json.loads(self.rfile.read(length),parse_constant=invalid)
        except (ValueError,UnicodeDecodeError) as exc:raise StudioError('JSON invalide : '+str(exc)) from exc
        if not isinstance(value,dict):raise StudioError('Objet JSON attendu.')
        return value

    def do_HEAD(self):self.do_GET()
    def do_OPTIONS(self):self._handle(lambda: self._options())
    def _options(self):
        self._guard();self._headers(204,'text/plain',0,{'Allow':'GET, HEAD, POST, OPTIONS'})
    def do_GET(self):self._handle(self._get)
    def do_POST(self):self._handle(self._post)

    def _handle(self,call):
        try:call()
        except (BrokenPipeError,ConnectionResetError):pass
        except StudioError as exc:
            self.close_connection=True
            self._json({'error':{'code':exc.code,'message':str(exc)}},exc.status)
        except (ValueError,KeyError,TypeError) as exc:
            self.close_connection=True
            self._json({'error':{'code':'invalid_request','message':str(exc)}},400)
        except Exception as exc:
            self.close_connection=True
            sys.stderr.write('[studio] '+type(exc).__name__+': '+str(exc)+'\n')
            self._json({'error':{'code':'internal_error','message':'Erreur locale : '+str(exc)}},500)

    def _get(self):
        self._guard();path=unquote(urlsplit(self.path).path);store=self.server.store
        if path=='/api/session':return self._json({'token':self.server.session_token})
        if path=='/api/state':return self._json(store.state())
        if path=='/api/project':return self._json(store.get_project())
        if path=='/api/jobs':return self._json({'jobs':store.get_jobs()})
        if path=='/api/assets':return self._json({'assets':store.get_assets()})
        if path=='/api/revisions':return self._json({'revisions':store.revisions()})
        if re.fullmatch(r'/api/revisions/\d+',path):return self._json(store.get_project(int(path.rsplit('/',1)[1])))
        if re.fullmatch(r'/api/jobs/[A-Za-z0-9_-]+',path):return self._json({'job':store.get_job(path.rsplit('/',1)[1])})
        if path.startswith('/api/package/'):
            from .providers import build_shot_package
            envelope=store.get_project()
            return self._json(build_shot_package(envelope['project'],path.rsplit('/',1)[1],store.get_assets(),revision=envelope['revision']))
        if path=='/api/diagnostics':return self._json({'diagnostics':media.diagnostics(store.repo_root)})
        if path=='/api/audit':
            from .quality import audit_project
            envelope=store.get_project();report=audit_project(envelope['project'],store.get_assets(),workspace=store.workspace)
            report['revision']=envelope['revision'];return self._json(report)
        if path=='/api/files/project':
            return self._bytes(json.dumps(store.get_project(),ensure_ascii=False,indent=2).encode(),headers={'Content-Disposition':'attachment; filename="angle-mort-project.json"','Cache-Control':'no-store'})
        if path=='/api/files/subtitles':
            return self._bytes(store.subtitles().encode(),'application/x-subrip; charset=utf-8',headers={'Content-Disposition':'attachment; filename="angle-mort-dialogues.srt"','Cache-Control':'no-store'})
        if path.startswith('/media/'):
            asset=store.get_asset(path.rsplit('/',1)[1]);return self._file(store.asset_path(asset),asset.get('mime'),asset.get('sha256'))
        if path.startswith('/static/'):
            return self._static(self.server.static_root,path[len('/static/'):])
        if path.startswith('/api/'):raise StudioError('Route API introuvable.',404,'not_found')
        if not (self.server.dist/'index.html').is_file():
            return self._bytes('<!doctype html><html lang="fr"><meta charset="utf-8"><title>ANGLE MORT local</title><body><h1>Le moteur local fonctionne.</h1><p>L’interface doit être construite dans apps/studio-local/web : npm install puis npm run build.</p><p><a href="/api/diagnostics">Diagnostics</a></p></body></html>'.encode(),'text/html; charset=utf-8',503)
        if path=='/':return self._static(self.server.dist,'index.html')
        return self._static(self.server.dist,path.lstrip('/'))

    def _static(self,root,relative):
        root=root.resolve();path=(root/relative).resolve()
        if not path.is_relative_to(root) or not path.is_file():raise StudioError('Fichier introuvable.',404,'not_found')
        return self._file(path,mimetypes.guess_type(path.name)[0])

    def _file(self,path,mime=None,etag=None):
        size=path.stat().st_size;start=0;end=size-1;status=200
        headers={'Accept-Ranges':'bytes','Cache-Control':'private, max-age=3600'}
        if etag:headers['ETag']='"'+etag+'"'
        requested=self.headers.get('Range')
        if requested:
            match=re.fullmatch(r'bytes=(\d*)-(\d*)',requested)
            if not match or not any(match.groups()):return self._bytes(b'',status=416,headers={'Content-Range':f'bytes */{size}'})
            a,b=match.groups()
            if a:
                start=int(a);end=min(int(b) if b else size-1,size-1)
            else:
                suffix=int(b);start=max(0,size-suffix)
                if suffix==0:start=size
            if start>=size or end<start:return self._bytes(b'',status=416,headers={'Content-Range':f'bytes */{size}'})
            status=206;headers['Content-Range']=f'bytes {start}-{end}/{size}'
        length=max(0,end-start+1)
        mime=mime or 'application/octet-stream'
        if mime=='text/html':
            headers['Content-Security-Policy']="default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; media-src 'self' blob:; connect-src 'self'; worker-src 'self' blob:; object-src 'none'; frame-ancestors 'none'"
            headers['Cache-Control']='no-store'
        self._headers(status,mime,length,headers)
        if self.command=='HEAD':return
        with path.open('rb') as stream:
            stream.seek(start);remaining=length
            while remaining:
                data=stream.read(min(1024*1024,remaining))
                if not data:break
                self.wfile.write(data);remaining-=len(data)

    def _post(self):
        self._guard(mutation=True);parsed=urlsplit(self.path);path=unquote(parsed.path);store=self.server.store
        if path=='/api/assets/upload':
            if self.headers.get('Transfer-Encoding'):raise StudioError('Transfert chunked non accepté.')
            try:length=int(self.headers.get('Content-Length','0'))
            except ValueError:raise StudioError('Content-Length invalide.')
            if length<=0 or length>media.MAX_ASSET_BYTES:raise StudioError('Taille de média non valide (maximum 8 Go).',413)
            query=parse_qs(parsed.query);name=query.get('name',['media.mp4'])[0]
            metadata={k:query[k][0] for k in ('label','role','characterId') if k in query}
            return self._json({'asset':store.upload_asset(self.rfile,name,length,**metadata)},201)
        body=self._body()
        if path=='/api/command':return self._json(store.command(body.get('expectedRevision'),body.get('type'),body.get('payload',{}),body.get('actor','manual')))
        if path=='/api/assets/import':return self._json({'asset':store.import_asset(body.get('path',''),**{k:body[k] for k in ('label','role','characterId') if k in body})},201)
        if path=='/api/jobs':return self._json({'job':self.server.jobs.enqueue(body)},202)
        if re.fullmatch(r'/api/jobs/[A-Za-z0-9_-]+/cancel',path):return self._json({'job':self.server.jobs.cancel(path.split('/')[-2])})
        raise StudioError('Route API introuvable.',404,'not_found')
