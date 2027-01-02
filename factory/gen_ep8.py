import json, math, wave, numpy as np
T=json.load(open('timing_ep8.json')); ev=T['events']; FPS=30; DUR=T['total']
sfx={s['name']:s['t'] for s in T['sfx']}
tL={}
for e in ev:
    a,b=tL.get(e['line'],(1e9,0)); tL[e['line']]=(min(a,e['start']),max(b,e['end']))
import soundfile as sf
x,sr=sf.read('voice_ep8.wav'); x=x*32767.0
n=int(DUR*FPS)+2; env=np.array([np.sqrt((x[int(i/FPS*sr):int((i+1)/FPS*sr)]**2).mean()) if int(i/FPS*sr)<len(x) else 0 for i in range(n)])
env=np.clip(env/(np.percentile(env,95)+1e-9),0,1); env=np.convolve(env,[.25,.5,.25],'same')
PI=math.pi
TKN=sfx['knock1']; TPUTC=tL[2][0]+0.1; TCELL=sfx['cellput']
TW0=7.0; TW1=9.55                      # Jack walks desk -> window (leaves after putting Lily's battery down)
TTAP1=sfx['tap1']; TTAP2=sfx['tap2']; TRIP=sfx['rip']
TFK1=sfx['fknock1']; TFK2=sfx['fknock2']; TFK3=sfx['fknock3']
TH0=TFK1+0.05; TH1=tL[7][0]-0.1        # Jack walks window -> loose plank
TLIFT=sfx['lift']; TST=sfx['stinger']
# footsteps
cad=8.5; per=PI/cad; steps=[]
for a,b in ((TW0+0.1,TW1-0.1),(TH0+0.1,TH1-0.1)):
    t=a
    while t<b: steps.append(dict(t=round(t,3),g=1)); t+=per
T['steps']=steps; T['gsteps']=[]; T['Te']=1.0; T['Tput']=-50; json.dump(T,open('timing_ep8.json','w'),indent=1)
CH=[(TKN,'Door shudders under one knock from the hallway (door stays closed)','UNK (Jack\'s voice behind the door): It\'s freezing out here.',tL[0][1]),
    (TPUTC,'Battery cell leaves Jack\'s left hand, laid on the desk beside Nova (frees his hand)','Jack: Stay here, Lily.',tL[2][0]),
    (TW0,'Jack turns from Nova and walks to the window (phone+flashlight in right hand)','Jack: Stay here, Lily. (line end); next line: Then the window.',tL[2][1]),
    (TTAP1,'Jack taps the window glass: flat cardboard thud','Jack: Then the window.',tL[3][1]),
    (TTAP2,'Second tap, same flat thud','first tap',TTAP1),
    (TRIP,'City picture peels off the window frame and falls away into darkness; painted rain stops','Jack: It\'s paper. (pulls the picture)',tL[5][1]),
    (TRIP+0.1,'Moonlight goes out (the moon was part of the picture); only Jack\'s flashlight + faint fill remain','picture peeled off the window',TRIP),
    (TFK1,'Three knocks from BELOW the floor','Jack: A picture. The whole city. (line end, silence)',tL[6][1]),
    (TH0,'Jack walks from the window to the floor plank (by the bookshelf), flashlight down','knocks from under the floor',TFK1),
    (TLIFT-0.5,'Loose floor plank trembles','Jack: Something\'s under the floor. (line end)',tL[7][1]),
    (TLIFT,'Floor plank swings open (pushed from below); warm street light streams up, rain visible below','knocks from below, plank trembling; Jack: Something\'s under the floor.',tL[7][1]),
    (TLIFT+0.4,'Figure in green hoodie on the street below raises a phone light toward the hole','plank open, light from below',TLIFT),
    (tL[8][0],'Voice from below (Jack\'s own voice): Jack. Don\'t let me in.','plank open, figure looks up',TLIFT+0.4),
    (TST,'Stinger','voice line end',tL[8][1])]
for t_,what,cause,ct in CH: assert abs(t_-ct)<=1.0,(what,t_,ct)
json.dump([dict(t=round(t_,3),what=a_,cause=c_) for t_,a_,c_,_ in CH],open('changes_ep8.json','w'),indent=1)
Y0=-2.533; Y_NOVA=-5.29; Y_WALK1=-7.14; Y_WIN=-6.283; Y_WALK2=-4.20
JX0,JZ0=1.42,9.62; WX,WZ=-0.9,11.8; HXJ,HZJ=0.7,10.9
def tapk(tt): return [{'t':tt-0.14,'armOutL':0.8},{'t':tt,'armOutL':1.0},{'t':tt+0.14,'armOutL':0.8}]
jack=[{'t':0,'x':JX0,'z':JZ0,'yaw':Y0,'hy':0,'hp':0.0,'look':0,'phoneAmt':0,'expr':'wide','walkamp':0,'armOutL':0.6},
 {'t':tL[1][0],'expr':'worried'},
 {'t':5.6,'yaw':Y0},{'t':6.3,'yaw':Y_NOVA},
 {'t':TPUTC-0.3,'armOutL':0.6},{'t':TPUTC+0.2,'armOutL':1.0},{'t':TCELL+0.15,'armOutL':1.0},{'t':TCELL+0.7,'armOutL':0.0},
 {'t':TW0,'x':JX0,'z':JZ0,'walkamp':0,'yaw':Y_NOVA},{'t':TW0+0.1,'walkamp':0.7},{'t':TW1-0.15,'walkamp':0.7},{'t':TW1,'x':WX,'z':WZ,'walkamp':0},
 {'t':TW0+0.5,'yaw':Y_WALK1},{'t':TW1-0.5,'yaw':Y_WALK1},{'t':TW1,'yaw':Y_WIN},
 {'t':8.2,'phoneAmt':0},{'t':9.3,'phoneAmt':0.9},
 {'t':9.3,'armOutL':0.0},{'t':TTAP1-0.3,'armOutL':0.8}]
for tt in (TTAP1,TTAP2): jack+=tapk(tt)
jack+=[{'t':TRIP-0.4,'armOutL':0.9},{'t':TRIP,'armOutL':1.0},{'t':TRIP+0.5,'armOutL':0.35},{'t':TFK1-0.3,'armOutL':0.0},
 {'t':tL[5][0],'expr':'worried'},{'t':TRIP,'hp':0.0},{'t':TRIP+0.7,'hp':0.3},{'t':TFK1-0.5,'hp':0.0},
 {'t':tL[6][0],'expr':'wide'},
 {'t':TH0,'x':WX,'z':WZ,'walkamp':0},{'t':TH0+0.1,'walkamp':0.7},{'t':TH1-0.15,'walkamp':0.7},{'t':TH1,'x':HXJ,'z':HZJ,'walkamp':0},
 {'t':TH0,'yaw':Y_WIN},{'t':TH0+0.35,'yaw':Y_WALK2},{'t':TH1-0.5,'yaw':Y_WALK2},{'t':TH1,'yaw':Y_WIN},
 {'t':TH0+0.2,'phoneAmt':0.9},{'t':TH1,'phoneAmt':0.3},
 {'t':TH1,'hp':0.0},{'t':TH1+0.5,'hp':0.5},
 {'t':tL[8][0],'expr':'worried'}]
jack.sort(key=lambda k:k['t'])
gk=[{'t':0,'x':1.0,'z':9.55,'yaw':1.05,'walkamp':0,'armOutL':1.0,'hp':0.42}]
grey=dict(**{'from':0,'until':1e9},keys=gk,linXZ=True)
cams=[]
def cam(t0,t1,p0,l0,f0,p1,l1,f1): cams.append({'t0':round(t0,3),'t1':round(t1,3),'from':dict(pos=p0,look=l0,fov=f0),'to':dict(pos=p1,look=l1,fov=f1)})
cam(0,TKN-0.15,[0.6,1.7,8.4],[1.5,1.72,9.65],38,[0.7,1.7,8.5],[1.5,1.72,9.65],32)
cam(TKN-0.15,tL[1][0]+0.25,[0.6,1.5,9.7],[0.0,1.35,7.5],48,[0.55,1.5,9.6],[0.0,1.35,7.5],42)
cam(tL[1][0]+0.25,tL[2][0]+0.05,[0.6,1.7,8.4],[1.5,1.72,9.65],36,[0.7,1.7,8.5],[1.5,1.72,9.65],32)
cam(tL[2][0]+0.05,TW0+0.5,[2.45,1.4,8.8],[1.85,0.88,9.78],42,[2.4,1.38,8.85],[1.85,0.88,9.78],36)
cam(TW0+0.5,TW1,[2.2,1.9,8.8],[-0.2,1.1,11.0],55,[2.0,1.85,9.0],[-0.5,1.2,11.3],50)
cam(TW1,tL[4][0]-0.1,[-1.7,1.45,11.6],[-0.95,1.4,12.35],36,[-1.68,1.45,11.62],[-0.95,1.4,12.35],33)
cam(tL[4][0]-0.1,tL[5][0]-0.05,[-1.9,1.6,12.0],[-0.9,1.55,11.8],40,[-1.85,1.6,12.0],[-0.9,1.55,11.8],36)
cam(tL[5][0]-0.05,TFK1-0.05,[0.4,1.5,11.2],[-0.95,1.6,12.4],50,[0.35,1.5,11.4],[-0.95,1.6,12.4],46)
cam(TFK1-0.05,tL[7][0]+0.1,[2.2,1.35,10.3],[0.1,0.3,11.4],56,[2.0,1.3,10.5],[0.3,0.3,11.3],50)
cam(tL[7][0]+0.1,tL[7][1]+0.1,[0.1,1.5,12.0],[0.7,1.45,10.9],38,[0.15,1.5,12.0],[0.7,1.45,10.9],34)
cam(tL[7][1]+0.1,tL[8][0]-0.1,[0.2,0.3,10.6],[0.75,0.1,11.6],44,[0.25,0.4,10.7],[0.75,0.15,11.6],38)
cam(tL[8][0]-0.1,TST-0.05,[0.7,2.3,11.4],[0.7,-4.6,11.75],38,[0.7,2.1,11.45],[0.7,-4.6,11.75],34)
cam(TST-0.05,DUR+1,[-0.9,1.3,11.5],[0.7,1.45,10.9],38,[-0.85,1.3,11.45],[0.7,1.45,10.9],34)
ring=[{'t':0,'level':0.0,'color':'#ffc83c','flicker':0}]
hall=[{'t':0,'v':0.03,'flicker':0}]
ceil=[{'t':0,'v':0}]
greyEye=[{'t':0,'v':0.0}]
cellLed=[{'t':0,'v':0.0}]
e7=dict(lid=-5,pull=-4,putAt=TCELL-0.35,deskPos=[1.86,0.765+0.03,9.80])
e8=dict(peel=TRIP,fall=1.1,moonOut=TRIP+0.1,lift=TLIFT,liftDur=1.6,liftMax=1.4,dblRaise=TLIFT+0.4)
door=dict(t0=-5,dur=0.22,knocks=[TKN])
json.dump(dict(fps=FPS,dur=DUR,title='ECHO • PART 8',next='PART 9 →',events=ev,env=env.tolist(),jack=dict(keys=jack,linXZ=True,cadence=cad),grey=grey,cam=cams,ring=ring,hall=hall,ceil=ceil,buzz=[],
  lily=dict(open=-5,grab=-4,flip=-3,put=-1,desk=[1.72,0.768,9.42]),e7=e7,e8=e8,door=door,ringK=0.5,greyEye=greyEye,cellLed=cellLed,fadeOut=DUR-3.2),open('ep8.json','w'))
print(DUR,len(steps),TKN,TCELL,TW0,TW1,TRIP,TFK1,TLIFT,TST)
