'use strict';
const icons = {
  scan:'<path d="M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5"/><circle cx="12" cy="12" r="4"/>',
  activity:'<path d="M3 12h4l3-8 4 16 3-8h4"/>',
  info:'<circle cx="12" cy="12" r="10"/><path d="M12 11v6M12 7h.01"/>',
  upload:'<path d="M12 16V3m0 0L7 8m5-5 5 5M4 16v4h16v-4"/>',
  pause:'<path d="M9 5v14M15 5v14"/>',
  stop:'<rect x="5" y="5" width="14" height="14" rx="2"/>',
  play:'<path d="m8 5 11 7-11 7Z"/>',
  image:'<rect x="3" y="3" width="18" height="18" rx="3"/><circle cx="8.5" cy="9" r="1.5"/><path d="m21 16-5-5L5 21"/>',
  zoom:'<circle cx="10.5" cy="10.5" r="7.5"/><path d="m16.5 16.5 5 5M7.5 10.5h6m-3-3v6"/>',
  expand:'<path d="M8 3H3v5m13-5h5v5M3 16v5h5m13-5v5h-5"/>',
  layers:'<path d="m12 2 9 5-9 5-9-5 9-5Zm-9 10 9 5 9-5M3 17l9 5 9-5"/>',
  zap:'<path d="m13 2-9 12h7l-1 8 10-13h-7Z"/>',
  target:'<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/><path d="M12 1v4m0 14v4M1 12h4m14 0h4"/>',
  table:'<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M8 3v18m-5-12h18m-13 6h13"/>',
  sliders:'<path d="M4 7h16M4 17h16M8 3v8m8 2v8"/>',
  camera:'<path d="M5 7h3l2-3h4l2 3h3a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V9a2 2 0 0 1 2-2Z"/><circle cx="12" cy="13" r="4"/>',
  download:'<path d="M12 3v13m0 0 5-5m-5 5-5-5M4 17v4h16v-4"/>',
  file:'<path d="M6 2h9l5 5v15H6V2Zm9 0v5h5M9 12h8m-8 4h8"/>',
  scale:'<path d="M12 3v18m-8-4h16M3 8h18M7 8l-4 8h8L7 8Zm10 0-4 8h8l-4-8Z"/>',
  folder:'<path d="M3 6h7l2 3h9v11H3V6Z"/>',
  factory:'<rect x="3" y="11" width="18" height="10"/><path d="M6 11V3h5v8M3 15l5-3 4 3 4-3 5 3M7 17h2m5 0h2"/>',
  video:'<rect x="2" y="5" width="15" height="14" rx="3"/><path d="m17 10 5-3v10l-5-3"/>',
  bell:'<path d="M18 8a6 6 0 0 0-12 0c0 7-3 8-3 9h18c0-1-3-2-3-9M10 21h4"/>',
  pie:'<path d="M12 2v10h10A10 10 0 1 1 12 2Zm4 0a9 9 0 0 1 6 6h-6Z"/>',
  clock:'<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 3"/>',
  settings:'<circle cx="12" cy="12" r="3"/><path d="M12 2v3m0 14v3M2 12h3m14 0h3m-3-7-2 2M7 17l-2 2M5 5l2 2m10 10 2 2"/>',
  database:'<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5v14c0 4 18 4 18 0V5M3 12c0 4 18 4 18 0"/>',
};
for (const el of document.querySelectorAll('[data-icon]')) {
  const raw=icons[el.dataset.icon]||icons.info;
  el.innerHTML=`<svg viewBox="0 0 24 24" aria-hidden="true">${raw}</svg>`;
}
const $=id=>document.getElementById(id);
const fmt=(v,d=0)=> (v===undefined||v===null||Number.isNaN(v))?'—':Number(v).toLocaleString('en-US',{minimumFractionDigits:d,maximumFractionDigits:d});
const percent=v=>(v===undefined||v===null)?'—':fmt(100*v,1)+'%';
const esc=s=>String(s??'').replace(/[&<>"']/g,ch=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));
const names={Inclusions:'آخال',Dents:'فرورفتگی','Oil Spots':'لکه روغن',Pits:'حفره',Punching:'پانچینگ',Linear:'خطی',Macular:'لکه‌ای'};
const classColors=['#2563eb','#0d9488','#d97706','#7c3aed','#db2777','#0891b2','#64748b'];
const colorFor=d=>CLASS_COLOR[d.class_name]||CLASS_COLOR[CLASS_ORDER[d.class_id]]||CLASS_COLOR[CLASS_ORDER.find(n=>names[n]===d.class_fa)]||'#64748b';
let lastToast=null;
function toast(message,err=false){const el=$('toast');el.textContent=message;el.classList.toggle('error',err);el.hidden=false;clearTimeout(lastToast);lastToast=setTimeout(()=>el.hidden=true,5500);}
function getError(e){return e?.message||String(e);}
async function api(path,opts={}){
  let init={cache:'no-store',...opts};
  let res=await fetch(path,init);
  let data;
  try{data=await res.json();}catch{throw new Error(`HTTP ${res.status}: خروجی سرویس معتبر نیست`);}
  if(!res.ok||!data.ok)throw new Error(data.error||`HTTP ${res.status}`);
  return data;
}
function bodyPost(obj){return {method:'POST',headers:{'Content-Type':'application/json','X-Steel-Demo':'1'},body:JSON.stringify(obj)};}
const app={monitorImage:null,monitorResult:null,lastMonitorTimestamp:null,monitorStatus:null};
function drawScene(canvas,img,detections=[],zoom=1,full=false){
  if(!canvas)return;const box=canvas.getBoundingClientRect();let dw=box.width,dh=box.height;
  if(dw<20||dh<20)return;
  const pixelRatio=Math.min(window.devicePixelRatio||1,2);
  const W=Math.round(dw*pixelRatio),H=Math.round(dh*pixelRatio);
  if(canvas.width!==W||canvas.height!==H){canvas.width=W;canvas.height=H;}
  const ctx=canvas.getContext('2d');ctx.clearRect(0,0,W,H);ctx.fillStyle='#111f2e';ctx.fillRect(0,0,W,H);
  if(!img)return;
  const iw=img.naturalWidth||img.width, ih=img.naturalHeight||img.height;
  const scale=Math.min(W/iw,H/ih)*zoom;
  const offx=(W-iw*scale)/2,offy=(H-ih*scale)/2;
  ctx.save();ctx.beginPath();ctx.rect(0,0,W,H);ctx.clip();ctx.drawImage(img,offx,offy,iw*scale,ih*scale);
  drawBoxes(ctx,detections,scale,offx,offy,Math.max(11,13*pixelRatio));ctx.restore();
}
function drawBoxes(ctx,dets,scale,ox,oy,fontSize){
  const ratio=fontSize/13, line=Math.max(2,2*ratio), pad=6*ratio, stripe=4*ratio, lh=fontSize+10*ratio;
  ctx.font=`700 ${fontSize}px Vazirmatn, "SF Arabic", "Geeza Pro", sans-serif`;
  const bounds=[];
  const boxes=dets.map(d=>{const [x1,y1,x2,y2]=d.xyxy;return {d,a:ox+x1*scale,b:oy+y1*scale,w:(x2-x1)*scale,h:(y2-y1)*scale,c:colorFor(d)};});
  // Draw every real box, using the same class color as the chart and event row.
  for(const {a,b,w,h,c} of boxes){ctx.strokeStyle='rgba(12,21,32,.88)';ctx.lineWidth=line+2*ratio;ctx.strokeRect(a,b,w,h);ctx.strokeStyle=c;ctx.lineWidth=line;ctx.strokeRect(a,b,w,h);}
  for(const {d,a,b,w,h,c} of boxes){
    const name=String(d.class_fa||names[d.class_name]||d.class_name||'عیب'), score=percent(d.confidence);
    ctx.direction='rtl';const nw=ctx.measureText(name).width;ctx.direction='ltr';const sw=ctx.measureText(score).width;
    const tw=Math.min(ctx.canvas.width,nw+sw+pad*4+stripe), maxX=Math.max(0,ctx.canvas.width-tw),maxY=Math.max(0,ctx.canvas.height-lh);
    const clamp=(n,m)=>Math.max(0,Math.min(n,m));
    const candidates=[[a,b-lh-2],[a,b+2],[a,b+h+2],[a+w-tw,b-lh-2],[a+w+2,b],[a-tw-2,b]].map(([x,y])=>[clamp(x,maxX),clamp(y,maxY)]);
    const overlap=([x,y])=>bounds.reduce((sum,[px,py,pw,ph])=>sum+Math.max(0,Math.min(x+tw,px+pw)-Math.max(x,px))*Math.max(0,Math.min(y+lh,py+ph)-Math.max(y,py)),0);
    const [tx,ty]=candidates.reduce((best,p)=>overlap(p)<overlap(best)?p:best,candidates[0]);bounds.push([tx,ty,tw,lh]);
    ctx.fillStyle='#102236';ctx.beginPath();ctx.roundRect(tx,ty,tw,lh,4*ratio);ctx.fill();ctx.fillStyle=c;ctx.fillRect(tx,ty,stripe,lh);
    ctx.textBaseline='middle';ctx.fillStyle='#fff';ctx.direction='ltr';ctx.textAlign='left';ctx.fillText(score,tx+stripe+pad,ty+lh/2);
    ctx.direction='rtl';ctx.textAlign='right';ctx.fillText(name,tx+tw-pad,ty+lh/2);
  }
  ctx.direction='ltr';
}
function renderMonitor(){drawScene($('canvas-monitor'),app.monitorImage,app.monitorResult?.detections||[]);$('empty-monitor').hidden=!!app.monitorImage;}
async function toggleFullscreen(el){
  try{const current=document.fullscreenElement||document.webkitFullscreenElement;
    if(current){const exit=document.exitFullscreen||document.webkitExitFullscreen;if(exit)await exit.call(document);}
    else{const enter=el.requestFullscreen||el.webkitRequestFullscreen;if(!enter){toast('برای نمایش تمام‌صفحه از گزینه تمام‌صفحه مرورگر استفاده کنید.');return;}await enter.call(el);}
  }catch{toast('برای نمایش تمام‌صفحه از گزینه تمام‌صفحه مرورگر استفاده کنید.');}
}
$('fullscreen-monitor').addEventListener('click',()=>toggleFullscreen($('stage-monitor')));
$('presentation-fullscreen').addEventListener('click',()=>toggleFullscreen(document.documentElement));
function fullscreenChanged(){const active=(document.fullscreenElement||document.webkitFullscreenElement)===document.documentElement;$('presentation-label').textContent=active?'خروج از تمام‌صفحه':'تمام‌صفحه';renderMonitor();}
document.addEventListener('webkitfullscreenchange',fullscreenChanged);
window.addEventListener('resize',renderMonitor);
if(window.ResizeObserver)new ResizeObserver(renderMonitor).observe($('stage-monitor'));
if(document.fonts?.ready)document.fonts.ready.then(renderMonitor).catch(()=>{});
document.addEventListener('fullscreenchange',fullscreenChanged);

// Demo 2: all numbers come from Replay's committed real inference records.
const statusText={idle:'متوقف',running:'در حال اجرا',paused:'مکث',completed:'پایان بازپخش',stopped:'متوقف',failed:'خطا'};
function btnState(status){
  const busy=status==='running'||status==='paused';
  $('replay-start').disabled=busy;$('replay-pause').disabled=status!=='running';$('replay-resume').disabled=status!=='paused';$('replay-stop').disabled=!busy;
  for(const id of ['monitor-folder','monitor-limit','monitor-interval','monitor-conf','monitor-size'])$(id).disabled=busy;
}
async function controlReplay(cmd){try{
    if(cmd==='start'){
      let payload={folder:$('monitor-folder').value,model:'YOLO26s',limit:Number($('monitor-limit').value),interval:Number($('monitor-interval').value),conf:Number($('monitor-conf').value),imgsz:Number($('monitor-size').value),iou:.5};
      if(!payload.folder.trim())throw new Error('مسیر پوشه تصاویر را وارد کنید');
      $('replay-start').disabled=true;toast('در حال آماده‌سازی بازپخش و بارگذاری مدل...');
      let response=await api('/api/replay/start',bodyPost(payload));updateReplay(response);
    }else{let response=await api('/api/replay/'+cmd,bodyPost({}));updateReplay(response);}
  }catch(ex){toast(getError(ex),true);await pollReplay();}}
for(const cmd of ['start','pause','resume','stop'])$('replay-'+cmd).addEventListener('click',()=>controlReplay(cmd));
const CLASS_ORDER = Object.keys(names);
const CLASS_COLOR = Object.fromEntries(CLASS_ORDER.map((name,i)=>[name,classColors[i%classColors.length]]));
function renderLegend(counts){
  const rows=CLASS_ORDER.map((name,i)=>[name,Math.max(0,Number(counts?.[name]||0)),i])
    .sort((a,b)=>b[1]-a[1] || a[2]-b[2]);
  const total=rows.reduce((sum,[,num])=>sum+num,0);
  $('donut-total').textContent=total?fmt(total):'—';
  if(total===0){$('donut-chart').style.background='#e2ebfa';}
  else {
    let current=0;
    const angles=rows.filter(([,num])=>num>0).map(([name,num])=>{
      const start=current;
      current+=100*num/total;
      return `${CLASS_COLOR[name]} ${start}% ${current}%`;
    });
    $('donut-chart').style.background=`conic-gradient(${angles.join(',')})`;
  }
  // Show every supported class, even when its recorded Detection count is zero.
  $('donut-legend').innerHTML=rows.map(([name,num])=>
    `<div class="legend-item${num===0?' zero-class':''}" style="--class-color:${CLASS_COLOR[name]};--share:${total?100*num/total:0}%" title="${esc(names[name])}: ${fmt(num)} عیب شناسایی‌شده">`+
      `<span><span class="legend-dot" style="background:${CLASS_COLOR[name]}"></span>${esc(names[name])}</span>`+
      `<strong dir="ltr">${fmt(num)} <small>(${total?percent(num/total):'0.0%'})</small></strong><span class="legend-track" aria-hidden="true"><i></i></span></div>`
  ).join('');
}
function updateReplay(s){
  app.monitorStatus=s;const status=statusText[s.status]||s.status;
  $('monitor-activity').textContent=status;$('monitor-activity').className='live-chip '+s.status;
  $('viewer-status').textContent=status;$('viewer-status').className='replay-state-tag '+s.status;
  $('progress-text').innerHTML=`<bdi dir="ltr">${fmt(s.processed)} / ${fmt(s.total)}</bdi> فریم`;
  $('progress-value').style.width=s.total?`${Math.min(100,100*s.processed/s.total)}%`:'0%';
  $('monitor-count').textContent=s.processed?fmt(s.processed):'—';
  $('monitor-rate').textContent=s.detection_frame_fraction===null?'—':percent(s.detection_frame_fraction);
  $('monitor-detections').textContent=s.processed?fmt(s.detections):'—';
  $('monitor-time').querySelector('bdi').textContent=s.median_wall_ms==null?'—':fmt(s.median_wall_ms/1000,3);
  $('health-source').textContent=s.source?'بازپخش پوشه':'انتخاب نشده';$('health-source').className='health-indicator '+(s.source?'good':'');
  $('health-history').textContent=s.history_recording?'فعال':'هنوز اجرا نشده';$('health-history').className='health-indicator '+(s.history_recording?'good':'');
  if(s.last_error&&s.status==='failed')toast('خطای بازپخش: '+s.last_error,true);
  btnState(s.status);renderLegend(s.class_counts);
  const eventKey=JSON.stringify((s.events||[]).map(e=>[e.timestamp,e.image,e.class_name,e.confidence,e.thumbnail_b64]));
  if(app.eventKey!==eventKey){app.eventKey=eventKey; $('recent-events').innerHTML=s.events?.length?s.events.map((e,i)=>{
    const time=e.timestamp?new Date(e.timestamp).toLocaleTimeString('en-GB',{hour:'2-digit',minute:'2-digit',second:'2-digit',hour12:false}):'—';
    return `<div class="event-item" style="--class-color:${colorFor(e)}"><span class="event-thumb">${e.thumbnail_b64?`<img alt="بخشی از تصویر واقعی" src="data:image/jpeg;base64,${e.thumbnail_b64}">`:'◉'}</span><span class="event-info"><strong><i class="event-class-dot" aria-hidden="true"></i>${esc(e.class_fa)}</strong><small class="event-file" dir="ltr" title="${esc(e.image)}">${esc(e.image)}</small><small class="event-clock" dir="ltr">${time}</small></span><span class="event-score" title="اطمینان مدل" style="--score:${Math.max(0,Math.min(100,Number(e.confidence)*100||0))}%"><strong dir="ltr">${percent(e.confidence)}</strong><span class="event-score-track" aria-hidden="true"><i></i></span></span></div>`;
  }).join(''):'<div class="no-data">هنوز رویدادی ثبت نشده است</div>';}
  if(s.latest&&s.latest.timestamp_utc!==app.lastMonitorTimestamp){
    app.lastMonitorTimestamp=s.latest.timestamp_utc;
    const image=new Image();const frameTimestamp=s.latest.timestamp_utc;
    image.onload=()=>{if(app.lastMonitorTimestamp!==frameTimestamp)return;
      app.monitorImage=image;app.monitorResult=s.latest;$('monitor-frame-name').textContent=s.latest.image_name;
      $('frame-seq').textContent=`${fmt(s.processed)} / ${fmt(s.total)}`;
      $('frame-time').textContent=fmt(s.latest.wall_ms/1000,3);
      $('frame-detections').textContent=fmt(s.latest.detections?.length??0);renderMonitor();};
    image.onerror=()=>{if(app.lastMonitorTimestamp===frameTimestamp){app.lastMonitorTimestamp=null;console.warn('Frame changed or unavailable; retry on next status poll');}};
    image.src='/api/replay/frame.jpg?seq='+encodeURIComponent(s.processed)+'&timestamp='+encodeURIComponent(frameTimestamp)+'&t='+Date.now();
  }
  if(!s.latest){app.monitorImage=null;app.monitorResult=null;app.lastMonitorTimestamp=null;$('monitor-frame-name').textContent='—';for(const id of ['frame-seq','frame-time','frame-detections'])$(id).textContent='—';renderMonitor();}
}
async function pollReplay(){try{let response=await api('/api/replay/status');updateReplay(response);}catch(ex){console.warn('Replay polling',ex);}}
$('download-history').addEventListener('click',()=>{if(!app.monitorStatus?.history_recording){toast('هنوز هیچ سابقه‌ای ثبت نشده',true);return;}window.location.href='/api/replay/history.jsonl';});
setInterval(pollReplay,1100);
(async function init(){
  $('monitor-folder').value=`${''}`; // filled with standard user path returned in a safe config endpoint below
  try{
    const s=await api('/api/status');
    $('health-model').textContent=s.models?.YOLO26s?.available?'وزن موجود':'فایل وزن پیدا نشد';
    $('health-model').className='health-indicator '+(s.models?.YOLO26s?.available?'good':'caution');
    if(!s.models?.YOLO26s?.available)toast('فایل وزن مدل پیدا نشد؛ مسیر پروژه را بررسی کنید',true);
    if(s.replay_default_folder)$('monitor-folder').value=s.replay_default_folder;
  }catch(ex){toast('سرور محلی در دسترس نیست: '+getError(ex),true);}
  renderMonitor();await pollReplay();
})();
