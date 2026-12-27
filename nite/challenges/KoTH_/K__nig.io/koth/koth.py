#!/usr/bin/env python3
"""König.io client: submit a game bot once, then monitor official matches."""
import argparse
import datetime
import getpass
import hashlib
import json
import os
from pathlib import Path
import time
import urllib.error
import urllib.request

ORIGIN='https://riscio.nitectf.com'


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        return None


class Client:
    def __init__(self,token):
        token=token.strip()
        if not token or any(c.isspace() for c in token) or ';' in token:
            raise ValueError('Invalid RISCIO_TOKEN')
        self.token=token
        self.opener=urllib.request.build_opener(NoRedirect())

    def request(self,path,source=None):
        headers={'Accept':'application/json','Cookie':'riscio_token='+self.token}
        if source is not None:headers['Content-Type']='text/x-asm'
        req=urllib.request.Request(ORIGIN+path,data=source,headers=headers)
        with self.opener.open(req,timeout=25) as response:
            return json.load(response)


def stamp():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def summary(me):
    return {k:me.get(k) for k in ('name','team_id','rank','rating',
        'active_submission_id','rating_matches','matches')}


def status(client,out=None,download=False,seen=None):
    me=client.request('/api/me')
    team=int(me['team_id'])
    matches=client.request(f'/api/matches?team_id={team}&limit=12&offset=0')
    result={'at':stamp(),**summary(me),'recent_matches':matches}
    if out:
        out.mkdir(parents=True,exist_ok=True)
        (out/'status.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
        with (out/'history.jsonl').open('a') as f:
            f.write(json.dumps({'at':result['at'],**summary(me)})+'\n')
    for match in matches:
        if match['status']!='finished':continue
        mid=match['match_id']
        if seen is not None and mid in seen:continue
        own=next((p for p in match['participants'] if p['team_id']==team),{})
        print(f"match {mid}: place={own.get('rank')} score={own.get('score')}",flush=True)
        if download and out:
            dest=out/'replays'/f'{mid}.json'
            if not dest.exists():
                data=client.request('/api/replay?id='+mid)
                dest.parent.mkdir(parents=True,exist_ok=True)
                dest.write_text(json.dumps(data)+'\n')
        if seen is not None:seen.add(mid)
    print(json.dumps({'at':result['at'],**summary(me)},ensure_ascii=False),flush=True)
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='command',required=True)
    sub.add_parser('status')
    watch=sub.add_parser('watch')
    watch.add_argument('--interval',type=int,default=30)
    watch.add_argument('--minutes',type=float,default=60)
    watch.add_argument('--out',type=Path,default=Path('run'))
    watch.add_argument('--replays',action='store_true')
    submit=sub.add_parser('submit')
    submit.add_argument('file',type=Path)
    submit.add_argument('--dry-run',action='store_true')
    args=parser.parse_args()
    source=None
    if args.command=='submit':
        source=args.file.read_bytes()
        source.decode('utf-8')
        if len(source)>65536:parser.error('Source exceeds 64 KiB')
        if not source.strip():parser.error('Source is empty')
        print(json.dumps({'file':str(args.file),'bytes':len(source),
                          'sha256':hashlib.sha256(source).hexdigest()}))
        if args.dry_run:return
    if args.command=='watch' and (args.interval<30 or args.minutes<=0):
        parser.error('--interval must be >=30 and --minutes must be positive')
    client=Client(os.getenv('RISCIO_TOKEN') or getpass.getpass('riscio_token: '))
    if args.command=='submit':
        # No automatic resubmission: each new version starts a fresh rating.
        print(json.dumps(client.request('/api/submissions',source),indent=2))
    elif args.command=='status':status(client)
    else:
        config=client.request('/api/config')
        interval=max(args.interval,config.get('leaderboard_poll_ms',30000)/1000)
        deadline=time.monotonic()+args.minutes*60
        seen=set()
        while time.monotonic()<deadline:
            delay=interval
            try:status(client,args.out,args.replays,seen)
            except urllib.error.HTTPError as e:
                if e.code in (401,403):raise SystemExit('Authentication expired; refresh RISCIO_TOKEN')
                if e.code==429:
                    try:delay=max(delay,float(e.headers.get('Retry-After',60)))
                    except ValueError:delay=max(delay,60)
                else:delay=max(delay,60)
                print(f'HTTP {e.code}; retry in {delay:g}s',flush=True)
            except (urllib.error.URLError,TimeoutError,OSError,json.JSONDecodeError) as e:
                delay=max(delay,60)
                print(f'Request failed ({type(e).__name__}); retry in {delay:g}s',flush=True)
            time.sleep(min(delay,max(0,deadline-time.monotonic())))


if __name__=='__main__':
    try:main()
    except KeyboardInterrupt:pass
    except urllib.error.HTTPError as e:
        raise SystemExit(f'HTTP {e.code}: operation failed (401/403: refresh token; 429: wait)')
    except urllib.error.URLError as e:
        raise SystemExit(f'Connection failed: {e.reason}')
