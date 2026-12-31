import sys,subprocess,os
from common import CAP,K
from playwright.sync_api import sync_playwright
mode=sys.argv[1]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--allow-file-access-from-files','--force-color-profile=srgb'])
    pg=b.new_page(viewport={'width':1080,'height':1920})
    pg.on('pageerror',lambda e:print('ERR',e))
    pg.goto('file://'+os.path.abspath('index.html'));pg.evaluate('c=>init(c)',{'CAP':CAP,'K':K})
    if mode=='s':
        for t in sys.argv[2:]:
            pg.evaluate('t=>go(t)',float(t));pg.screenshot(path=f'q_{float(t):05.2f}.jpg',type='jpeg',quality=85)
    else:
        a,z=int(sys.argv[2]),int(sys.argv[3])
        ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-c:v','mjpeg','-framerate','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-vf','scale=in_range=full:out_range=tv',f'part_{a:05d}.mp4'],stdin=subprocess.PIPE)
        for f in range(a,z):
            pg.evaluate('t=>go(t)',f/30);ff.stdin.write(pg.screenshot(type='jpeg',quality=94))
        ff.stdin.close();ff.wait()
    b.close()
