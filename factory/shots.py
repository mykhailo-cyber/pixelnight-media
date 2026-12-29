import sys, json, time
from playwright.sync_api import sync_playwright
scale=sys.argv[1]; times=[float(x) for x in sys.argv[2:]]
args=['--no-sandbox','--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--allow-file-access-from-files']
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',args=args)
    pg=b.new_page(viewport={'width':int(1080*float(scale)),'height':int(1920*float(scale))})
    pg.on('console',lambda m:print('C:',m.text[:200]))
    pg.on('pageerror',lambda e:print('ERR',e))
    pg.goto(f'http://localhost:8123/engine.html?scale={scale}&ep=ep3.json')
    pg.wait_for_function('window.ready===true',timeout=120000)
    for t in times:
        t0=time.time(); pg.evaluate(f'window.frame({t})'); pg.screenshot(path=f's3_{t:05.1f}.png'); print(t,round(time.time()-t0,2))
    b.close()
