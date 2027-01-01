import json, re, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
SR=24000
k=Kokoro('/home/claude/tts/kokoro-v1.0.int8.onnx','/home/claude/tts/voices-v1.0.bin')
LINES=[
("GREY","Give her to me, Jack.",1.2,[]),
("JACK","No.",0.5,[]),
("JACK","Lily? Are you still there?",1.3,[]),
("JACK","There's a battery?",0.6,[("lid",-1.0),("ringon",0.0)]),
("LILY","It's his leash, Jack.",0.5,[]),
("LILY","Pull it out. Please.",0.5,[]),
("JACK","If I pull it, you're gone.",0.5,[]),
("LILY","I'm already gone, Jack.",0.4,[]),
("GREY","Jack, don't-",2.3,[("pull",-0.05),("slam",1.15)]),
("JACK","Who closed it?",2.4,[("knock1",0.7),("knock2",1.25),("knock3",1.8)]),
("UNKJ","Jack. Let me in.",1.0,[("stinger",0.1)]),
]
VOICE={"JACK":("am_michael",1.0),"NOVA":("af_nicole",0.9),"GREY":("am_adam",0.82),"NOVAJ":("am_michael",0.95),"LILY":("af_sarah",0.9),"UNKJ":("am_michael",0.95)}
def echo(x,delay=0.17,g=0.26):
    d=int(delay*SR); y=np.concatenate([x,np.zeros(d*2)]); y[d:d+len(x)]+=x*g; y[2*d:2*d+len(x)]+=x*g*0.5; return y
t=0.5; track=np.zeros(int(SR*90),dtype=np.float32); events=[]; sfx=[]
for li,(spk,text,pause,fx) in enumerate(LINES):
    v,sp=VOICE[spk]; sents=re.split(r'(?<!Mr\.)(?<=[A-Za-z][.?!])\s+',text); ls=t
    for si,st in enumerate(sents):
        s,_=k.create(st,voice=v,speed=sp,lang='en-us'); s=s.astype(np.float32)
        if spk in("NOVA","NOVAJ","LILY","UNKJ"): s=echo(s).astype(np.float32)
        a=int(t*SR); track[a:a+len(s)]+=s; dur=len(s)/SR
        ed=t+(dur if spk not in("NOVA","NOVAJ","LILY","UNKJ") else dur-0.35)
        events.append(dict(line=li,spk=('NOVA' if spk=='LILY' else ('UNK' if spk=='UNKJ' else spk)),text=st,start=t,end=ed))
        t+=dur+(0.12 if si<len(sents)-1 else 0)-(0.3 if spk in("NOVA","NOVAJ","LILY","UNKJ") else 0)
    le=t
    for n,off in fx: sfx.append(dict(name=n,t=le+off))
    t=le+pause
total=t+3.6; track=track[:int(total*SR)]; track/=max(1e-6,np.abs(track).max())/0.9
sf.write('voice_ep7.wav',track,SR); json.dump(dict(events=events,sfx=sfx,total=total),open('timing_ep7.json','w'),indent=1)
for e in events: print(f"L{e['line']} {e['start']:.2f}-{e['end']:.2f} {e['spk']}: {e['text']}")
print(sfx,total)
