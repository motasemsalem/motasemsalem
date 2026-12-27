// node studios.js <kitchen|wardrobe|home> <out dir> [test]: walks a real studio on the site; every step saves frames 1/24 s apart by a clock we turn by hand
const {chromium,devices}=require('playwright');const fs=require('fs');
const [,,FILM,D,TEST]=process.argv,T=TEST==='test',SITE='https://onehouse-eg.web.app';
// [name, frames, action]: a string is a button's text; {tap,times,every}; {drag:[x0,y0,x1,y1]} or {hold: label, by:[dx,dy]}; {range: label, to: cm}; {sw} a switch; {go: path}; {scroll: px} moves the options panel; {quiet: [...]} is done off camera
const F=k=>'/studio/furniture/'+k;
const FILMS={
 kitchen:['/studio/kitchen',[['wide',26,{range:'العرض',to:380}],['door',20,{hold:'مكان الباب',by:[-50,0]}],['window',20,{hold:'مكان الشباك',by:[38,0]}],['next1',8,'التالي: الأجهزة'],['washer',10,{has:'غسالة هدوم'}],['washon',16,{sw:1}],['next2',8,'التالي: الترتيب'],['ell',8,'حرف L'],['u',14,'حرف U'],['two',14,'حيطتين قصاد بعض'],['back',14,'حرف U'],['room',14,{scroll:170}],['colors',10,'الألوان'],['beige',14,'بيج'],['top',8,'الرخامة'],['stone',14,'رخام أخضر'],['down',14,{label:'نزّل الاختيارات وشوف المطبخ'}],['doors',30,'افتح الضلف'],['orbit',66,{drag:[150,250,245,262]}]]],
 wardrobe:[F('wardrobe'),[['slide',14,'ضلف جرار'],['mirror',14,'جرار بمراية'],['hinge',12,'ضلف مفصلي'],['next1',8,'التالي: المقاس'],['wide',24,{range:'العرض',to:270}],['tall',18,{range:'الارتفاع',to:270}],['deep',14,{range:'العمق',to:65}],['next2',30,'التالي: من جوه'],['two',16,'تعليق دورين'],['col',10,{has:'^\\s*أرفف',n:0}],['long',16,'تعليق وأدراج'],['next3',30,'التالي: الألوان'],['beige',14,'بيج'],['grip',8,'المقابض'],['gold',14,{swatch:1}],['down',14,{label:'نزّل الاختيارات وشوف القطعة'}],['doors',30,'افتحه'],['orbit',66,{drag:[140,250,225,258]}]]],
 home:['/design',[['list',30,{page:520}],['bed',1,{go:F('bed')}],['bedwood',22,'ضهر خشب'],['bedadd',1,{quiet:['الألوان','ضيفه لبيتي']}],['sofa',1,{go:F('sofa')}],['sofau',22,'ركنة حرف U'],['sofaadd',1,{quiet:['الألوان','ضيفه لبيتي']}],['tv',1,{go:F('tv')}],['tvwall',22,'مكتبة حيطة كاملة'],['tvadd',1,{quiet:['الألوان','ضيفه لبيتي']}],['dining',1,{go:F('dining')}],['round',22,'دايرة'],['diningadd',1,{quiet:['الألوان','ضيفه لبيتي']}],['kids',1,{go:F('kids')}],['loft',22,'سرير فوق مكتب'],['kidscol',10,'الألوان'],['add',20,'ضيفه لبيتي'],['mine',1,{go:'/design'}],['scrollmine',46,{page:330}]]]};
(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader']});
const c=await b.newContext({...devices['iPhone 13'],defaultBrowserType:undefined,viewport:{width:390,height:720},deviceScaleFactor:T?1:2.6,locale:'ar-EG'}),p=await c.newPage();p.on('pageerror',e=>console.log('ERR',e.message.slice(0,150)));
fs.mkdirSync(D,{recursive:true});const log={},t0=Date.now(),[start,steps]=FILMS[FILM];
const hold=async()=>p.clock.pauseAt(new Date((await p.evaluate(()=>Date.now()))+800));
const load=async u=>{await p.goto(SITE+u,{waitUntil:'load',timeout:60000});await p.waitForTimeout(T?6000:9000)};
await p.clock.install();await load(start);await hold();
const text=t=>p.locator('button').filter({hasText:new RegExp('^\\s*'+t+'\\s*$')}).first();
const find=a=>typeof a==='string'?text(a):a.label?p.locator('button').filter({visible:true}).and(p.locator(a.label.split('|').map(l=>`[aria-label*="${l}"]`).join(','))).first():a.has?p.locator('button').filter({hasText:new RegExp(a.has)}).nth(a.n||0):a.sw?p.locator('[role=switch]:visible').first():a.swatch!==undefined?p.locator('button:visible').filter({has:p.locator('span[style*="background"],i[style*="background"],div[style*="background"]')}).nth(a.swatch):null;
const shot=(n,i)=>p.screenshot({path:`${D}/${n}/${i}.jpg`,type:'jpeg',quality:93});
for(const [name,frames,a] of [['open',1,null],...steps]){fs.mkdirSync(`${D}/${name}`,{recursive:true});let box=null,path=null,each=null;const e={};
 try{if(a&&a.go){await p.clock.resume();await load(a.go);await p.evaluate(()=>scrollTo(0,0));await hold()}
 else if(a&&a.quiet){for(const q of a.quiet){await text(q).click({timeout:8000});await p.clock.runFor(900);await p.waitForTimeout(300)}}
 else if(a&&(a.drag||a.hold||a.range)){let q=a.drag;if(a.hold){const r=await p.locator(`[aria-label="${a.hold}"] .kp-pad`).boundingBox(),x=r.x+r.width/2,y=r.y+r.height/2;q=[x,y,x+a.by[0],y+a.by[1]]}
  if(a.range){const l=p.locator(`input[type=range][aria-label^="${a.range}"]`).first(),r=await l.boundingBox(),[lo,hi,v]=await l.evaluate(e=>[+e.min,+e.max,+e.value]),X=n=>r.x+r.width-11-(r.width-22)*(n-lo)/(hi-lo);q=[X(v),r.y+r.height/2,X(a.to),r.y+r.height/2]}
  path=q;await shot(name,'pre');await p.mouse.move(q[0],q[1]);await p.mouse.down();each=async i=>{const k=Math.min(1,(i+1)/(frames-6)),s=k*k*(3-2*k);await p.mouse.move(q[0]+(q[2]-q[0])*s,q[1]+(q[3]-q[1])*s);if(k===1&&!e.up){e.up=1;await p.mouse.up()}}}
 else if(a&&(a.scroll||a.page)){await shot(name,'pre');const el=await p.evaluateHandle(pg=>pg?document.scrollingElement:[...document.querySelectorAll('*')].filter(x=>x.scrollHeight>x.clientHeight+20&&/auto|scroll/.test(getComputedStyle(x).overflowY)&&x.clientHeight>80).pop(),!!a.page);each=async i=>{const k=Math.min(1,(i+1)/(frames-4)),s=k*k*(3-2*k);await el.evaluate((x,y)=>{x.scrollTo({top:y,behavior:'instant'})},(a.scroll||a.page)*s)}}
 else if(a){const l=find(a);await l.scrollIntoViewIfNeeded({timeout:6000});const r=await l.boundingBox();box=[r.x,r.y,r.width,r.height].map(Math.round);await shot(name,'pre');await l.click({timeout:8000});if(a.times)each=async i=>{if(i&&i%a.every===0&&i/a.every<a.times)await l.click({timeout:8000})}}
 await p.waitForTimeout(250);
 for(let i=0;i<frames;i++){if(each)await each(i);await p.clock.runFor(42);if(!T||i===frames-1)await shot(name,String(T?0:i).padStart(3,'0'))}
 if(e.up===undefined&&path)await p.mouse.up();
 }catch(x){console.log('FAIL',name,x.message.slice(0,260));console.log((await p.evaluate(()=>[...document.querySelectorAll('button')].filter(e=>e.offsetParent).map(e=>(e.getAttribute('aria-label')||'')+'~'+e.innerText.trim().replace(/\s+/g,' ').slice(0,24)))).join(' ; ').slice(0,900));if(!T)process.exit(1);await shot(name,'000')}
 log[name]={box,path,frames};console.log(name,JSON.stringify(box||path),((Date.now()-t0)/1000).toFixed(0))}
fs.writeFileSync(D+'/log.json',JSON.stringify(log));await b.close()})().catch(e=>{console.log('FAIL',e.message.slice(0,500));process.exit(1)})
