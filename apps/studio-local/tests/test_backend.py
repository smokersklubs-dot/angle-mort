"""Behavioral integration tests: revision races, private media, and real FFmpeg output."""
from __future__ import annotations
import array
import concurrent.futures
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request

APP=Path(__file__).resolve().parents[1]
REPO=APP.parents[1]
sys.path.insert(0,str(APP))
from studio import media
from studio.store import Store, StudioError
from studio.jobs import Jobs, TERMINAL
from studio.server import make_server


class BackendTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixtures=tempfile.TemporaryDirectory(prefix='am-fixtures-')
        cls.source=Path(cls.fixtures.name)/'two-scenes.mp4'
        cls.still=Path(cls.fixtures.name)/'still.png'
        binary=media.executable('ffmpeg')
        if binary:
            args=[binary,'-v','error','-y','-threads','2','-filter_complex_threads','1',
                  '-f','lavfi','-i','color=red:s=160x90:r=24:d=2',
                  '-f','lavfi','-i','sine=frequency=440:sample_rate=48000:duration=2',
                  '-f','lavfi','-i','color=blue:s=160x90:r=24:d=2',
                  '-f','lavfi','-i','sine=frequency=880:sample_rate=48000:duration=2',
                  '-filter_complex','[0:v][1:a][2:v][3:a]concat=n=2:v=1:a=1[v][a]',
                  '-map','[v]','-map','[a]','-c:v','libx264','-threads','2','-preset','ultrafast','-pix_fmt','yuv420p','-c:a','aac',str(cls.source)]
            subprocess.run(args,capture_output=True,check=True,timeout=30)
            subprocess.run([binary,'-v','error','-y','-i',str(cls.source),'-frames:v','1','-update','1',str(cls.still)],capture_output=True,check=True,timeout=15)

    @classmethod
    def tearDownClass(cls):cls.fixtures.cleanup()

    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix='am-backend-')
        self.store=Store(Path(self.temp.name)/'workspace',repo_root=REPO,seed_media=False)
        self.jobs=Jobs(self.store)

    def tearDown(self):
        self.jobs.close();self.temp.cleanup()

    def command(self,kind,payload):
        return self.store.command(self.store.get_project()['revision'],kind,payload,'test')

    def clip(self,asset,track='V1',**options):
        result=self.command('timeline.clip.add',{'clip':{'assetId':asset['id'],'trackId':track,
             'startFrame':0,'inFrame':0,'durationFrames':24,**options}})
        return result['project']['timeline']['clips'][-1]

    def finish(self,job,timeout=20):
        end=time.monotonic()+timeout
        while time.monotonic()<end:
            state=self.store.get_job(job['id'])
            if state['status'] in TERMINAL:return state
            time.sleep(.025)
        self.fail('La tâche ne se termine pas : '+str(self.store.get_job(job['id'])))

    def require_media(self):
        if not self.source.is_file():self.skipTest('FFmpeg indisponible')
        return self.store.import_asset(self.source)

    def test_revision_compare_and_swap_and_restore(self):
        barrier=threading.Barrier(2)
        def edit(value):
            barrier.wait()
            try:return self.store.command(0,'shot.update',{'shotId':'E01_S01','patch':{'action':value}},value)
            except StudioError as exc:return exc
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            results=list(pool.map(edit,['Claude','Codex']))
        self.assertEqual(len([r for r in results if isinstance(r,dict)]),1)
        self.assertEqual([r.status for r in results if isinstance(r,StudioError)],[409])
        changed=self.store.get_project()['project']['shots'][0]['action']
        restored=self.command('revision.restore',{'revision':0})
        self.assertEqual(restored['revision'],2)
        self.assertNotEqual(restored['project']['shots'][0]['action'],changed)
        self.assertEqual(self.store.get_project(1)['project']['shots'][0]['action'],changed)
        self.assertEqual(len(self.store.revisions()),3)

    def test_import_is_immutable_and_deduplicated(self):
        path=Path(self.temp.name)/'reference.txt';path.write_text('reference approuvée',encoding='utf-8')
        asset=self.store.import_asset(path,role='reference')
        self.assertEqual(asset['sha256'],hashlib.sha256(path.read_bytes()).hexdigest())
        self.assertEqual(self.store.import_asset(path)['id'],asset['id'])
        path.write_text('original changé',encoding='utf-8')
        self.assertEqual(self.store.asset_path(asset).read_text(),'reference approuvée')
        self.assertEqual(len(self.store.get_assets()),1)

    def test_invalid_trim_rolls_back_and_split_tracks_source_offset(self):
        asset=self.require_media();clip=self.clip(asset,durationFrames=48,speed=2)
        revision=self.store.get_project()['revision']
        with self.assertRaises(StudioError):self.command('timeline.clip.update',{'clipId':clip['id'],'patch':{'durationFrames':96}})
        self.assertEqual(self.store.get_project()['revision'],revision)
        self.command('timeline.clip.split',{'clipId':clip['id'],'frame':24})
        clips=sorted(self.store.get_project()['project']['timeline']['clips'],key=lambda x:x['startFrame'])
        self.assertEqual([(c['startFrame'],c['inFrame'],c['durationFrames']) for c in clips],[(0,0,24),(24,48,24)])

    def test_partial_upsert_preserves_staging_and_changed_speaker_requires_review(self):
        self.command('scene.prop.upsert',{'shotId':'E01_S01','prop':{'id':'van','position':[3,0,4],'type':'vehicle'}})
        result=self.command('scene.prop.upsert',{'shotId':'E01_S01','prop':{'id':'van','label':'Fourgon'}})
        self.assertEqual(result['project']['shots'][0]['props'][0]['position'],[3,0,4])
        self.command('voice.upsert',{'voice':{'id':'v','label':'Source locale','characterId':'marvin','provider':'local','status':'approved'}})
        result=self.command('voice.upsert',{'voice':{'id':'v','label':'Nom corrigé'}})
        self.assertEqual(result['project']['voices'][0]['status'],'approved')
        result=self.command('dialogue.update',{'shotId':'E01_DYLAN_DIALOGUE','index':0,'patch':{'speaker':'marvin'}})
        dialogue=next(s for s in result['project']['shots'] if s['id']=='E01_DYLAN_DIALOGUE')['dialogue'][0]
        self.assertEqual(dialogue['status'],'proposed');self.assertEqual(dialogue['timingStatus'],'edited_requires_audio_review')

    def test_http_token_origin_host_upload_and_range(self):
        server=make_server(self.store,self.jobs,port=0)
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        base='http://127.0.0.1:'+str(server.server_port)
        def request(path,data=None,headers=None):
            return urllib.request.urlopen(urllib.request.Request(base+path,data=data,headers=headers or {}),timeout=10)
        try:
            token=json.load(request('/api/session'))['token']
            payload=json.dumps({'expectedRevision':0,'type':'shot.update','payload':{'shotId':'E01_S01','patch':{'action':'HTTP'}}}).encode()
            with self.assertRaises(urllib.error.HTTPError) as error:request('/api/command',payload,{'Content-Type':'application/json'})
            self.assertEqual(error.exception.code,403)
            with self.assertRaises(urllib.error.HTTPError) as error:request('/api/session',headers={'Origin':'https://external.example'})
            self.assertEqual(error.exception.code,403)
            with self.assertRaises(urllib.error.HTTPError) as error:request('/api/session',headers={'Host':'external.example:'+str(server.server_port)})
            self.assertEqual(error.exception.code,403)
            result=json.load(request('/api/command',payload,{'Content-Type':'application/json','X-Studio-Token':token}))
            self.assertEqual(result['revision'],1)
            asset=json.load(request('/api/assets/upload?name=uploaded.txt',b'0123456789',{'Content-Type':'application/octet-stream','X-Studio-Token':token}))['asset']
            response=request(asset['url'],headers={'Range':'bytes=2-5'})
            self.assertEqual(response.status,206);self.assertEqual(response.headers['Content-Range'],'bytes 2-5/10');self.assertEqual(response.read(),b'2345')
            self.assertEqual(request(asset['url'],headers={'Range':'bytes=-3'}).read(),b'789')
            with self.assertRaises(urllib.error.HTTPError) as error:request(asset['url'],headers={'Range':'bytes=10-'})
            self.assertEqual(error.exception.code,416)
        finally:server.shutdown();server.server_close();thread.join()

    def test_export_real_24fps_trim_overlay_audio_mix_and_gain(self):
        asset=self.require_media()
        self.clip(asset,inFrame=48,durationFrames=24)
        self.clip(asset,track='V2',startFrame=12,inFrame=0,durationFrames=12)
        self.clip(asset,track='A1',inFrame=48,durationFrames=24,gainDb=-6)
        self.clip(asset,track='A4',inFrame=0,durationFrames=24,gainDb=-12)
        snapshot_revision=self.store.get_project()['revision']
        job=self.jobs.enqueue({'type':'export','profile':'preview','startFrame':0,'endFrame':24,'width':160,'height':90,'expectedRevision':snapshot_revision})
        # A concurrent edit must not change the already queued render snapshot.
        self.command('timeline.track.update',{'trackId':'A1','patch':{'muted':True}})
        result=self.finish(job)
        self.assertEqual(result['status'],'completed',result.get('error'))
        self.assertEqual(result['revision'],snapshot_revision)
        output=self.store.asset_path(result['outputAssets'][0]);probe=media.executable('ffprobe');binary=media.executable('ffmpeg')
        data=json.loads(subprocess.check_output([probe,'-v','error','-count_frames','-show_streams','-of','json',str(output)]))
        video=next(s for s in data['streams'] if s['codec_type']=='video')
        self.assertEqual((video['width'],video['height'],video['avg_frame_rate'],int(video['nb_read_frames'])),(160,90,'24/1',24))
        pixels=subprocess.check_output([binary,'-v','error','-i',str(output),'-vf',"select='eq(n,0)+eq(n,18)',scale=1:1",'-vsync','0','-f','rawvideo','-pix_fmt','rgb24','-'])
        self.assertEqual(len(pixels),6);self.assertGreater(pixels[2],200);self.assertGreater(pixels[3],200)
        raw=subprocess.check_output([binary,'-v','error','-i',str(output),'-vn','-ar','48000','-ac','1','-f','f32le','-'])
        samples=array.array('f');samples.frombytes(raw)
        if sys.byteorder!='little':samples.byteswap()
        samples=samples[4800:38400]
        def amplitude(freq):
            cosine=sum(x*math.cos(2*math.pi*freq*i/48000) for i,x in enumerate(samples))
            sine=sum(x*math.sin(2*math.pi*freq*i/48000) for i,x in enumerate(samples))
            return 2*math.hypot(cosine,sine)/len(samples)
        low=amplitude(440);high=amplitude(880)
        self.assertGreater(low,.01);self.assertGreater(high/low,1.6);self.assertLess(high/low,2.5)

    def test_waveform_proxy_normalization_and_cancel_real_process(self):
        asset=self.require_media()
        for kind in ('waveform','proxy','audio_normalize'):
            job=self.finish(self.jobs.enqueue({'type':kind,'assetId':asset['id']}))
            self.assertEqual(job['status'],'completed',job.get('error'))
        updated=self.store.get_asset(asset['id'])
        self.assertIn('proxyUrl',updated);self.assertIn('thumbnailUrl',updated)
        waveform=json.loads(self.store.asset_path(updated['waveformAssetId']).read_text())
        self.assertGreater(len(waveform['peaks']),100);self.assertGreater(max(waveform['peaks']),.05)
        still=self.store.import_asset(self.still);self.clip(still,durationFrames=14400)
        job=self.jobs.enqueue({'type':'export','profile':'youtube','width':1920,'height':1080,'endFrame':14400})
        deadline=time.monotonic()+10
        while job['id'] not in self.jobs.processes and time.monotonic()<deadline:time.sleep(.01)
        self.assertIn(job['id'],self.jobs.processes,'Le vrai processus FFmpeg doit démarrer avant annulation.')
        process=self.jobs.processes[job['id']]
        self.jobs.cancel(job['id']);result=self.finish(job,timeout=10)
        self.assertEqual(result['status'],'cancelled');self.assertEqual(result['outputAssets'],[]);self.assertIsNotNone(process.poll())

    def test_speed_and_black_silent_gaps_are_rendered(self):
        asset=self.require_media()
        self.clip(asset,startFrame=24,durationFrames=48,speed=2)
        self.clip(asset,track='A1',startFrame=24,durationFrames=48,speed=2)
        result=self.finish(self.jobs.enqueue({'type':'export','profile':'preview','endFrame':96,'width':160,'height':90}))
        self.assertEqual(result['status'],'completed',result.get('error'))
        output=self.store.asset_path(result['outputAssets'][0]);binary=media.executable('ffmpeg')
        pixels=subprocess.check_output([binary,'-v','error','-i',str(output),'-vf',"select='eq(n,0)+eq(n,36)+eq(n,60)+eq(n,84)',scale=1:1",'-vsync','0','-f','rawvideo','-pix_fmt','rgb24','-'])
        self.assertEqual(len(pixels),12)
        self.assertLess(max(pixels[:3]),10);self.assertGreater(pixels[3],200);self.assertGreater(pixels[8],200);self.assertLess(max(pixels[9:]),10)
        raw=subprocess.check_output([binary,'-v','error','-i',str(output),'-vn','-ar','8000','-ac','1','-f','s16le','-'])
        samples=array.array('h');samples.frombytes(raw)
        if sys.byteorder!='little':samples.byteswap()
        self.assertLess(max(abs(v) for v in samples[800:6400]),10)
        self.assertGreater(max(abs(v) for v in samples[10000:18000]),500)
        self.assertLess(max(abs(v) for v in samples[27000:30000]),10)


if __name__=='__main__':unittest.main(verbosity=2)
