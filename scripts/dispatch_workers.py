#!/usr/bin/env python3
"""Dispatch 60 exact 30-frame chunks to registered active GitHub repositories."""
import argparse, json, os, urllib.request, urllib.error
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
API="https://api.github.com"

def request(url, token, method="GET", payload=None):
    data=None if payload is None else json.dumps(payload).encode()
    req=urllib.request.Request(url,data=data,method=method,headers={
        "Accept":"application/vnd.github+json","Authorization":"Bearer "+token,
        "X-GitHub-Api-Version":"2022-11-28","User-Agent":"documentary-render-farm"})
    with urllib.request.urlopen(req,timeout=30) as response:
        return json.loads(response.read() or b"{}")

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--episode",default="episode_01")
    ap.add_argument("--release-tag",required=True)
    ap.add_argument("--registry",default="config/workers.json")
    args=ap.parse_args()
    token=os.environ.get("GH_FARM_PAT")
    if not token: raise SystemExit("GH_FARM_PAT environment variable is required")
    registry=json.loads((ROOT/args.registry).read_text())
    cfg=json.loads((ROOT/"config"/(args.episode+".json")).read_text())
    if cfg["fps"]!=30 or cfg["total_frames"]!=1800: raise SystemExit("Expected 1,800 frames at 30 FPS")
    active=[w for w in registry["workers"] if w["status"]=="active"]
    if len(active)!=60: raise SystemExit("Registry must contain exactly 60 active workers")
    sent=0
    for w in active:
        expected_start=(sent*30)+1
        expected_end=(sent+1)*30
        if (w["start_frame"],w["end_frame"])!=(expected_start,expected_end):
            raise SystemExit("Worker frame allocation is not contiguous at "+w["id"])
        payload={"event_type":"render-chunk","client_payload":{
            "episode":args.episode,"start_frame":w["start_frame"],"end_frame":w["end_frame"],
            "chunk_id":w["chunk_id"],"release_tag":args.release_tag,
            "master_repository":registry["master_repository"]}}
        request(f"{API}/repos/{w['repository']}/dispatches",token,"POST",payload)
        print("DISPATCHED",w["repository"],w["chunk_id"],w["start_frame"],w["end_frame"],flush=True)
        sent+=1
    print("DISPATCH_TOTAL",sent)

if __name__=="__main__": main()
