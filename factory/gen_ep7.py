import json, math, wave, numpy as np
T=json.load(open('timing_ep7.json')); ev=T['events']; FPS=30; DUR=T['total']
sfx={s['name']:s['t'] for s in T['sfx']}
tL={}
for e in ev:
    a,b=tL.get(e['line'],(1e9,0)); tL[e['line']]=(min(a,e['start']),max(b,e['end']))
w=wave.open('voice_ep7.wav'); sr=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(float) if w.getsampwidth()==2 else None
if x is None:
    import soundfile as sf; x,sr=sf.read('voice_ep7.wav'); x=x*32767.0
n=int(DUR*FPS)+2; env=np.array([np.sqrt((x[int(i/FPS*sr):int((i+1)/FPS*sr)]**2).mean()) if int(i/FPS*sr)<len(x) else 0 for i in range(n)])
env=np.clip(env/(np.percentile(env,95)+1e-9),0,1); env=np.convolve(env,[.25,.5,.25],'same')
PI=math.pi
TLID=sfx['lid']; TRING=sfx['ringon']; TPULL=sfx['pull']; TSLAM=sfx['slam']; TST=sfx['stinger']
TW0=tL[1][1]-0.35; TW1=TW0+0.95          # Jack turns away from Grey and walks to the desk after "No."
TPUT=tL[2][0]+0.7                         # note laid on desk while he says "Lily?"
# Jack footsteps
cad=8.5; per=PI/cad; steps=[]; t=TW0+0.15
while t<TW1-0.1: steps.append(dict(t=round(t,3),g=1)); t+=per
# Grey footsteps (slow creep, then lunge)
G_KEYS=[(0,0.15,7.9,0),(tL[0][1]+0.05,0.15,7.9,0),(6.0,0.38,8.55,.42),(12.0,0.62,9.0,.42),(tL[7][1],0.66,9.05,.42),(TPULL,1.0,9.55,.8),(TPULL+0.05,1.0,9.55,0)]
gsteps=[]
for (ta,xa,za,aa),(tb,xb,zb,ab) in zip(G_KEYS,G_KEYS[1:]):
    if aa>0 and tb-ta>0.3:
        tt=ta+0.35
        while tt<tb-0.2: gsteps.append(dict(t=round(tt,3))); tt+=(0.5 if ab>=.8 else 0.85)
T['steps']=steps; T['gsteps']=gsteps; T['Te']=TW0; T['Tput']=TPUT; json.dump(T,open('timing_ep7.json','w'),indent=1)
# ---- declared state changes: (time, what, cause, cause_time)
TDOOR0=TSLAM-0.22
CH=[(TW0,'Jack turns away from Grey and walks to the desk (phone+flashlight in right hand)','Jack: No.',tL[1][1]),
    (tL[0][1]+0.05,'Grey starts creeping forward from the doorway (eyes already lit since ep6)','Grey: Give her to me, Jack. (line end)',tL[0][1]),
    (TPUT,'Note leaves Jack\'s left hand, laid flat on the desk (frees the hand for the speaker)','Jack reaches the desk; Jack: Lily? Are you still there?',tL[2][0]),
    (TLID,'Nova lid hinges open, battery cell + green LED appear (cell LED is the only new light)','Jack: There is a battery? (Jack opens the lid)',tL[3][0]),
    (TRING,'Nova ring ON, dim yellow (runs on the battery; ring was dead since ep6 power cut)','battery cell LED visible in frame; Jack line end',tL[3][1]),
    (tL[8][0],'Grey lunges toward Jack, left arm reaching','Grey: Jack, don\'t-',tL[8][0]),
    (TPULL,'Jack pulls the battery cell: Nova ring OFF, cell LED OFF (cell now in Jack\'s left hand)','Grey lunges: Jack, don\'t- (line end); Lily: Pull it out',tL[8][1]),
    (TPULL+0.05,'Grey\'s eyes go dark, he freezes mid-lunge, head drops (loses power)','cell pulled out (sfx pull)',TPULL),
    (TDOOR0,'Apartment door swings shut and slams (door leaf 1.65 rad -> 0)','Grey goes fully limp, head dropped (just after the pull); sfx slam',TPULL+0.6),
    (TSLAM+0.0,'sfx slam','door closes',TDOOR0),
    (sfx['knock1'],'Three knocks from the hallway side of the closed door','Jack: Who closed it? (line end)',tL[9][1]),
    (tL[10][0],'Unseen voice behind the door (Jack\'s own voice): Jack. Let me in.','knocks on the door',sfx['knock3']),
    (TST,'Stinger','voice line end',tL[10][1])]
for t_,what,cause,ct in CH: assert abs(t_-ct)<=1.0,(what,t_,ct)
json.dump([dict(t=round(t_,3),what=a_,cause=c_) for t_,a_,c_,_ in CH],open('changes_ep7.json','w'),indent=1)
# ---- Jack
Y_GREY=3.6; Y_DESK=1.5; Y_AFTER=3.75
JX1,JZ1=1.42,9.62
jack=[{'t':0,'x':0.25,'z':9.55,'yaw':Y_GREY,'hy':0,'hp':0.05,'look':0,'phoneAmt':0,'expr':'wide','walkamp':0,'armOutL':1},
 {'t':tL[2][0],'expr':'worried'},
 {'t':TW0,'x':0.25,'z':9.55,'walkamp':0},{'t':TW0+0.1,'walkamp':0.7},{'t':TW1-0.15,'walkamp':0.7},{'t':TW1,'x':JX1,'z':JZ1,'walkamp':0},
 {'t':TW0,'yaw':Y_GREY},{'t':TW1-0.1,'yaw':Y_DESK},
 # left arm: note hand raised -> lowers when note is put -> reaches for the lid -> pulls back with the cell
 {'t':TPUT-0.3,'armOutL':1},{'t':TPUT+0.25,'armOutL':0.35},{'t':TLID-0.7,'armOutL':0.35},{'t':TLID-0.15,'armOutL':1.0},
 {'t':TPULL-0.1,'armOutL':1.0},{'t':TPULL+0.4,'armOutL':0.6},
 {'t':tL[3][0],'hp':0.3},{'t':TPULL,'hp':0.3},{'t':TPULL+0.5,'hp':0.0},
 {'t':tL[8][0],'expr':'wide'},{'t':tL[9][0],'expr':'worried'},{'t':tL[10][0],'expr':'wide'},
 {'t':TPULL+0.15,'yaw':Y_DESK},{'t':TPULL+0.65,'yaw':4.54},{'t':TSLAM-0.1,'yaw':4.54},{'t':TSLAM+0.4,'yaw':Y_AFTER}]
jack.sort(key=lambda k:k['t'])
# ---- Grey
gk=[]
for (ta,xa,za,aa) in G_KEYS:
    gk.append({'t':ta,'x':xa,'z':za,'walkamp':aa,'armOutL':1.0 if ta>=tL[8][0] else 0.0,'hp':0.0})
gk.append({'t':TPULL+0.6,'hp':0.42}); gk.append({'t':TPULL+0.05,'hp':0.0}); gk.append({'t':0,'yaw':0.0}); gk.append({'t':6.0,'yaw':0.4}); gk.append({'t':tL[7][1],'yaw':0.6}); gk.append({'t':TPULL,'yaw':1.05})
gk.sort(key=lambda k:k['t'])
grey=dict(**{'from':0,'until':1e9},keys=gk,linXZ=True)
# ---- cameras
cams=[]
def cam(t0,t1,p0,l0,f0,p1,l1,f1): cams.append({'t0':round(t0,3),'t1':round(t1,3),'from':dict(pos=p0,look=l0,fov=f0),'to':dict(pos=p1,look=l1,fov=f1)})
R=lambda o: dict(rel='jack',off=o)
def GREYCU(a,b): cam(a,b,[0.95,1.6,9.6],[0.15,1.7,7.9],38,[0.85,1.6,9.3],[0.15,1.75,7.9],33)
def FACE(a,b): cam(a,b,R([0.5,1.6,1.7]),R([0,1.55,0]),40,R([0.45,1.6,1.4]),R([0,1.55,0]),34)
def FACE2(a,b): cam(a,b,[2.3,1.7,8.6],[1.5,1.72,9.65],36,[2.25,1.7,8.65],[1.5,1.72,9.65],32)
def GREYFRZ(a,b): cam(a,b,[2.2,1.6,8.9],[1.0,1.75,9.55],40,[2.1,1.62,9.0],[1.0,1.75,9.55],34)
def FACE3(a,b): cam(a,b,[0.6,1.7,8.4],[1.5,1.72,9.65],38,[0.7,1.7,8.5],[1.5,1.72,9.65],32)
def WALK(a,b): cam(a,b,[-1.4,1.5,11.7],[0.9,1.15,9.6],54,[-1.2,1.5,11.5],[1.1,1.15,9.8],50)
def DESK(a,b): cam(a,b,[1.75,1.35,8.3],[1.7,1.1,9.9],55,[1.75,1.3,8.5],[1.75,1.1,9.9],48)
def NOVA(a,b): cam(a,b,[1.6,1.22,8.95],[2.0,1.0,10.0],30,[1.62,1.2,9.05],[2.0,1.02,10.0],26)
def NOVAW(a,b): cam(a,b,[1.6,1.25,8.7],[1.9,1.05,10.0],40,[1.65,1.22,8.85],[1.92,1.05,10.0],34)
def LUNGE(a,b): cam(a,b,[2.0,1.5,8.0],[1.0,1.25,9.5],50,[1.95,1.5,8.2],[1.05,1.25,9.5],45)
def HAND(a,b): cam(a,b,[2.35,1.4,9.1],[1.9,1.15,10.0],38,[2.3,1.35,9.2],[1.9,1.15,10.0],32)
def DOORW(a,b): cam(a,b,[-1.3,1.6,10.8],[0.0,1.3,7.6],44,[-1.2,1.55,10.6],[0.0,1.3,7.6],40)
def DOORCU(a,b): cam(a,b,[1.0,1.5,9.6],[0.0,1.3,7.5],42,[0.7,1.45,9.2],[0.0,1.32,7.5],34)
GREYCU(0,tL[0][1]+0.3)
FACE(tL[0][1]+0.3,TW0+0.15)
WALK(TW0+0.15,tL[2][1]+0.2)
DESK(tL[2][1]+0.2,tL[3][0]-0.05)
NOVA(tL[3][0]-0.05,tL[4][1]+0.3)
FACE2(tL[4][1]+0.3,tL[5][1]+0.1)
NOVA(tL[5][1]+0.1,tL[6][0]-0.1)
FACE2(tL[6][0]-0.1,tL[6][1]+0.2)
NOVAW(tL[6][1]+0.2,tL[7][1]+0.2)
LUNGE(tL[7][1]+0.2,TPULL-0.1)
HAND(TPULL-0.1,TPULL+0.6)
GREYFRZ(TPULL+0.6,TDOOR0-0.05)
DOORW(TDOOR0-0.05,tL[9][0]-0.1)
FACE3(tL[9][0]-0.1,sfx['knock1']-0.15)
DOORCU(sfx['knock1']-0.15,tL[10][1]-0.2)
FACE3(tL[10][1]-0.2,DUR+1)
e7ringK=0.5
ring=[{'t':0,'level':0.0,'color':'#ffc83c','flicker':0},{'t':TRING-0.02,'level':0.0},{'t':TRING,'level':0.14,'flicker':1},{'t':TRING+0.7,'level':0.16,'flicker':0},{'t':TPULL-0.01,'level':0.16},{'t':TPULL,'level':0.0}]
hall=[{'t':0,'v':0.03,'flicker':0}]
ceil=[{'t':0,'v':0}]
greyEye=[{'t':0,'v':1.0},{'t':TPULL+0.05,'v':1.0},{'t':TPULL+0.35,'v':0.0}]
cellLed=[{'t':0,'v':1.0},{'t':TPULL,'v':1.0},{'t':TPULL+0.2,'v':0.0}]
e7=dict(lid=TLID,pull=TPULL)
door=dict(t0=TDOOR0,dur=0.22,knocks=[sfx['knock1'],sfx['knock2'],sfx['knock3']])
json.dump(dict(fps=FPS,dur=DUR,title='ECHO • PART 7',next='PART 8 →',events=ev,env=env.tolist(),jack=dict(keys=jack,linXZ=True,cadence=cad),grey=grey,cam=cams,ring=ring,hall=hall,ceil=ceil,buzz=[],
  lily=dict(open=-5,grab=-4,flip=-3,put=TPUT,desk=[1.72,0.768,9.42]),e7=e7,door=door,ringK=e7ringK,greyEye=greyEye,cellLed=cellLed,fadeOut=DUR-3.2),open('ep7.json','w'))
print(DUR,len(steps),len(gsteps),TLID,TRING,TPUT,TPULL,TSLAM,TST)
