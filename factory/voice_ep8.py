import json, re, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
SR=24000
k=Kokoro('/home/claude/tts/kokoro-v1.0.int8.onnx','/home/claude/tts/voices-v1.0.bin')
# (speaker, text, pause_after, [(sfx, offset_from_line_end)])
LINES=[
("UNKJ","Jack. It's freezing out here.",0.9,[("knock1",0.45)]),
("JACK","I'm not opening that.",0.5,[]),
("JACK","Stay here, Lily.",0.3,[("cellput",-0.85)]),
("JACK","Then the window.",1.7,[("tap1",1.0),("tap2",1.5)]),
("JACK","It's not glass.",0.6,[]),
("JACK","It's paper.",1.2,[("rip",0.35)]),
("JACK","A picture. The whole city.",1.9,[("fknock1",0.4),("fknock2",0.9),("fknock3",1.4)]),
("JACK","Something's under the floor.",1.3,[("lift",0.4)]),
("UNKJ","Jack. Don't let me in.",0.3,[("stinger",0.1)]),
]
VOICE={"JACK":("am_michael",1.0),"UNKJ":("am_michael",0.95)}
def echo(x,delay=0.17,g=0.26):
    d=int(delay*SR); y=np.concatenate([x,np.zeros(d*2)]); y[d:d+len(x)]+=x*g; y[2*d:2*d+len(x)]+=x*g*0.5; return y
def muffle(x,n):
    return np.convolve(x,np.ones(n)/n,mode='same')
t=0.5; track=np.zeros(int(SR*90),dtype=np.float32); events=[]; sfx=[]
for li,(spk,text,pause,fx) in enumerate(LINES):
    v,sp=VOICE[spk]; sents=re.split(r'(?<!Mr\.)(?<=[A-Za-z][.?!])\s+',text); ls=t
    for si,st in enumerate(sents):
        s,_=k.create(st,voice=v,speed=sp,lang='en-us'); s=s.astype(np.float32)
        if spk=="UNKJ":
            s=muffle(s,5 if li==0 else 3); s=echo(s).astype(np.float32)   # behind the door / from below
        a=int(t*SR); track[a:a+len(s)]+=s; dur=len(s)/SR
        ed=t+(dur if spk!="UNKJ" else dur-0.35)
        events.append(dict(line=li,spk=('UNK' if spk=='UNKJ' else spk),text=st,start=t,end=ed))
        t+=dur+(0.12 if si<len(sents)-1 else 0)-(0.3 if spk=="UNKJ" else 0)
    le=t
    for n,off in fx: sfx.append(dict(name=n,t=le+off))
    t=le+pause
total=t+3.6; track=track[:int(total*SR)]; track/=max(1e-6,np.abs(track).max())/0.9
sf.write('voice_ep8.wav',track,SR); json.dump(dict(events=events,sfx=sfx,total=total),open('timing_ep8.json','w'),indent=1)
for e in events: print(f"L{e['line']} {e['start']:.2f}-{e['end']:.2f} {e['spk']}: {e['text']}")
print(sfx,total)
