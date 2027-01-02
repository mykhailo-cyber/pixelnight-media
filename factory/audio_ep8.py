import json, numpy as np, soundfile as sf
SR=24000
T=json.load(open('timing_ep8.json')); DUR=T['total']; SFX={s['name']:s['t'] for s in T['sfx']}; RINGS=[]
n=int(SR*DUR); t=np.arange(n)/SR; Te_=T['Te']; rng=np.random.default_rng(7)
# rain
noise=rng.normal(0,1,n)
rain=np.convolve(noise,np.ones(6)/6,mode='same')-np.convolve(noise,np.ones(200)/200,mode='same')
rain=rain/np.abs(rain).max()*0.07
# pad
def pad(f,g): return g*(np.sin(2*np.pi*f*t)+0.5*np.sin(2*np.pi*f*1.004*t)+0.25*np.sin(2*np.pi*f*2*t))
m=pad(55,0.5)+pad(82.4,0.3)+pad(98,0.22)+pad(130.8,0.1)
m*=(0.75+0.25*np.sin(2*np.pi*0.16*t)); m=m/np.abs(m).max()*0.17
# tension heartbeat from door open until power down
pulse=np.zeros(n)
t0=Te_; t1=DUR-1.5
for bt in np.arange(t0+1.0,t1,1.05):
    for off,amp in ((0,1.0),(0.26,0.6)):
        a=int((bt+off)*SR); L=int(0.25*SR)
        if a+L<n:
            e=np.exp(-np.arange(L)/(0.06*SR)); pulse[a:a+L]+=amp*np.sin(2*np.pi*46*np.arange(L)/SR)*e
pulse*=0.28*np.clip((t-t0)/12,0,1)
rain=rain*(1-np.clip((t-SFX['rip'])/0.25,0,1))
rng2=np.random.default_rng(11); nz=rng2.normal(0,1,n); low=np.convolve(nz,np.ones(40)/40,mode='same'); low=low/np.abs(low).max()
rain2=low*0.16*np.clip((t-SFX['lift'])/1.2,0,1)
mix=rain+rain2+m+pulse
def place(sig,at,g=1.0):
    a=int(at*SR); L=min(len(sig),n-a)
    if L>0: mix[a:a+L]+=sig[:L]*g
def sfx_ping(at):
    L=int(0.6*SR); x=np.arange(L)/SR
    s=np.sin(2*np.pi*880*x)*np.exp(-x*7)+0.6*np.sin(2*np.pi*1320*x)*np.exp(-x*9)
    place(s,at,0.25); place(s,at+0.22,0.2)
def sfx_keys(at):
    for k in range(7):
        L=int(0.12*SR); x=np.arange(L)/SR
        f=rng.uniform(2800,4600); s=np.sin(2*np.pi*f*x)*np.exp(-x*38)*rng.uniform(.5,1)
        place(s,at+k*rng.uniform(0.03,0.09),0.16)
def sfx_click(at):
    L=int(0.08*SR); x=np.arange(L)/SR; s=rng.normal(0,1,L)*np.exp(-x*90)+np.sin(2*np.pi*180*x)*np.exp(-x*40)
    place(s,at,0.4)
def sfx_creak(at):
    L=int(1.5*SR); x=np.arange(L)/SR
    f=140+90*np.sin(2*np.pi*3.2*x)*np.exp(-x*0.6)+60*x
    s=np.sin(2*np.pi*np.cumsum(f)/SR)*0.5+0.3*np.sign(np.sin(2*np.pi*np.cumsum(f*1.01)/SR))
    s*=np.sin(np.pi*np.clip(x/1.5,0,1))**0.7
    place(s,at,0.12)
def sfx_lights(at):
    sfx_click(at); sfx_click(at+0.22); 
    L=int(1.2*SR); x=np.arange(L)/SR; s=np.sin(2*np.pi*120*x)*0.1*np.exp(-x*1.5)+np.sin(2*np.pi*240*x)*0.04*np.exp(-x*2)
    place(s,at,0.6)
def sfx_power(at):
    L=int(1.8*SR); x=np.arange(L)/SR
    f=900*np.exp(-x*3.2)+40
    s=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-x*1.6)*0.5
    s+=rng.normal(0,1,L)*np.exp(-x*5)*0.15
    place(s,at,0.5)
    # sub boom
    L2=int(2.2*SR); x2=np.arange(L2)/SR
    place(np.sin(2*np.pi*38*x2)*np.exp(-x2*1.4),at+0.1,0.5)

def sfx_reboot(at):
    L=int(1.4*SR); x=np.arange(L)/SR
    f=300+900*x**0.7
    s=np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*np.clip(x/1.4,0,1))*0.35
    s+=np.sin(2*np.pi*1760*x)*np.exp(-x*6)*0.12
    place(s,at,0.5)
def sfx_dial(at):
    for i,f in enumerate((697,770,852,941,770,697,852)):
        L=int(0.09*SR); x=np.arange(L)/SR
        s=np.sin(2*np.pi*f*x)+np.sin(2*np.pi*1209*x)
        place(s*np.exp(-x*8)*0.5,at+i*0.13,0.12)
def sfx_ring(at):
    # muffled phone ring heard from across the room
    for k in range(2):
        L=int(0.5*SR); x=np.arange(L)/SR
        s=(np.sin(2*np.pi*1040*x)*np.sign(np.sin(2*np.pi*20*x))+np.sin(2*np.pi*1400*x)*0.6)*np.exp(-x*2.5)*0.5
        place(s,at+k*0.55,0.22)
def sfx_stinger(at):
    L=int(2.6*SR); x=np.arange(L)/SR
    s=(np.sin(2*np.pi*55*x)+0.7*np.sin(2*np.pi*58.3*x)+0.4*np.sin(2*np.pi*277*x)*np.exp(-x*1.2)+0.3*np.sin(2*np.pi*293.7*x)*np.exp(-x*1.2))*np.exp(-x*0.9)
    s+=rng.normal(0,1,L)*np.exp(-x*7)*0.25
    place(s,at,0.6)
def sfx_paper(at):
    L=int(0.5*SR); x=np.arange(L)/SR
    s=rng.normal(0,1,L)*np.exp(-x*7)*np.sin(np.pi*np.clip(x/0.5,0,1))
    s=np.convolve(s,np.ones(4)/4,mode='same'); place(s,at,0.35)
def sfx_step(at,g):
    L=int(0.14*SR); x=np.arange(L)/SR
    s=(np.sin(2*np.pi*95*x)*np.exp(-x*38)+rng.normal(0,1,L)*np.exp(-x*70)*0.5)
    place(s,at,0.16 if g==1 else 0.24)
for st in T['steps']: sfx_step(st['t'],st['g'])
def sfx_rip(at):
    L=int(0.55*SR); x=np.arange(L)/SR
    s=rng.normal(0,1,L)*np.sin(np.pi*np.clip(x/0.55,0,1))**0.5*(0.6+0.4*np.sin(2*np.pi*55*x))
    s=np.convolve(s,np.ones(3)/3,mode='same'); place(s,at,0.45)
    place(np.sin(2*np.pi*90*x)*np.exp(-x*20),at+0.5,0.25)
def sfx_lid(at):
    sfx_click(at); sfx_click(at+0.12)
def sfx_ringon(at):
    L=int(1.0*SR); x=np.arange(L)/SR
    f=220+500*x**0.6; s=np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*np.clip(x/1.0,0,1))*0.25
    place(s,at,0.4)
def sfx_pull(at):
    L=int(0.25*SR); x=np.arange(L)/SR
    place(np.sin(2*np.pi*300*x)*np.exp(-x*30)+rng.normal(0,1,L)*np.exp(-x*60)*0.4,at,0.5)
    L2=int(1.6*SR); x2=np.arange(L2)/SR; f=700*np.exp(-x2*4)+30
    place(np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-x2*2.2)*0.5,at+0.05,0.5)
def sfx_slam(at):
    L=int(1.4*SR); x=np.arange(L)/SR
    place(rng.normal(0,1,L)*np.exp(-x*14),at,0.7)
    place(np.sin(2*np.pi*55*x)*np.exp(-x*3.5),at,0.8)
def sfx_knock(at):
    L=int(0.18*SR); x=np.arange(L)/SR
    place((np.sin(2*np.pi*130*x)+0.5*np.sin(2*np.pi*260*x))*np.exp(-x*32)+rng.normal(0,1,L)*np.exp(-x*150)*0.3,at,0.6)
def sfx_gstep(at):
    L=int(0.22*SR); x=np.arange(L)/SR
    place(np.sin(2*np.pi*62*x)*np.exp(-x*20)+rng.normal(0,1,L)*np.exp(-x*60)*0.3,at,0.35)
for st in T.get('gsteps',[]): sfx_gstep(st['t'])

def sfx_tap(at):
    L=int(0.14*SR); x=np.arange(L)/SR
    s=rng.normal(0,1,L)*np.exp(-x*55); s=np.convolve(s,np.ones(10)/10,mode='same')
    place(s*1.6+np.sin(2*np.pi*150*x)*np.exp(-x*45)*0.8,at,0.5)
def sfx_fknock(at):
    L=int(0.3*SR); x=np.arange(L)/SR
    s=(np.sin(2*np.pi*70*x)+0.6*np.sin(2*np.pi*140*x))*np.exp(-x*16)+rng.normal(0,1,L)*np.exp(-x*90)*0.2
    s=np.convolve(s,np.ones(4)/4,mode='same'); place(s,at,0.75)
def sfx_lift(at):
    sfx_creak(at); place(np.sin(2*np.pi*np.cumsum(np.full(int(1.6*SR),120.0))/SR)*0.0,at,0)
    L=int(0.3*SR); x=np.arange(L)/SR
    place(rng.normal(0,1,L)*np.exp(-x*25)*0.6+np.sin(2*np.pi*85*x)*np.exp(-x*20)*0.7,at+0.05,0.5)
sfx_click(SFX['cellput']); sfx_click(SFX['cellput']+0.12)
sfx_tap(SFX['tap1']); sfx_tap(SFX['tap2'])
sfx_rip(SFX['rip'])
for k in ('fknock1','fknock2','fknock3'): sfx_fknock(SFX[k])
sfx_knock(SFX['knock1'])
sfx_lift(SFX['lift']); sfx_creak(SFX['lift']+0.2)
sfx_stinger(SFX['stinger'])
mix*=np.clip(t/0.5,0,1)*np.clip((DUR-t)/1.0,0,1)
v,_=sf.read('voice_ep8.wav'); v=np.pad(v,(0,max(0,n-len(v))))[:n]
envv=np.convolve(np.abs(v),np.ones(2400)/2400,mode='same'); duck=1-0.45*np.clip(envv*8,0,1)
out=mix*duck+v*0.95
out=out/np.abs(out).max()*0.92
sf.write('final_audio_ep8.wav',out,SR); print('audio ok',DUR)
