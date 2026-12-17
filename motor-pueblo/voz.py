import asyncio, json, os, subprocess, sys
import numpy as np, edge_tts
SR=44100
lines=json.load(open(sys.argv[1])); out=sys.argv[2]
# RITMO (Victor 17-dic: más rápido): narrador +20 %, personajes +10 %, pausas cortas
NR=os.environ.get("NARR_RATE","+20%")
VOICES={"N":("es-ES-AlvaroNeural",NR,"+0Hz"),"A":("es-ES-AlvaroNeural","+10%","-22Hz"),"B":("es-ES-ElviraNeural","+12%","+0Hz"),"C":("es-ES-AlvaroNeural","+15%","+35Hz")}
proxy=os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
def decode(b):
    p=subprocess.run(["ffmpeg","-loglevel","error","-i","pipe:0","-f","s16le","-ac","1","-ar",str(SR),"pipe:1"],input=b,capture_output=True,check=True)
    return np.frombuffer(p.stdout,np.int16).astype(np.float32)/32768
async def synth(text,v):
    c=edge_tts.Communicate(text,v[0],rate=v[1],pitch=v[2],boundary="WordBoundary",proxy=proxy)
    a=bytearray(); w=[]
    async for ch in c.stream():
        if ch["type"]=="audio": a+=ch["data"]
        elif ch["type"]=="WordBoundary": w.append([ch["text"],ch["offset"]/1e7,(ch["offset"]+ch["duration"])/1e7])
    return decode(bytes(a)),w
def trim(x,thr=0.008):
    n=len(x)//441; e=np.sqrt((x[:n*441].reshape(n,441)**2).mean(1))
    idx=np.where(e>thr)[0]; a=max(0,idx[0]*441-441); b=min(len(x),(idx[-1]+1)*441+441*3)
    return x[a:b],a/SR
chunks=[]; words=[]; t=0.1; lines_t=[]
chunks.append(np.zeros(int(0.1*SR),np.float32))
for i,(sp,txt) in enumerate(lines):
    x,w=asyncio.run(synth(txt,VOICES[sp])); x,off=trim(x)
    if sp=="A": x=x*1.1
    for wd in w: words.append({"text":wd[0],"start":round(t+wd[1]-off,3),"end":round(t+wd[2]-off,3),"line":i,"sp":sp})
    lines_t.append({"line":i,"sp":sp,"start":round(t,3),"end":round(t+len(x)/SR,3),"text":txt})
    chunks.append(x); t+=len(x)/SR
    gap=0.22 if (sp=="A" or (i+1<len(lines) and lines[i+1][0]=="A")) else 0.12
    if txt.endswith(":"): gap=0.18
    chunks.append(np.zeros(int(gap*SR),np.float32)); t+=gap
y=np.concatenate(chunks); y=np.clip(y,-1,1)
import wave
with wave.open(out+"/voice.wav","wb") as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((y*32767).astype(np.int16).tobytes())
json.dump({"words":words,"lines":lines_t,"dur":round(len(y)/SR,3)},open(out+"/timing.json","w"),ensure_ascii=False,indent=0)
print("dur",len(y)/SR, "words",len(words))
