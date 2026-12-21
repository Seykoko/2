#!/usr/bin/env python3
"""Create edge-tts narration, timed SRT subtitles and four simple generated SFX WAVs."""
import argparse, math, random, re, struct, subprocess, sys, wave
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def make_sfx(path,kind,duration=0.45,rate=44100):
    random.seed(kind); n=int(duration*rate)
    with wave.open(str(path),"wb") as f:
        f.setnchannels(1);f.setsampwidth(2);f.setframerate(rate)
        data=bytearray()
        for i in range(n):
            t=i/rate;env=max(0.0,1-i/n)
            if kind=="click": v=math.sin(2*math.pi*1800*t)*math.exp(-t*35)
            elif kind=="pop": v=(math.sin(2*math.pi*(180-100*t)*t)+0.25*random.uniform(-1,1))*math.exp(-t*12)
            elif kind=="boom": v=(math.sin(2*math.pi*(70+20*t)*t)+0.18*random.uniform(-1,1))*math.exp(-t*5)
            else: v=(random.uniform(-1,1)*0.55+math.sin(2*math.pi*(900-650*t)*t)*0.35)*env
            data.extend(struct.pack("<h",int(max(-1,min(1,v*0.7))*32767)))
        f.writeframes(data)
def main():
    p=argparse.ArgumentParser();p.add_argument("--script",default="scripts/episodes/ep_01_script.md");p.add_argument("--voice",default="en-US-GuyNeural");a=p.parse_args()
    source=(ROOT/a.script).read_text(encoding="utf-8")
    narration=re.search(r"## Narration\s*\n(.*?)(?:\n## |\Z)",source,re.S)
    if not narration: raise SystemExit("No ## Narration section found")
    lines=[re.sub(r"\s+"," ",x).strip() for x in narration.group(1).splitlines() if x.strip() and not x.strip().startswith(">")]
    text=" ".join(lines);text=re.sub(r"\[[^]]*\]","",text).strip()
    words=re.findall(r"\b[\w’'-]+\b",text)
    if not 140<=len(words)<=150: raise SystemExit(f"Narration must be 140–150 words; found {len(words)}. Add the approved narration first.")
    out=ROOT/"assets/audio";(out/"sfx").mkdir(parents=True,exist_ok=True)
    (out/"narration.txt").write_text(text,encoding="utf-8")
    subprocess.run([sys.executable,"-m","edge_tts","--voice",a.voice,"--text",text,"--write-media",str(out/"voiceover.mp3")],check=True)
    def stamp(sec):
        ms=int(sec*1000);h,ms=divmod(ms,3600000);m,ms=divmod(ms,60000);s,ms=divmod(ms,1000)
        return f"{h:02}:{m:02}:{s:02},{ms:03}"
    per=max(1,(len(words)+11)//12);chunks=[" ".join(words[i:i+per]) for i in range(0,len(words),per)]
    cues=[]
    for i,chunk in enumerate(chunks):
        cues.extend([str(i+1),f"{stamp(i*60/len(chunks))} --> {stamp((i+1)*60/len(chunks))}",chunk,""])
    (out/"subtitles.srt").write_text("\n".join(cues),encoding="utf-8")
    for name in ("whoosh","click","pop","boom"):make_sfx(out/"sfx"/(name+".wav"),name)
    print("AUDIO_AND_SFX_READY",len(words),"words")
if __name__=="__main__":main()
