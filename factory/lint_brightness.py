import sys, json, numpy as np
from PIL import Image
ep=sys.argv[1]; d=sys.argv[2]; thr=float(sys.argv[3]) if len(sys.argv)>3 else 12
ch=json.load(open(f'changes_{ep}.json')); import glob
fs=sorted(glob.glob(d+'/f*.jpg')); m=[]
for f in fs: m.append(np.asarray(Image.open(f).convert('L').resize((135,240)),dtype=float).mean())
bad=0
for i in range(1,len(m)):
    j=abs(m[i]-m[i-1]); t=i/30
    if j>thr:
        near=[c for c in ch if abs(c['t']-t)<=0.5]
        print(f'jump {j:.1f} at {t:.2f}s ->', near[0]['what'][:50] if near else 'UNEXPLAINED (check if camera cut)'); bad+=('UNEXPLAINED' if not near else '')!=''
print('frames',len(m),'mean range',round(min(m),1),round(max(m),1))
