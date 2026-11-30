#!/usr/bin/env python3
"""Start the local ANGLE MORT studio or its MCP stdio bridge."""
from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path

APP_ROOT=Path(__file__).resolve().parent
REPO_ROOT=APP_ROOT.parents[1]
DEFAULT_WORKSPACE=APP_ROOT/'workspace-local'


def main(argv=None):
    parser=argparse.ArgumentParser(description='ANGLE MORT — studio cinéma local, révisions et médias immuables.')
    parser.add_argument('--workspace',default=None,help='Dossier de données local (aussi accepté après la sous-commande).')
    commands=parser.add_subparsers(dest='command',required=True)
    for name in ('init','serve','doctor'):
        command=commands.add_parser(name)
        command.add_argument('--workspace',dest='sub_workspace',default=None)
        command.add_argument('--no-seed-media',action='store_true',help='Initialiser uniquement le conducteur (tests / projet vide).')
        if name=='serve':
            command.add_argument('--port',type=int,default=8765)
            command.add_argument('--open',action='store_true',help='Ouvrir le studio dans le navigateur local.')
    mcp=commands.add_parser('mcp',help='Pont MCP stdio pour Claude Code et Codex.')
    mcp.add_argument('--url',default='http://127.0.0.1:8765')
    args=parser.parse_args(argv)
    try:
        if args.command=='mcp':
            from studio.mcp_server import serve
            return serve(url=args.url) or 0
        from studio import media
        if args.command=='doctor':
            print(json.dumps(media.diagnostics(REPO_ROOT),ensure_ascii=False,indent=2));return 0
        from studio.store import Store
        workspace=args.sub_workspace or args.workspace or DEFAULT_WORKSPACE
        store=Store(workspace,repo_root=REPO_ROOT,seed_media=not args.no_seed_media)
        if args.command=='init':
            project=store.get_project()
            print(json.dumps({'workspace':str(store.workspace),'revision':project['revision'],'shots':len(project['project']['shots']),
                  'timelineFrames':project['project']['totalFrames'],'assets':len(store.get_assets())},ensure_ascii=False,indent=2));return 0
        from studio.jobs import Jobs
        from studio.server import make_server
        jobs=Jobs(store)
        try:
            server=make_server(store,jobs,port=args.port)
            url=f'http://127.0.0.1:{server.server_port}'
            print('ANGLE MORT local : '+url,flush=True)
            print('Données : '+str(store.workspace),flush=True)
            if args.open:
                import webbrowser
                webbrowser.open(url)
            try:server.serve_forever(poll_interval=.3)
            except KeyboardInterrupt:pass
            finally:server.server_close()
        finally:jobs.close()
        return 0
    except Exception as exc:
        print(type(exc).__name__+': '+str(exc),file=sys.stderr);return 1


if __name__=='__main__':raise SystemExit(main())
