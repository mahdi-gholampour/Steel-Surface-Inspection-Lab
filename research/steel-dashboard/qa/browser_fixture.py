from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
from io import BytesIO
import base64, json
# Test fixture only; no model, weights or production images used.
import os
root=Path(__file__).resolve().parents[1]/'web'
b=BytesIO(); Image.new('RGB',(400,400),(110,110,110)).save(b,'JPEG'); data=b.getvalue()
classes=['Inclusions','Dents','Oil Spots','Pits','Punching','Linear','Macular']; counts=dict(zip(classes,[18,6,21,14,4,11,12])); names=['آخال','فرورفتگی','لکه روغن','حفره','پانچینگ','خطی','لکه‌ای']; event=dict(thumbnail_b64=base64.b64encode(data).decode(),image='fixture-steel.jpg',class_fa='لکه روغن',confidence=.83,class_name='Oil Spots',timestamp='2026-12-02T18:00:00Z'); snap=dict(ok=True,status='completed',processed=30,total=30,detections=86,detection_frame_fraction=1,median_wall_ms=43,class_counts=counts,events=[dict(event,class_fa=n,class_name=c) for c,n in zip(classes,names)],latest=dict(timestamp_utc='2026-12-02T18:00:00Z',image_name=event['image'],wall_ms=42,detections=[dict(xyxy=[300,0,350,400],class_fa='لکه روغن',confidence=.83)]),source='folder',history_recording=True)
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-zygote'])
 page=browser.new_page(viewport={'width':1440,'height':800}); errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 html=(root/'index.html').read_text(); import re
 html=re.sub(r'<link[^>]*>','',html); html=html.replace('<script src="/app.js" defer></script>','')
 css=(root/'style.css').read_text()+(root/'refinement.css').read_text(); html=html.replace('</head>','<style>'+css+'</style></head>')
 page.set_content(html)
 page.evaluate("""({snap,img})=>{window.fetch=async(path,opts)=>{if(path==='/api/status')return new Response(JSON.stringify({ok:true,models:{YOLO26s:{available:true}},replay_default_folder:'/fixture/val'}));const cmd=path.split('/').pop();const status={start:'running',pause:'paused',resume:'running',stop:'stopped'}[cmd];if(status)snap.status=status;return new Response(JSON.stringify(snap));};const src=Object.getOwnPropertyDescriptor(HTMLImageElement.prototype,'src');Object.defineProperty(HTMLImageElement.prototype,'src',{get:src.get,set(v){src.set.call(this,v.startsWith('/api/replay/frame.jpg')?img:v)}});} """,{'snap':snap,'img':'data:image/jpeg;base64,'+base64.b64encode(data).decode()})
 page.add_script_tag(path=root/'app.js');page.wait_for_function("document.getElementById('frame-seq').textContent==='30 / 30'",timeout=5000)
 for w,h in [(1440,800),(1512,850),(1536,960),(1440,900),(1280,720),(1920,1080),(1024,768),(390,844)]:
  page.set_viewport_size({'width':w,'height':h});page.wait_for_timeout(200)
  dims=page.evaluate('''() => {let g=id=>document.querySelector(id).getBoundingClientRect();return {width:document.documentElement.scrollWidth,height:document.documentElement.scrollHeight,viewer:g('.monitor-viewer').height,stage:g('.monitor-stage').height,donut:g('.donut').height,legendBottom:g('.donut-legend').bottom,cardBottom:g('.donut-card').bottom,healthBottom:g('.health-card').bottom,eventBottom:g('.recent-card').bottom,warningBottom:g('.monitor-warning').bottom}}'''); print(w,h,dims)
  assert dims['width']<=w+1,(w,h,dims)
  assert dims['legendBottom']<=dims['cardBottom']+1,(w,h,dims)
  if w>=1100 and h>=720: assert dims['height']<=h+3,(w,h,dims)
  if (w,h) in [(1440,800),(1536,960),(1280,720)] and os.environ.get('FIXTURE_SCREENSHOT'): page.screenshot(path=os.environ['FIXTURE_SCREENSHOT'].replace('.png',f'_{w}x{h}.png'))
 assert page.locator('#monitor-count').inner_text()=='30';assert page.locator('#monitor-rate').inner_text()=='100.0%';assert page.locator('#monitor-time bdi').inner_text()=='0.043';assert page.locator('#frame-time').inner_text()=='0.042';assert page.locator('.event-score strong').first.inner_text()=='83.0%'; assert page.locator('.legend-item').count()==7
 for cmd,status in [('start','running'),('pause','paused'),('resume','running'),('stop','stopped')]:
  page.locator('#replay-'+cmd).click();page.wait_for_function(f"document.getElementById('monitor-activity').classList.contains('{status}')")
 assert page.locator('.legend-track').count()==7
 assert page.locator('.event-score-track').count()==7
 assert page.locator('.event-class-dot').count()==7
 assert page.locator('.legend-item').first.evaluate("e=>e.style.getPropertyValue('--class-color')")=='#d97706'
 assert page.locator('.event-item').nth(2).evaluate("e=>e.style.getPropertyValue('--class-color')")=='#d97706'
 assert page.locator('#presentation-fullscreen').count()==1
 # Verify the full-screen action invokes the browser API and updates its label.
 page.set_viewport_size({'width':1440,'height':800})
 page.locator('#presentation-fullscreen').click()
 page.wait_for_function("document.fullscreenElement === document.documentElement",timeout=5000)
 assert page.locator('#presentation-label').inner_text()=='خروج از تمام‌صفحه'
 page.locator('#presentation-fullscreen').click()
 page.wait_for_function("!document.fullscreenElement",timeout=5000)
 assert not errors,errors
 print('PASS: browser fixture, Latin digits, controls, responsive layout, no JS errors')
 browser.close()
