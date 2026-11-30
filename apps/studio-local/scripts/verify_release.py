#!/usr/bin/env python3
"""End-to-end verification with actual V52 media, HTTP, MCP and local encoders.

Run only against a disposable workspace. It does not authenticate a provider,
spend credits or modify the archived project. Browser QA remains a separate step.
"""
import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import threading
import time
import urllib.request

APP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP))
from studio.store import Store
from studio.jobs import Jobs
from studio.server import make_server
from studio.media import probe


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--workspace', type=Path, required=True)
    parser.add_argument('--output-dir', type=Path, required=True)
    parser.add_argument('--blender', action='store_true')
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    store = Store(args.workspace, repo_root=APP.parents[1])
    jobs = Jobs(store)
    server = make_server(store, jobs, port=0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f'http://127.0.0.1:{server.server_port}'
    token = server.session_token

    def request(path, body=None):
        data = json.dumps(body).encode() if body is not None else None
        headers = {'Content-Type': 'application/json', 'X-Studio-Token': token} if data else {}
        with urllib.request.urlopen(urllib.request.Request(base + path, data=data, headers=headers), timeout=30) as response:
            return json.load(response)

    def wait(job_id, timeout=180):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            job = request('/api/jobs/' + job_id)['job']
            if job['status'] in {'completed', 'failed', 'cancelled'}:
                if job['status'] != 'completed':
                    raise RuntimeError(json.dumps(job, ensure_ascii=False))
                return job
            time.sleep(.2)
        raise TimeoutError(job_id)

    report = {'kind': 'local-release-integration-test', 'externalGeneration': False, 'browserTested': False, 'checks': []}
    try:
        with urllib.request.urlopen(base, timeout=10) as response:
            html = response.read().decode()
            assert response.status == 200 and 'id="root"' in html
        frontend_assets = re.findall(r'(?:src|href)="(/assets/[^\"]+)"', html)
        assert frontend_assets, 'Build frontend absent du HTML servi'
        for url in frontend_assets:
            with urllib.request.urlopen(base + url, timeout=10) as response:
                assert response.status == 200 and len(response.read()) > 0
        report['checks'].append('Bundled frontend HTML, JavaScript and CSS served over local HTTP')
        state = request('/api/state')
        report['initialRevision'] = state['revision']
        report['assets'] = len(state['assets'])
        report['shots'] = len(state['project']['shots'])
        shot = next(s for s in state['project']['shots'] if s['id'] == 'E01_FINAL_P02')
        report['audit'] = request('/api/audit')
        assert report['audit']['durations']['videoCoveredSeconds'] == 150
        assert report['audit']['durations']['plannedSeconds'] == 600
        report['checks'].append('Actual 150-second V52 film distinguished from 600-second plan')
        package = request('/api/package/' + shot['id'])
        (args.output_dir / 'marvin-shot-package.json').write_text(json.dumps(package, ensure_ascii=False, indent=2), encoding='utf-8')
        report['checks'].append('Marvin provider-neutral shot package returned by HTTP')
        for profile, width, height in [('youtube', 640, 360), ('tiktok', 360, 640)]:
            payload = {'type': 'export', 'expectedRevision': state['revision'], 'profile': profile,
                       'startFrame': shot['startFrame'], 'endFrame': shot['startFrame'] + shot['durationFrames'],
                       'width': width, 'height': height}
            job = wait(request('/api/jobs', payload)['job']['id'])
            output = job['outputAssets'][0]
            asset = store.get_asset(output if isinstance(output, str) else output['id'])
            path = store.asset_path(asset)
            metadata = probe(path, 'video')
            assert abs(metadata['duration'] - 2.5) <= .1, metadata
            assert metadata['width'] == width and metadata['height'] == height, metadata
            assert metadata['hasAudio'], metadata
            # A full decode catches corrupt packets and finalisation errors.
            subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 'null', '-'], check=True, capture_output=True)
            filename = f'qa-source-v52-{profile}-2_5s.mp4'
            shutil.copyfile(path, args.output_dir / filename)
            report.setdefault('exports', []).append({'profile': profile, 'file': filename, 'metadata': metadata, 'sha256': asset['sha256'], 'source': 'existing V52, no new mouth correction'})
        report['checks'].append('Both 2.5-second exports encoded and completely decoded with audio')
        messages = [
            {'jsonrpc': '2.0', 'id': 1, 'method': 'initialize', 'params': {'protocolVersion': '2025-03-26', 'capabilities': {}, 'clientInfo': {'name': 'release-verification', 'version': '1'}}},
            {'jsonrpc': '2.0', 'method': 'notifications/initialized'},
            {'jsonrpc': '2.0', 'id': 2, 'method': 'tools/list'},
            {'jsonrpc': '2.0', 'id': 3, 'method': 'tools/call', 'params': {'name': 'studio_audit', 'arguments': {}}},
        ]
        result = subprocess.run([sys.executable, str(APP / 'studio.py'), 'mcp', '--url', base],
                                input=''.join(json.dumps(m) + '\n' for m in messages), text=True, capture_output=True, timeout=30, check=True)
        responses = [json.loads(line) for line in result.stdout.splitlines()]
        assert len(responses) == 3 and all('error' not in r for r in responses), responses
        assert not responses[2]['result'].get('isError'), responses[2]
        report['mcpToolCount'] = len(responses[1]['result']['tools'])
        report['checks'].append('Real stdio MCP initialize, tools/list and audit call via HTTP')
        if args.blender:
            job = wait(request('/api/jobs', {'type': 'blender_frame', 'shotId': shot['id'], 'frame': 0, 'width': 384, 'height': 216, 'expectedRevision': state['revision']})['job']['id'])
            output = job['outputAssets'][0]
            asset = store.get_asset(output if isinstance(output, str) else output['id'])
            shutil.copyfile(store.asset_path(asset), args.output_dir / 'qa-marvin-whitebox.png')
            report['checks'].append('Blender frame rendered through API queue and ingested as new asset')
        report['result'] = 'passed'
    finally:
        server.shutdown()
        server.server_close()
        jobs.close()
        thread.join(timeout=3)
    (args.output_dir / 'integration-report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k != 'audit'}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
