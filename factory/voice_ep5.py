import json, re, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
SR=24000
k=Kokoro('/home/claude/tts/kokoro-v1.0.int8.onnx','/home/claude/tts/voices-v1.0.bin')
LINES=[
("JACK","How am I back in the room?",0.5,[]),
("NOVA","The hallway only goes one way, Jack.",0.5,[]),
("JACK","Why is your ring still red?",0.4,[]),
("NOVA","Look at the box by the door.",0.6,[]),
("JACK","Lily. It says Lily.",0.5,[]),
("NOVA","Open it.",0.4,[("rip",0.2)]),
("JACK","Tapes. So many tapes.",0.5,[]),
("JACK","And a note.",0.9,[("paper",-0.1)]),
("JACK","Nova is me. Or not me?",0.7,[]),
("JACK","Nova... what is this?",0.5,[]),
("NOVA","Turn it over.",0.9,[]),
("JACK","Don't let her talk to you.",0.5,[]),
("JACK","Who is she?",0.8,[]),
("NOVA","Jack. Look at me.",1.6,[("stinger",0.1)]),
]
VOICE={"JACK":("am_michael",1.0),"NOVA":("af_nicole",0.9),"GREY":("am_adam",0.82),"NOVAJ":("am_michael",0.95)}
def echo(x,delay=0.17,g=0.26):
    d=int(delay*SR); y=np.concatenate([x,np.zeros(d*2)]); y[d:d+len(x)]+=x*g; y[2*d:2*d+len(x)]+=x*g*0.5; return y
t=0.5; track=np.zeros(int(SR*90),dtype=np.float32); events=[]; sfx=[]
for li,(spk,text,pause,fx) in enumerate(LINES):
    v,sp=VOICE[spk]; sents=re.split(r'(?<!Mr\.)(?<=[A-Za-z][.?!])\s+',text); ls=t
    for si,st in enumerate(sents):
        s,_=k.create(st,voice=v,speed=sp,lang='en-us'); s=s.astype(np.float32)
        if spk in("NOVA","NOVAJ"): s=echo(s).astype(np.float32)
        a=int(t*SR); track[a:a+len(s)]+=s; dur=len(s)/SR
        ed=t+(dur if spk not in("NOVA","NOVAJ") else dur-0.35)
        events.append(dict(line=li,spk=spk,text=st,start=t,end=ed))
        t+=dur+(0.12 if si<len(sents)-1 else 0)-(0.3 if spk in("NOVA","NOVAJ") else 0)
    le=t
    for n,off in fx: sfx.append(dict(name=n,t=le+off))
    t=le+pause
total=t+3.6; track=track[:int(total*SR)]; track/=max(1e-6,np.abs(track).max())/0.9
sf.write('voice_ep5.wav',track,SR); json.dump(dict(events=events,sfx=sfx,total=total),open('timing_ep5.json','w'),indent=1)
for e in events: print(f"L{e['line']} {e['start']:.2f}-{e['end']:.2f} {e['spk']}: {e['text']}")
print(sfx,total)
