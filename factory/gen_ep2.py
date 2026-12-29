import json, math, wave, numpy as np
src='/home/claude/pixelnight/'
T=json.load(open(src+'timing_ep2.json')); ev=T['events']; sfx={}
for s in T['sfx']: sfx.setdefault(s['name'],[]).append(s['t'])
DUR=T['total']; FPS=30
# per-line start/end
lines={}
for e in ev: l=e['line']; a,b=lines.get(l,(1e9,0)); lines[l]=(min(a,e['start']),max(b,e['end']))
tL=lines
w=wave.open(src+'voice_ep2.wav'); sr=w.getframerate(); ch=w.getnchannels()
x=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(float)
if ch>1: x=x.reshape(-1,ch).mean(1)
n=int(DUR*FPS)+2; env=[]
for i in range(n):
    a=int(i/FPS*sr); b=int((i+1)/FPS*sr); seg=x[a:b]
    env.append(float(np.sqrt((seg**2).mean())) if len(seg) else 0.0)
env=np.array(env); env=np.clip(env/(np.percentile(env,95)+1e-9),0,1); env=np.convolve(env,[.25,.5,.25],'same')
T_BOOT=sfx['reboot'][0]; T_CREAK=sfx['creak'][0]; R1,R2=sfx['ring']
JX,JZ=0.25,9.55
def kf(pts):
    return pts
jack=[{'t':0,'x':JX,'z':JZ,'yaw':1.15,'hy':0.12,'hp':0,'look':1,'phone':True,'expr':'neutral'},
 {'t':R1+0.1,'yaw':1.15,'hy':0.12},{'t':R1+1.5,'yaw':-2.1,'hy':0,'look':0},{'t':T_CREAK-0.2,'yaw':-2.1},{'t':T_CREAK+1.3,'yaw':-3.02},
 {'t':tL[1][0],'expr':'worried'},{'t':tL[8][0]-0.6,'expr':'wide'}]
def jf(a,b,u=0.0,d0=2.5,d1=2.2,f0=46,f1=42):
    pass
cams=[]
def jfront(t0,t1):
    cams.append(dict(t0=t0,t1=t1,from_=dict(pos=dict(rel='jack',off=[-2.5*math.sin(0.5),1.76,2.5*math.cos(0.5)]),look=dict(rel='jack',off=[0,1.46,0]),fov=46),
      to=dict(pos=dict(rel='jack',off=[-2.2*math.sin(0.4),1.76,2.2*math.cos(0.4)]),look=dict(rel='jack',off=[0,1.46,0]),fov=42)))
def nclose(t0,t1,tilt=0.0):
    cams.append(dict(t0=t0,t1=t1,from_=dict(pos=[0.55,0.95+tilt,9.45],look=[2.0,0.97,10.0],fov=38),to=dict(pos=[1.1,0.95+tilt,9.6],look=[2.0,0.95,10.0],fov=34)))
def ots(t0,t1):
    cams.append(dict(t0=t0,t1=t1,from_=dict(pos=[1.5,1.8,11.3],look=[-2.0,0.72,8.2],fov=62),to=dict(pos=[1.3,1.8,11.0],look=[-2.0,0.72,8.2],fov=56)))
def door(t0,t1):
    cams.append(dict(t0=t0,t1=t1,from_=dict(pos=[1.5,1.9,11.6],look=[0.12,1.45,7.8],fov=56),to=dict(pos=[1.35,1.9,11.1],look=[0.12,1.5,7.8],fov=46)))
jfront(0,tL[1][1]+.2); nclose(tL[1][1]+.2,tL[2][1]+.3); jfront(tL[2][1]+.3,tL[3][1]+.3); nclose(tL[3][1]+.3,tL[4][1]+.3,0.02)
jfront(tL[4][1]+.3,tL[5][1]+.3); nclose(tL[5][1]+.3,tL[6][1]+.3,-0.02); jfront(tL[6][1]+.3,R1-.1)
ots(R1-.1,tL[9][0]-.3); nclose(tL[9][0]-.3,T_CREAK-.2); door(T_CREAK-.2,DUR+1)
for c in cams: c['from']=c.pop('from_')
ring=[{'t':0,'level':0,'color':'#46aaff','flicker':0},{'t':T_BOOT,'level':0,'flicker':1},{'t':T_BOOT+1.0,'level':0.6,'flicker':0,'color':'#ffc846'},
 {'t':tL[6][0],'level':0.5,'color':'#ff3838'},{'t':tL[9][1],'level':0.5},{'t':tL[9][1]+1.1,'level':0.12}]
hall=[{'t':0,'v':0.12,'flicker':0},{'t':T_CREAK,'v':0.12},{'t':T_CREAK+0.4,'v':0.9,'flicker':1}]
out=dict(fps=FPS,dur=DUR,title='ECHO • PART 2',next='PART 3 →',events=ev,env=env.tolist(),
 jack=dict(keys=jack),grey=dict(**{'from':T_CREAK,'x':0.15,'z':7.9,'yaw':0.0}),cam=cams,ring=ring,hall=hall,buzz=[[R1,R1+1.15],[R2,R2+1.15]],fadeOut=DUR-3.2)
json.dump(out,open('ep2.json','w'))
print(DUR,len(cams),tL)
