import json, math, wave, numpy as np
T=json.load(open('timing_ep5.json')); ev=T['events']; FPS=30; DUR=T['total']
sfx={s['name']:s['t'] for s in T['sfx']}
tL={}
for e in ev:
    a,b=tL.get(e['line'],(1e9,0)); tL[e['line']]=(min(a,e['start']),max(b,e['end']))
w=wave.open('voice_ep5.wav'); sr=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(float)
n=int(DUR*FPS)+2; env=np.array([np.sqrt((x[int(i/FPS*sr):int((i+1)/FPS*sr)]**2).mean()) if int(i/FPS*sr)<len(x) else 0 for i in range(n)])
env=np.clip(env/(np.percentile(env,95)+1e-9),0,1); env=np.convolve(env,[.25,.5,.25],'same')
PI=math.pi
TOPEN=sfx['rip']; TGRAB=sfx['paper']; TST=sfx['stinger']
TYEL=tL[10][0]; TFLIP=tL[10][1]-0.25; TW0=tL[3][1]+0.1; TW1=TW0+0.75; TTURN=tL[9][0]
# walking steps (cadence 8.5 -> half-cycle PI/8.5)
cad=8.5; per=PI/cad; steps=[]; t=TW0+0.15
while t<TW1-0.1: steps.append(dict(t=round(t,3),g=1)); t+=per
T['steps']=steps; T['Te']=8.0; json.dump(T,open('timing_ep5.json','w'),indent=1)
# ---- declared state changes: (time, what, cause, cause_time)
CH=[(TW0,'Jack walks to the box by the door','Nova: Look at the box by the door',tL[3][1]),
    (TOPEN,'Box flaps open, cassettes + note become visible','sfx rip + Nova: Open it',tL[5][1]),
    (TGRAB,'Jack lifts note from box (left hand); phone+flashlight stay in right hand','Jack: And a note (+ paper sfx)',tL[7][1]),
    (tL[7][0]+0.1,'Jack turns toward Nova (reaching for the note)','Jack: And a note',tL[7][0]),
    (TYEL,'Nova ring red -> yellow (nervous)','Nova: Turn it over',tL[10][0]),
    (TFLIP,'Note flips to show the back','Nova: Turn it over (line end)',tL[10][1]),
    (TST,'Nova ring yellow -> red','stinger + Nova: Look at me',tL[13][1])]
for t_,what,cause,ct in CH: assert abs(t_-ct)<=1.0,(what,t_,ct)
json.dump([dict(t=round(t_,3),what=a_,cause=c_) for t_,a_,c_,_ in CH],open('changes_ep5.json','w'),indent=1)
Y_HALL=3.0; Y_NOVA=1.13; Y_BOX=-2.47
jack=[{'t':0,'x':0.3,'z':8.9,'yaw':Y_HALL,'hy':0,'hp':0,'look':0,'phoneAmt':0,'expr':'worried','walkamp':0},
 {'t':tL[1][0]-0.2,'yaw':Y_HALL},{'t':tL[1][0]+0.6,'yaw':Y_NOVA},
 {'t':tL[3][0]+0.3,'yaw':Y_NOVA},{'t':TW0+0.5,'yaw':Y_BOX},
 {'t':TW0,'x':0.3,'z':8.9,'walkamp':0},{'t':TW0+0.1,'walkamp':0.7},{'t':TW1-0.15,'walkamp':0.7},{'t':TW1,'x':-0.75,'z':8.7,'walkamp':0},
 {'t':tL[4][0]-0.3,'hp':0.0},{'t':tL[4][0]+0.2,'hp':0.5},{'t':tL[7][0]-0.2,'hp':0.5},{'t':TGRAB+0.4,'hp':0.05},
 {'t':TGRAB-0.5,'armOutL':0},{'t':TGRAB+0.1,'armOutL':1},
 {'t':tL[8][0],'expr':'worried'},{'t':tL[9][0],'expr':'wide'},{'t':tL[7][0]-0.1,'yaw':Y_BOX},{'t':tL[7][0]+0.7,'yaw':Y_NOVA}]
# yaw keys must be time-ordered
jack.sort(key=lambda k:k['t'])
cams=[]
def cam(t0,t1,p0,l0,f0,p1,l1,f1): cams.append({'t0':round(t0,3),'t1':round(t1,3),'from':dict(pos=p0,look=l0,fov=f0),'to':dict(pos=p1,look=l1,fov=f1)})
R=lambda o: dict(rel='jack',off=o)
b1=tL[1][0]-0.2; b2=tL[2][0]-0.2; b3=tL[3][0]-0.2; b4=tL[3][1]+0.6; b5=tL[5][0]-0.1; b6=TOPEN-0.2; b7=TGRAB
b8=tL[9][0]-0.1; b9=tL[10][0]-0.05; b10=TFLIP+0.15; b11=tL[12][0]-0.15; b12=tL[13][0]-0.1
cam(0,b1,[1.0,1.55,7.8],[0.3,1.4,8.9],52,[0.95,1.55,7.9],[0.3,1.4,8.9],46)
cam(b1,b2,[1.0,0.95,9.5],[2.0,0.97,10.0],38,[1.35,0.95,9.65],[2.0,0.95,10.0],32)
cam(b2,b3,R([0.55,1.6,1.7]),R([0,1.55,0]),42,R([0.5,1.6,1.4]),R([0,1.55,0]),36)
cam(b3,b4,[1.6,1.7,11.4],[-0.6,0.8,8.4],52,[1.3,1.6,11.0],[-0.8,0.7,8.3],46)
cam(b4,b5,[-1.55,0.85,9.1],[-1.3,0.2,8.2],38,[-1.45,0.65,8.9],[-1.3,0.2,8.2],32)
cam(b5,b6,[-1.5,0.9,8.9],[-1.3,0.3,8.0],40,[-1.4,0.85,8.7],[-1.3,0.3,8.0],36)
cam(b6,b7,[-1.3,0.95,8.8],[-1.3,0.34,8.0],46,[-1.3,0.85,8.65],[-1.3,0.34,8.0],40)
NOTE_L=[-0.285,1.12,0.72]
b7b=b7
cam(b7b,b8,R([-0.2,1.3,1.9]),R(NOTE_L),38,R([-0.22,1.3,1.7]),R(NOTE_L),34)
cam(b8,b9,R([0.5,1.6,1.7]),R([0,1.55,0]),40,R([0.45,1.6,1.4]),R([0,1.55,0]),34)
cam(b9,b10,[1.0,0.95,9.5],[2.0,0.97,10.0],38,[1.35,0.95,9.65],[2.0,0.95,10.0],32)
cam(b10,b11,R([-0.2,1.3,1.9]),R(NOTE_L),38,R([-0.22,1.3,1.7]),R(NOTE_L),34)
cam(b11,b12,R([0.5,1.6,1.7]),R([0,1.55,0]),40,R([0.45,1.6,1.4]),R([0,1.55,0]),34)
cam(b12,DUR+1,[1.0,0.95,9.5],[2.0,0.97,10.0],38,[1.6,1.0,9.9],[2.0,0.97,10.0],26)
ring=[{'t':0,'level':0.5,'color':'#ff3838','flicker':0},{'t':TYEL-0.01,'level':0.5},{'t':TYEL,'level':0.5,'color':'#ffc83c'},{'t':TST-0.01,'level':0.5},{'t':TST,'level':0.5,'color':'#ff3838'}]
hall=[{'t':0,'v':1.0,'flicker':0}]; ceil=[{'t':0,'v':1}]
json.dump(dict(fps=FPS,dur=DUR,title='ECHO • PART 5',next='PART 6 →',events=ev,env=env.tolist(),jack=dict(keys=jack,linXZ=True,cadence=cad),grey=None,cam=cams,ring=ring,hall=hall,ceil=ceil,buzz=[],lily=dict(open=TOPEN,grab=TGRAB,flip=TFLIP),fadeOut=DUR-3.2),open('ep5.json','w'))
print(DUR,len(steps),TOPEN,TGRAB,TFLIP,TST)
