#!/usr/bin/env python3
import argparse
def plan(lines,duration=30.0,chunk=10.0,wps=2.5):
    lines=[l.strip() for l in lines if l.strip()]
    raw=[max(1.2,len(l.split())/wps) for l in lines]; total=sum(raw)
    scale=duration/total if total else 1; shots=[]; t=0.0
    for i,(line,r) in enumerate(zip(lines,raw),1):
        d=round(r*scale,2); shots.append({"shot":i,"start":round(t,2),"end":round(t+d,2),"seconds":d,"chunk":int(t//chunk)+1,"line":line}); t+=d
    return shots,total
def ts(sec):
    ms=int(round((sec-int(sec))*1000)); s=int(sec); return f"{s//3600:02d}:{s%3600//60:02d}:{s%60:02d},{ms:03d}"
def to_srt(shots): return "\n\n".join(f"{s['shot']}\n{ts(s['start'])} --> {ts(s['end'])}\n{s['line']}" for s in shots)+"\n"
def to_md(shots): return "| Shot | Time | Chunk | Line |\n|---|---|---|---|\n"+"\n".join(f"| {s['shot']} | {s['start']:.1f}-{s['end']:.1f}s | {s['chunk']} | {s['line']} |" for s in shots)+"\n"
def main():
    p=argparse.ArgumentParser(); p.add_argument("script"); p.add_argument("--duration",type=float,default=30); p.add_argument("--chunk",type=float,default=10); p.add_argument("--wps",type=float,default=2.5,help="narration words per second"); p.add_argument("--srt"); p.add_argument("--md")
    a=p.parse_args(); lines=open(a.script).read().splitlines(); shots,raw=plan(lines,a.duration,a.chunk,wps=a.wps)
    if raw>a.duration*1.15: print(f"WARNING: script naturally runs ~{raw:.0f}s for a {a.duration:.0f}s target. Cut words or speak faster.")
    print(to_md(shots))
    if a.srt: open(a.srt,"w").write(to_srt(shots)); print("Wrote",a.srt)
    if a.md: open(a.md,"w").write(to_md(shots)); print("Wrote",a.md)
if __name__=="__main__": main()
