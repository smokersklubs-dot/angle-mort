"""Persistent local render queue. All subprocesses are owned, cancellable and shell-free."""
from __future__ import annotations
import array
import concurrent.futures
import json
import math
import os
import signal
import subprocess
import sys
import threading
import time
from collections import deque
from pathlib import Path
from . import media
from .store import StudioError, dumps, now, number, uid

TERMINAL = {'completed', 'failed', 'cancelled'}
TYPES = {'proxy','waveform','audio_normalize','export','blender_frame','blender_project'}


class Cancelled(Exception): pass


class Jobs:
    def __init__(self, store, workers=2):
        self.store = store
        self.pool = concurrent.futures.ThreadPoolExecutor(max_workers=workers, thread_name_prefix='studio-job')
        self.lock = threading.RLock()
        self.futures = {}; self.events = {}; self.processes = {}
        self.blender_lock = threading.Semaphore(1)
        self.closed = False
        for job in store.get_jobs():
            if job['status'] not in TERMINAL:
                store.update_job(job['id'], status='failed', finishedAt=now(), error='Le studio a été arrêté pendant cette tâche. Relancer explicitement.', interrupted=True)

    def enqueue(self, params):
        if not isinstance(params, dict): raise StudioError('Paramètres de tâche invalides.')
        params = json.loads(dumps(params)); kind = params.get('type')
        if kind not in TYPES: raise StudioError('Type de tâche inconnu.',400,'unknown_job')
        envelope = self.store.get_project()
        expected = params.pop('expectedRevision',None)
        if expected is not None and expected != envelope['revision']:
            raise StudioError('Le projet a changé. Relire la dernière révision.',409,'revision_conflict')
        if kind in {'proxy','waveform','audio_normalize'}:
            asset = self.store.get_asset(params.get('assetId'))
            if kind=='proxy' and asset['kind']!='video': raise StudioError('Un proxy nécessite une vidéo.')
            if kind!='proxy' and not asset.get('metadata',{}).get('hasAudio'): raise StudioError('Ce média ne contient pas de son.')
        if kind=='export': self._export_settings(envelope['project'],params)
        if kind.startswith('blender_'):
            if not media.executable('blender'): raise StudioError('Blender est absent. Installer Blender ou définir ANGLE_MORT_BLENDER.',503,'dependency_missing')
            if kind=='blender_frame' and not any(s['id']==params.get('shotId') for s in envelope['project']['shots']): raise StudioError('Plan Blender introuvable.',404)
        elif not media.executable('ffmpeg'):
            raise StudioError('FFmpeg est absent. Installer FFmpeg ou définir ANGLE_MORT_FFMPEG.',503,'dependency_missing')
        job = {'id':uid('job'),'type':kind,'status':'queued','progress':0,'createdAt':now(),'startedAt':None,
               'finishedAt':None,'error':None,'logTail':'','outputAssets':[], 'params':params,'revision':envelope['revision']}
        with self.lock:
            if self.closed: raise StudioError('Le studio est en cours de fermeture.',503)
            self.store.put_job(job); self.events[job['id']] = threading.Event()
            self.futures[job['id']] = self.pool.submit(self._worker,job,envelope['project'])
        return job

    def cancel(self, job_id):
        with self.lock:
            job=self.store.get_job(job_id)
            if job['status'] in TERMINAL:return job
            event=self.events.get(job_id)
            if event:event.set()
            future=self.futures.get(job_id)
            if future and future.cancel():
                return self.store.update_job(job_id,status='cancelled',finishedAt=now(),error=None)
            process=self.processes.get(job_id)
            if process:self._terminate(process)
            # Worker owns the terminal transition after the process has actually exited.
            return self.store.update_job(job_id,status='cancelling')

    @staticmethod
    def _terminate(process):
        if process.poll() is not None:return
        try:
            if os.name=='posix':os.killpg(process.pid,signal.SIGTERM)
            else:process.terminate()
        except ProcessLookupError:return
        def force():
            try:
                process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                try:
                    if os.name=='posix':os.killpg(process.pid,signal.SIGKILL)
                    else:process.kill()
                except ProcessLookupError:pass
        threading.Thread(target=force,daemon=True).start()

    def close(self):
        with self.lock:
            self.closed=True
            ids=[jid for jid,event in self.events.items() if not self.futures[jid].done()]
        for jid in ids:self.cancel(jid)
        self.pool.shutdown(wait=True,cancel_futures=True)

    def _check(self, jid):
        if self.events[jid].is_set():raise Cancelled()

    def _run(self, jid, command, duration=None, cwd=None):
        self._check(jid)
        log=deque(maxlen=50); stamp=0; progress=0
        with self.lock:
            self._check(jid)
            process=subprocess.Popen([str(x) for x in command],cwd=cwd,stdin=subprocess.DEVNULL,
                                     stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,errors='replace',
                                     start_new_session=(os.name=='posix'))
            self.processes[jid]=process
        try:
            for raw in process.stdout:
                line=raw.rstrip();log.append(line)
                current=time.monotonic()
                if duration and line.startswith('out_time_us='):
                    try:progress=min(0.98,max(0,float(line.split('=',1)[1])/1e6/duration))
                    except ValueError:pass
                if current-stamp>0.4 or line=='progress=end':
                    changes={'logTail':'\n'.join(log)[-12000:],'progress':progress}
                    self.store.update_job(jid,**changes);stamp=current
                self._check(jid)
            code=process.wait()
            self._check(jid)
            self.store.update_job(jid,logTail='\n'.join(log)[-12000:])
            if code:raise StudioError('Le programme de rendu a échoué (code '+str(code)+'). '+ '\n'.join(log)[-2200:],500,'render_failed')
        finally:
            if process.poll() is None:
                self._terminate(process)
                try:process.wait(timeout=5)
                except subprocess.TimeoutExpired:pass
            if process.stdout:process.stdout.close()
            with self.lock:self.processes.pop(jid,None)

    def _worker(self, job, project):
        jid=job['id'];work=self.store.workspace/'jobs'/jid;work.mkdir(parents=True,exist_ok=True)
        try:
            self._check(jid)
            self.store.update_job(jid,status='running',startedAt=now())
            (work/'project.json').write_text(json.dumps({'project':project,'revision':job['revision']},ensure_ascii=False,indent=2),encoding='utf-8')
            kind=job['type']
            if kind=='export':outputs=self._export(jid,project,job['params'],work,job['revision'])
            elif kind=='proxy':outputs=self._proxy(jid,job['params'],work)
            elif kind=='waveform':outputs=self._waveform(jid,job['params'],work)
            elif kind=='audio_normalize':outputs=self._normalize(jid,job['params'],work)
            else:outputs=self._blender(jid,project,job['params'])
            with self.lock:
                self._check(jid)
                self.store.update_job(jid,status='completed',progress=1,finishedAt=now(),outputAssets=outputs)
        except Cancelled:
            self.store.update_job(jid,status='cancelled',finishedAt=now(),error=None)
        except Exception as exc:
            if self.events[jid].is_set():self.store.update_job(jid,status='cancelled',finishedAt=now(),error=None)
            else:self.store.update_job(jid,status='failed',finishedAt=now(),error=str(exc)[-4000:])
        finally:
            # Only derived temporary files; originals and successful managed assets stay immutable.
            for path in work.iterdir():
                if path.name.endswith(('.partial.mp4','.partial.wav','.partial.jpg','.pcm')):path.unlink(missing_ok=True)

    def _ffmpeg(self):
        binary=media.executable('ffmpeg')
        if not binary:raise StudioError('FFmpeg introuvable.',503)
        return [binary,'-hide_banner','-y','-nostdin','-threads','2','-filter_threads','1','-filter_complex_threads','1']

    def _import_output(self,jid,path,**metadata):
        self._check(jid)
        return self.store.import_asset(path,jobId=jid,**metadata)

    def _proxy(self,jid,params,work):
        source=self.store.get_asset(params['assetId']);path=self.store.asset_path(source)
        target=work/'proxy.partial.mp4';thumb=work/'thumbnail.partial.jpg'
        self._run(jid,self._ffmpeg()+['-i',path,'-map','0:v:0','-map','0:a?','-vf',
            'scale=640:360:force_original_aspect_ratio=decrease:force_divisible_by=2',
            '-c:v','libx264','-preset','veryfast','-crf','25','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k',
            '-movflags','+faststart','-progress','pipe:1',target],source['metadata'].get('duration'))
        proxy=self._import_output(jid,target,label=source['label']+' — proxy',role='proxy',sourceAssetId=source['id'])
        self._run(jid,self._ffmpeg()+['-i',target,'-frames:v','1','-update','1',thumb])
        thumbnail=self._import_output(jid,thumb,label=source['label']+' — vignette',role='thumbnail',sourceAssetId=source['id'])
        self.store.update_asset_derivatives(source['id'],proxyUrl=proxy['url'],proxyAssetId=proxy['id'],thumbnailUrl=thumbnail['url'])
        return [proxy,thumbnail]

    def _waveform(self,jid,params,work):
        source=self.store.get_asset(params['assetId']);pcm=work/'waveform.pcm'
        self._run(jid,self._ffmpeg()+['-i',self.store.asset_path(source),'-vn','-ac','1','-ar','8000','-f','s16le','-progress','pipe:1',pcm],source['metadata'].get('duration'))
        count=pcm.stat().st_size//2;bins=min(2048,max(1,count));step=max(1,math.ceil(count/bins));peaks=[]
        with pcm.open('rb') as stream:
            while raw:=stream.read(step*2):
                self._check(jid);samples=array.array('h');samples.frombytes(raw)
                if sys.byteorder!='little':samples.byteswap()
                peaks.append(round(max((abs(v) for v in samples),default=0)/32768,5))
        target=work/'waveform.json'
        target.write_text(dumps({'peaks':peaks,'durationSeconds':count/8000,'sampleRate':8000,'channels':1,'sourceAssetId':source['id'],'bins':len(peaks)}),encoding='utf-8')
        result=self._import_output(jid,target,label=source['label']+' — forme d’onde',role='waveform',sourceAssetId=source['id'])
        self.store.update_asset_derivatives(source['id'],waveformUrl=result['url'],waveformAssetId=result['id'])
        return [result]

    def _normalize(self,jid,params,work):
        source=self.store.get_asset(params['assetId']);target=work/'normalized.partial.wav'
        self._run(jid,self._ffmpeg()+['-i',self.store.asset_path(source),'-vn','-af','loudnorm=I=-16:TP=-1.5:LRA=11',
            '-ar','48000','-ac','2','-c:a','pcm_s24le','-progress','pipe:1',target],source['metadata'].get('duration'))
        return [self._import_output(jid,target,label=source['label']+' — normalisé −16 LUFS',role='audio_normalized',sourceAssetId=source['id'],normalization={'filter':'loudnorm','integratedTargetLufs':-16,'truePeakTargetDb':-1.5,'mode':'dynamic_one_pass'})]

    def _export_settings(self,project,params):
        profile=params.get('profile','preview')
        if profile not in {'preview','youtube','tiktok'}:raise StudioError('Profil export inconnu.')
        fps=number(params.get('fps',project['fps']),'fps',1,60,True)
        dimensions={'preview':(640,360),'youtube':(1920,1080),'tiktok':(1080,1920)}
        width=number(params.get('width',dimensions[profile][0]),'width',64,3840,True)
        height=number(params.get('height',dimensions[profile][1]),'height',64,3840,True)
        if width%2 or height%2:raise StudioError('Les dimensions H.264 doivent être paires.')
        tracks={t['id']:t for t in project['timeline']['tracks']}
        clips=[c for c in project['timeline']['clips'] if not c.get('muted') and not tracks[c['trackId']].get('muted') and tracks[c['trackId']]['kind'] in {'video','audio'}]
        if not clips:raise StudioError('Aucun clip réel à exporter. Importer une prise et la placer sur la timeline.',400,'empty_timeline')
        real_end=max(c['startFrame']+c['durationFrames'] for c in clips)
        start=number(params.get('startFrame',0),'startFrame',0,project['totalFrames']-1,True)
        default_end=min(real_end,start+10*project['fps']) if profile=='preview' else real_end
        end=number(params.get('endFrame',default_end),'endFrame',start+1,project['totalFrames'],True)
        clips=[c for c in clips if c['startFrame']<end and c['startFrame']+c['durationFrames']>start]
        if not clips:raise StudioError('La plage choisie ne contient aucun clip réel.',400,'empty_range')
        if len(clips)>128:raise StudioError('Cette plage contient plus de 128 clips. Exporter par chapitre puis importer les masters intermédiaires.')
        return {'profile':profile,'fps':fps,'width':width,'height':height,'startFrame':start,'endFrame':end,'clips':clips,'tracks':tracks}

    @staticmethod
    def _tempo(speed):
        chain=[]
        while speed>2:chain.append('atempo=2');speed/=2
        while speed<0.5:chain.append('atempo=0.5');speed/=0.5
        chain.append(f'atempo={speed:.10g}')
        return ','.join(chain)

    def _export(self,jid,project,params,work,revision):
        spec=self._export_settings(project,params);pfps=project['fps'];fps=spec['fps'];width=spec['width'];height=spec['height']
        start=spec['startFrame'];end=spec['endFrame'];duration=(end-start)/pfps;frames=round(duration*fps)
        target=work/'export.partial.mp4';command=self._ffmpeg()+['-f','lavfi','-i',f'color=c=black:s={width}x{height}:r={fps}:d={duration:.10f}']
        graph=['[0:v]setpts=PTS-STARTPTS[base0]'];vbase='base0';audio=[];used=[];input_index=1
        track_order={t['id']:i for i,t in enumerate(project['timeline']['tracks'])}
        clips=sorted(spec['clips'],key=lambda c:(track_order[c['trackId']],c['startFrame'],c['id']))
        for clip in clips:
            self._check(jid)
            track=spec['tracks'][clip['trackId']];asset=self.store.get_asset(clip['assetId']);path=self.store.asset_path(asset)
            left=max(start,clip['startFrame']);right=min(end,clip['startFrame']+clip['durationFrames'])
            offset=(left-clip['startFrame'])/pfps;length=(right-left)/pfps;delay=(left-start)/pfps
            speed=clip.get('speed',1);source_in=clip.get('inFrame',0)/pfps+offset*speed;full=clip['durationFrames']/pfps
            if asset['kind']=='image':command+=['-threads','1','-loop','1','-framerate',str(fps),'-i',path]
            else:command+=['-threads','2','-ss',f'{source_in:.10f}','-t',f'{length*speed+0.25:.10f}','-i',path]
            n=input_index;input_index+=1;used.append(clip['id'])
            if track['kind']=='video':
                filters=[f'trim=duration={length*speed:.10f}',f'setpts=(PTS-STARTPTS)/{speed:.10g}+{offset:.10f}/TB',f'fps={fps}']
                crop=clip.get('crop',{'mode':'fit','x':.5,'y':.5})
                # Vertical exports fill the screen unless the editor explicitly asks for fit on a vertical source.
                mode=params.get('fitMode') or ('fill' if spec['profile']=='tiktok' else crop.get('mode','fit'))
                if mode not in {'fit','fill'}:raise StudioError('fitMode invalide.')
                if mode=='fill':filters += [f'scale={width}:{height}:force_original_aspect_ratio=increase:force_divisible_by=2',f'crop={width}:{height}:(iw-ow)*{crop.get("x",.5)}:(ih-oh)*{crop.get("y",.5)}']
                else:filters += [f'scale={width}:{height}:force_original_aspect_ratio=decrease:force_divisible_by=2',f'pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:color=black']
                filters+=['setsar=1','format=yuv420p']
                color=clip.get('color',{})
                if color:filters.append('eq='+':'.join(f'{key}={color[key]}' for key in ('brightness','contrast','saturation','gamma') if key in color))
                fade_in=clip.get('fadeInFrames',0)/pfps;fade_out=clip.get('fadeOutFrames',0)/pfps
                if fade_in:filters.append(f'fade=t=in:st=0:d={fade_in:.10f}')
                if fade_out:filters.append(f'fade=t=out:st={full-fade_out:.10f}:d={fade_out:.10f}')
                filters.append(f'setpts=PTS-STARTPTS+{delay:.10f}/TB')
                graph.append(f'[{n}:v]'+','.join(filters)+f'[v{n}]')
                newbase=f'base{n}';graph.append(f'[{vbase}][v{n}]overlay=eof_action=pass:repeatlast=0:enable=\'gte(t,{delay:.10f})*lt(t,{delay+length:.10f})\'[{newbase}]');vbase=newbase
            else:
                gain=10**((clip.get('gainDb',0)+track.get('gainDb',0))/20)
                filters=[f'atrim=duration={length*speed:.10f}','asetpts=PTS-STARTPTS',self._tempo(speed),'aresample=48000','aformat=sample_fmts=fltp:channel_layouts=stereo',f'atrim=duration={length:.10f}','asetpts=N/SR/TB']
                expression=f'{gain:.10f}'
                fi=clip.get('fadeInFrames',0)/pfps;fo=clip.get('fadeOutFrames',0)/pfps
                if fi:expression+=f'*min(1,max(0,(t+{offset:.10f})/{fi:.10f}))'
                if fo:expression+=f'*min(1,max(0,({full-offset:.10f}-t)/{fo:.10f}))'
                filters += [f"volume='{expression}':eval=frame",f'adelay={round(delay*48000)}S:all=1']
                graph.append(f'[{n}:a]'+','.join(filters)+f'[a{n}]');audio.append(f'[a{n}]')
        graph.append(f'[{vbase}]trim=duration={duration:.10f},setpts=PTS-STARTPTS[outv]')
        graph.append(f'anullsrc=r=48000:cl=stereo,atrim=duration={duration:.10f}[silence]')
        graph.append('[silence]'+''.join(audio)+f'amix=inputs={len(audio)+1}:normalize=0:dropout_transition=0,alimiter=limit=0.95:level=0:latency=1,atrim=duration={duration:.10f}[outa]')
        filter_path=work/'filtergraph.txt';filter_path.write_text(';\n'.join(graph),encoding='utf-8')
        command+=['-filter_complex_script',filter_path,'-map','[outv]','-map','[outa]','-c:v','libx264','-threads','2','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-r',str(fps),'-c:a','aac','-b:a','192k','-ar','48000','-ac','2','-t',f'{duration:.10f}','-frames:v',str(frames),'-movflags','+faststart','-progress','pipe:1',target]
        self._run(jid,command,duration)
        result=self._import_output(jid,target,label=f'ANGLE MORT — {spec["profile"]} — r{revision} — {start}-{end}',role='export',projectRevision=revision,exportProfile=spec['profile'],rangeFrames=[start,end])
        manifest={k:v for k,v in spec.items() if k not in {'clips','tracks'}}
        manifest.update(revision=revision,clipIds=used,videoAudioPolicy='Audio mixed exclusively from audio tracks',outputAssetId=result['id'],sourceProject='project.json',createdAt=now())
        (work/'export-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
        return [result]

    def _blender(self,jid,project,params):
        from .blender_bridge import build_blender_job
        while not self.blender_lock.acquire(timeout=.2):self._check(jid)
        try:
            self._check(jid)
            request=build_blender_job(project,self.store.workspace,self.store.repo_root,{**params,'jobId':jid},assets=self.store.get_assets())
            self._run(jid,request['command'],cwd=request.get('cwd'))
            return [self._import_output(jid,Path(request['outputPath']),label='Blender — '+params.get('shotId','projet complet'),role='blender_render' if request['kind']=='image' else 'blender_project')]
        finally:self.blender_lock.release()
