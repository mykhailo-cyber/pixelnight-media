import json, math, wave, numpy as np
T=json.load(open('timing_ep4.json')); ev=T['events']; FPS=30; DUR=T['total']
tL={}
for e in ev:
    a,b=tL.get(e['line'],(1e9,0)); tL[e['line']]=(min(a,e['start']),max(b,e['end']))
w=wave.open('voice_ep4.wav'); sr=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(float)
n=int(DUR*FPS)+2; env=np.array([np.sqrt((x[int(i/FPS*sr):int((i+1)/FPS*sr)]**2).mean()) if int(i/FPS*sr)<len(x) else 0 for i in range(n)])
env=np.clip(env/(np.percentile(env,95)+1e-9),0,1); env=np.convolve(env,[.25,.5,.25],'same')
PI=math.pi
Ta=tL[0][1]+0.3; Tr=tL[2][0]+0.1; Te=tL[4][1]+0.1; T5=tL[5][0]; T6=tL[6][0]
jack=[{'t':0,'x':0.25,'z':9.55,'yaw':-5.13,'hy':0,'hp':0,'look':0,'phoneAmt':0,'expr':'worried','walkamp':0},
 {'t':tL[0][0],'yaw':-5.13},{'t':tL[0][1]-0.2,'yaw':-PI},
 {'t':Ta,'x':0.25,'z':9.55,'walkamp':0},{'t':Ta+0.3,'walkamp':0.7},{'t':Ta+1.2,'walkamp':0.7},{'t':Ta+1.6,'walkamp':0},
 {'t':Ta+1.5,'x':0.0,'z':8.0},{'t':Tr,'x':0.0,'z':8.0},
 {'t':Tr+0.4,'walkamp':0},{'t':Tr+0.8,'walkamp':1.1},{'t':Te-0.3,'walkamp':1.1},{'t':Te+0.4,'walkamp':0},
 {'t':Te,'x':0.0,'z':-14.0},{'t':tL[4][0],'expr':'wide'},
 {'t':T5,'yaw':-PI},{'t':T5+1.0,'yaw':0.0},{'t':T5+1.0,'hy':0}]
# footsteps (contact every half-cadence)
steps=[]
cad=8.5; per=PI/cad
t=Ta+0.4
while t<DUR:
    amp=0
    if Ta+0.3<=t<=Ta+1.5: amp=1
    if Tr+0.8<=t<=Te-0.2: amp=2
    if amp: steps.append(dict(t=round(t,3),g=amp))
    t+=per if amp==2 else per*1.15
T['steps']=steps; T['Te']=Te; json.dump(T,open('timing_ep4.json','w'),indent=1)
cams=[]
def cam(t0,t1,p0,l0,f0,p1,l1,f1): cams.append({'t0':t0,'t1':t1,'from':dict(pos=p0,look=l0,fov=f0),'to':dict(pos=p1,look=l1,fov=f1)})
R=lambda o: dict(rel='jack',off=o)
cam(0,tL[1][0]-0.2,[1.5,1.8,11.6],[0.2,1.4,8.6],56,[1.4,1.8,11.2],[0.2,1.4,8.6],50)
cam(tL[1][0]-0.2,tL[1][1]+0.4,[1.0,0.95,9.5],[2.0,0.97,10.0],38,[1.35,0.95,9.65],[2.0,0.95,10.0],32)
cam(tL[1][1]+0.4,tL[3][0],R([0.0,1.75,-2.4]),R([0,1.45,1.8]),52,R([0.0,1.75,-2.4]),R([0,1.45,1.8]),52)
cam(tL[3][0],Te,R([0.35,1.55,3.0]),R([0,1.35,0]),46,R([0.35,1.55,3.0]),R([0,1.35,0]),46)
cam(Te,T5+0.7,[0.3,1.6,-16.6],[0.25,1.5,-13.6],40,[0.3,1.6,-16.4],[0.25,1.5,-13.6],36)
cam(T5+0.7,DUR+1,[0.7,1.7,-16.2],[0,1.15,-8.5],50,[0.45,1.45,-15.0],[0,1.15,-8.5],38)
ring=[{'t':0,'level':0.5,'color':'#46aaff','flicker':0},{'t':T6-0.01,'level':0.5},{'t':T6,'level':0.5,'color':'#ff3838'}]
hall=[{'t':0,'v':1.0,'flicker':0}]; ceil=[{'t':0,'v':1}]
CH=[(Te,'Hallway loops: apartment doorway appears behind Jack (hidden by camera cut; story beat)','Jack: The door behind me (cut + line)',T5),
    (T6,'Nova ring turns red','Nova: Welcome back (stinger)',T6)]
json.dump([dict(t=t,what=a,cause=c) for t,a,c,_ in CH],open('changes_ep4.json','w'),indent=1)
json.dump(dict(fps=FPS,dur=DUR,title='ECHO • PART 4',next='PART 5 →',events=ev,env=env.tolist(),jack=dict(keys=jack,linXZ=True,cadence=cad),grey=None,cam=cams,ring=ring,hall=hall,ceil=ceil,buzz=[],reveal=Te,fadeOut=DUR-3.2),open('ep4.json','w'))
print(DUR,Te,len(steps))
