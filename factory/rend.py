import sys, os
from playwright.sync_api import sync_playwright
scale,a,b,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
os.makedirs(out,exist_ok=True)
args=['--no-sandbox','--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']
with sync_playwright() as p:
    br=p.chromium.launch(channel='chrome',args=args)
    pg=br.new_page(viewport={'width':int(1080*float(scale)),'height':int(1920*float(scale))})
    pg.goto(f'http://localhost:8123/engine.html?scale={scale}&ep=ep3.json')
    pg.wait_for_function('window.ready===true',timeout=120000)
    for i in range(a,b):
        pg.evaluate(f'window.frame({i/30})'); pg.screenshot(path=f'{out}/f{i:05d}.jpg',type='jpeg',quality=93)
    br.close()
