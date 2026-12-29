import json, math, wave, numpy as np, sys
T=json.load(open('timing_ep3.json')); ev=T['events']; FPS=30; DUR=T['total']
sfx={s['name']:s['t'] for s in T['sfx']}
tL={}
for e in ev:
    a,b=tL.get(e['line'],(1e9,0)); tL[e['line']]=(min(a,e['start']),max(b,e['end']))
# paper is pulled out while Grey says "Read it"
te=tL[2][1]; sfx['paper']=te-0.35
T['sfx']=[s for s in T['sfx'] if s['name']!='paper']+[dict(name='paper',t=sfx['paper'])]
json.dump(T,open('timing_ep3.json','w'),indent=1)
TL=sfx['lights']; TS=sfx['surge']
# env
w=wave.open('voice_ep3.wav'); sr=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(float)
n=int(DUR*FPS)+2; env=np.array([np.sqrt((x[int(i/FPS*sr):int((i+1)/FPS*sr)]**2).mean()) if int(i/FPS*sr)<len(x) else 0 for i in range(n)])
env=np.clip(env/(np.percentile(env,95)+1e-9),0,1); env=np.convolve(env,[.25,.5,.25],'same')
# ---- declared state changes: (time, what, cause, cause_time)
CH=[(te-0.7,'Grey pulls lease paper from coat','dialogue: Read it',te),
    (TS,'Nova ring flickers (power surge)','sfx surge',TS),
    (TL,'Room+hall lights ON, ring blue, Grey vanishes','sfx lights (breaker click)',TL),
    (TL+0.7,'Jack lowers phone (flashlight stays on, pointing down)','dialogue: He is gone',tL[8][0])]
for t,what,cause,ct in CH:
    assert abs(t-ct)<=1.0,(what,t,ct)
json.dump([dict(t=t,what=w,cause=c) for t,w,c,_ in CH],open('changes_ep3.json','w'),indent=1)
jack=[{'t':0,'x':0.25,'z':9.55,'yaw':-3.02,'hy':0,'hp':0,'look':0,'phoneAmt':1,'expr':'worried'},
 {'t':tL[3][0]-0.3,'hp':0.0},{'t':tL[3][0]+0.2,'hp':0.35},{'t':tL[4][0]-0.1,'hp':0.35},{'t':tL[4][0]+0.4,'hp':0.0},
 {'t':TL,'expr':'wide'},{'t':TL+0.7,'phoneAmt':1},{'t':TL+1.6,'phoneAmt':0.0},
 {'t':tL[8][0]+1.0,'yaw':-3.02},{'t':tL[8][0]+2.0,'yaw':-5.13,'expr':'neutral'}]
grey=dict(**{'from':0,'until':TL},x=0.15,z=7.9,yaw=0,keys=[
 {'t':0,'x':0.15,'z':7.9,'yaw':0,'walkamp':0,'armOut':0,'hy':0},{'t':0.9,'z':7.9,'walkamp':1},{'t':3.6,'walkamp':1},{'t':4.4,'walkamp':0},{'t':4.6,'z':8.55},
 {'t':te-0.7,'armOut':0},{'t':te+0.1,'armOut':1}])
# fix: z keys must be monotone smooth: walk from 0.9 to 4.4
grey['keys']=[{'t':0,'x':0.15,'z':7.9,'yaw':0,'walkamp':0,'armOut':0,'hy':0},{'t':0.9,'z':7.9,'walkamp':1},{'t':4.4,'z':8.55,'walkamp':0},{'t':te-0.7,'armOut':0},{'t':te+0.1,'armOut':1}]
cams=[]
def cam(t0,t1,p0,l0,f0,p1,l1,f1): cams.append({'t0':t0,'t1':t1,'from':dict(pos=p0,look=l0,fov=f0),'to':dict(pos=p1,look=l1,fov=f1)})
def A(t0,t1): cam(t0,t1,[1.5,1.9,11.6],[0.12,1.45,7.8],56,[1.35,1.9,11.1],[0.12,1.5,8.2],46)
def B(t0,t1): cam(t0,t1,[1.0,1.62,8.5],[0.25,1.58,9.55],40,[0.9,1.62,8.75],[0.25,1.58,9.55],36)
def C(t0,t1): cam(t0,t1,[1.5,1.45,10.7],[0.15,1.7,8.4],44,[1.4,1.5,10.4],[0.15,1.75,8.4],38)
def D(t0,t1): cam(t0,t1,[1.4,1.55,10.6],[0.4,1.45,8.8],42,[1.3,1.55,10.3],[0.45,1.45,8.8],38)
def N(t0,t1): cam(t0,t1,[1.0,0.95,9.5],[2.0,0.97,10.0],38,[1.35,0.95,9.65],[2.0,0.95,10.0],32)
A(0,tL[0][1]+.2); B(tL[0][1]+.2,tL[1][1]+.3); C(tL[1][1]+.3,tL[2][1]+.5); D(tL[2][1]+.5,tL[3][1]+.3); B(tL[3][1]+.3,tL[4][1]+.3)
C(tL[4][1]+.3,tL[6][1]+.4); N(tL[6][1]+.4,TL-0.6); A(TL-0.6,tL[8][0]-0.1); B(tL[8][0]-0.1,tL[8][1]+.3); N(tL[8][1]+.3,DUR+1)
ring=[{'t':0,'level':0.5,'color':'#ff3838','flicker':0},{'t':TS,'flicker':1},{'t':TL-0.02,'level':0.5},{'t':TL,'level':0.5,'color':'#46aaff','flicker':0}]
hall=[{'t':0,'v':0.03,'flicker':0},{'t':TL-0.03,'v':0.03},{'t':TL,'v':1.0}]
ceil=[{'t':0,'v':0},{'t':TL,'v':1}]
json.dump(dict(fps=FPS,dur=DUR,title='ECHO • PART 3',next='PART 4 →',events=ev,env=env.tolist(),jack=dict(keys=jack),grey=grey,cam=cams,ring=ring,hall=hall,ceil=ceil,buzz=[],fadeOut=DUR-3.2),open('ep3.json','w'))
print('ok',DUR,TS,TL,[ (round(c['t0'],1),round(c['t1'],1)) for c in cams])
