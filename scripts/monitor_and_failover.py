#!/usr/bin/env python3
"""Poll the master release, dispatch missing chunks to standby workers, then request assembly."""
import argparse,json,os,time,urllib.request,urllib.error
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
API="https://api.github.com"

def req(url,token,method="GET",payload=None):
    data=None if payload is None else json.dumps(payload).encode()
    q=urllib.request.Request(url,data=data,method=method,headers={"Accept":"application/vnd.github+json","Authorization":"Bearer "+token,"X-GitHub-Api-Version":"2022-11-28","User-Agent":"documentary-render-farm"})
    with urllib.request.urlopen(q,timeout=30) as r: return json.loads(r.read() or b"{}")

def main():
    p=argparse.ArgumentParser();p.add_argument("--release-tag",required=True);p.add_argument("--timeout-minutes",type=int,default=90);p.add_argument("--poll-seconds",type=int,default=60);a=p.parse_args()
    token=os.environ.get("GH_FARM_PAT")
    if not token: raise SystemExit("GH_FARM_PAT is required")
    reg=json.loads((ROOT/"config/workers.json").read_text()); master=reg["master_repository"]
    workers=reg["workers"]; active=[w for w in workers if w["status"]=="active"]; standby=[w for w in workers if w["status"]=="standby"]
    deadline=time.time()+a.timeout_minutes*60; used=set(); dispatched={}
    while time.time()<deadline:
        release=req(f"{API}/repos/{master}/releases/tags/{a.release_tag}",token)
        assets={x["name"] for x in release.get("assets",[])}
        missing=[w for w in active if w["chunk_id"]+".zip" not in assets]
        if not missing:
            print("ALL_60_CHUNKS_PRESENT")
            req(f"{API}/repos/{master}/dispatches",token,"POST",{"event_type":"assemble-episode","client_payload":{"episode":"episode_01","release_tag":a.release_tag}})
            return
        for w in missing:
            # Allow one failover dispatch per missing chunk after the initial grace period.
            if w["chunk_id"] not in dispatched and time.time() > deadline-(a.timeout_minutes-10)*60:
                backup=next((b for b in standby if b["id"] not in used),None)
                if backup is None: print("NO_STANDBY_REMAINING",w["chunk_id"]); continue
                payload={"event_type":"render-chunk","client_payload":{"episode":"episode_01","start_frame":w["start_frame"],"end_frame":w["end_frame"],"chunk_id":w["chunk_id"],"release_tag":a.release_tag,"master_repository":master,"failover":True}}
                req(f"{API}/repos/{backup['repository']}/dispatches",token,"POST",payload)
                used.add(backup["id"]);dispatched[w["chunk_id"]]=backup["id"]
                print("FAILOVER",w["chunk_id"],"->",backup["repository"],flush=True)
        print("WAITING_FOR_CHUNKS",len(assets),"assets",len(missing),"missing",flush=True)
        time.sleep(a.poll_seconds)
    raise SystemExit("Farm timed out; missing chunks remain. Re-run monitor to resume.")

if __name__=="__main__": main()
