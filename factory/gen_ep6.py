import json, math, wave, numpy as np
T=json.load(open('timing_ep6.json')); ev=T['events']; FPS=30; DUR=T['total']
sfx={s['name']:s['t'] for s in T['sfx']}
tL={}
for e in ev:
    a,b=tL.get(e['line'],(1e9,0)); tL[e['line']]=(min(a,e['start']),max(b,e['end']))
w=wave.open('voice_ep6.wav'); sr=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(float)
n=int(DUR*FPS)+2; env=np.array([np.sqrt((x[int(i/FPS*sr):int((i+1)/FPS*sr)]**2).mean()) if int(i/FPS*sr)<len(x) else 0 for i in range(n)])
env=np.clip(env/(np.percentile(env,95)+1e-9),0,1); env=np.convolve(env,[.25,.5,.25],'same')
PI=math.pi
TPW=sfx['power']; TST=sfx['stinger']
TLY=tL[3][0]                 # ring red -> yellow when the voice says "My name is Lily"
TW0=tL[6][1]+0.1; TW1=TW0+0.95   # Jack walks to Nova after "Switch me off"
cad=8.5; per=PI/cad; steps=[]; t=TW0+0.15
while t<TW1-0.1: steps.append(dict(t=round(t,3),g=1)); t+=per
T['steps']=steps; T['Te']=TW0; json.dump(T,open('timing_ep6.json','w'),indent=1)
# ---- declared state changes: (time, what, cause, cause_time)
CH=[(TLY,'Nova ring red -> yellow; voice changes from Nova to Lily','Nova line: My name is Lily',tL[3][0]),
    (TW0,'Jack walks from the box to Nova (note stays in left hand, phone+flashlight in right)','Lily: Please. Switch me off.',tL[6][1]),
    (TPW,'POWER CUT: ceiling lamp + hallway lamps OFF, Nova ring OFF (Lily cut off mid-word)','sfx power-down; Lily: He is right behind-',tL[10][1]),
    (TPW,'Mr. Grey appears in the doorway (white eyes) in the sudden dark','lights cut (sfx power-down); Jack: Mr. Grey? / Lily: right behind-',tL[10][1]),
    (TPW+0.35,'Jack turns toward Grey','Grey appears in dark + power sfx',TPW),
    (TST,'Stinger on Grey: She talks too much.','Grey line end',tL[11][1])]
for t_,what,cause,ct in CH: assert abs(t_-ct)<=1.0,(what,t_,ct)
json.dump([dict(t=round(t_,3),what=a_,cause=c_) for t_,a_,c_,_ in CH],open('changes_ep6.json','w'),indent=1)
Y_NOVA0=1.13; Y_NOVA1=1.37; Y_GREY=3.6
jack=[{'t':0,'x':-0.75,'z':8.7,'yaw':Y_NOVA0,'hy':0,'hp':0.05,'look':0,'phoneAmt':0,'expr':'wide','walkamp':0,'armOutL':1},
 {'t':tL[4][0],'expr':'worried'},
 {'t':TW0,'x':-0.75,'z':8.7,'walkamp':0},{'t':TW0+0.1,'walkamp':0.7},{'t':TW1-0.15,'walkamp':0.7},{'t':TW1,'x':0.25,'z':9.55,'walkamp':0},
 {'t':TW0,'yaw':Y_NOVA0},{'t':TW1,'yaw':Y_NOVA1},
 {'t':tL[9][0],'expr':'wide'},
 {'t':TPW+0.35,'yaw':Y_NOVA1},{'t':TPW+1.15,'yaw':Y_GREY}]
jack.sort(key=lambda k:k['t'])
cams=[]
def cam(t0,t1,p0,l0,f0,p1,l1,f1): cams.append({'t0':round(t0,3),'t1':round(t1,3),'from':dict(pos=p0,look=l0,fov=f0),'to':dict(pos=p1,look=l1,fov=f1)})
R=lambda o: dict(rel='jack',off=o)
NOTE_L=[-0.285,1.12,0.72]
def NOTE(a,b): cam(a,b,R([-0.2,1.3,1.9]),R(NOTE_L),38,R([-0.22,1.3,1.7]),R(NOTE_L),34)
def NOVA(a,b): cam(a,b,[1.0,0.95,9.5],[2.0,0.97,10.0],38,[1.35,0.95,9.65],[2.0,0.95,10.0],32)
def FACE(a,b): cam(a,b,R([0.5,1.6,1.7]),R([0,1.55,0]),40,R([0.45,1.6,1.4]),R([0,1.55,0]),34)
NOTE(0,tL[0][1]+0.2); NOVA(tL[0][1]+0.2,tL[1][1]+0.3); FACE(tL[1][1]+0.3,tL[2][1]+0.2); NOVA(tL[2][1]+0.2,tL[4][0]-0.1)
FACE(tL[4][0]-0.1,tL[5][0]-0.1); NOVA(tL[5][0]-0.1,TW0)
cam(TW0,TW1+0.3,[1.6,1.7,11.4],[0.0,1.0,9.1],50,[1.4,1.7,11.0],[0.0,1.0,9.1],46)
FACE(TW1+0.3,tL[8][0]-0.1); NOVA(tL[8][0]-0.1,tL[9][0]-0.1); FACE(tL[9][0]-0.1,tL[10][0]-0.1); NOVA(tL[10][0]-0.1,TPW)
cam(TPW,tL[11][0]-0.1,[1.5,1.9,11.6],[0.12,1.45,7.9],56,[1.4,1.9,11.2],[0.12,1.5,7.9],48)
cam(tL[11][0]-0.1,DUR+1,[1.5,1.45,10.7],[0.15,1.7,7.9],44,[1.4,1.5,10.4],[0.15,1.75,7.9],32)
ring=[{'t':0,'level':0.5,'color':'#ff3838','flicker':0},{'t':TLY-0.01,'level':0.5},{'t':TLY,'level':0.5,'color':'#ffc83c'},{'t':TPW-0.01,'level':0.5},{'t':TPW,'level':0.0}]
hall=[{'t':0,'v':1.0,'flicker':0},{'t':TPW-0.03,'v':1.0},{'t':TPW,'v':0.03}]
ceil=[{'t':0,'v':1},{'t':TPW,'v':0}]
grey=dict(**{'from':TPW,'until':1e9},x=0.15,z=7.9,yaw=0)
json.dump(dict(fps=FPS,dur=DUR,title='ECHO • PART 6',next='PART 7 →',events=ev,env=env.tolist(),jack=dict(keys=jack,linXZ=True,cadence=cad),grey=grey,cam=cams,ring=ring,hall=hall,ceil=ceil,buzz=[],lily=dict(open=-5,grab=-4,flip=-3),fadeOut=DUR-3.2),open('ep6.json','w'))
print(DUR,len(steps),TLY,TW0,TPW,TST)
