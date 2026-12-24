// cap.js <first step> <last step>: walks the real studio; after each tap saves frames 1/24 s apart by a clock we turn by hand
const {chromium,devices}=require('playwright');const fs=require('fs');
(async()=>{const T=process.argv[2]==='test',D=process.argv[3]||'cap';
const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream','--use-file-for-fake-video-capture='+__dirname+'/cam.y4m']});
const c=await b.newContext({...devices['iPhone 13'],defaultBrowserType:undefined,viewport:{width:390,height:720},deviceScaleFactor:T?1:2.6,locale:'ar-EG',permissions:['camera']});const p=await c.newPage();p.on('pageerror',e=>console.log('ERR',e.message.slice(0,150)));
await p.clock.install();await p.goto('https://onehouse-eg.web.app/studio/unit',{waitUntil:'load',timeout:45000});await p.waitForTimeout(6000);
fs.mkdirSync(D,{recursive:true});const log={};let n=0;const t0=Date.now();
const step=async(name,frames,act)=>{let box=null;if(act){const l=typeof act==='string'?p.locator('button').filter({hasText:new RegExp('^\\s*'+act+'\\s*$')}).first():p.locator(act.sel).nth(act.n||0);await l.scrollIntoViewIfNeeded({timeout:5000});box=await l.boundingBox();
 fs.mkdirSync(D+'/'+name,{recursive:true});await p.screenshot({path:`${D}/${name}/pre.jpg`,type:'jpeg',quality:93});await l.click({timeout:8000})}
 fs.mkdirSync(D+'/'+name,{recursive:true});await p.waitForTimeout(name==='cam'?700:250);const k=T?2:frames;const real=name==='cam'&&!T;
 for(let i=0;i<k;i++){const q=Date.now();await p.clock.runFor(T?frames*42/2:42);await p.screenshot({path:`${D}/${name}/${String(i).padStart(3,'0')}.jpg`,type:'jpeg',quality:93});if(real)await p.waitForTimeout(Math.max(0,1000-(Date.now()-q)))}
 log[name]={box,frames:k};console.log(name,JSON.stringify(box&&[box.x,box.y,box.width,box.height].map(Math.round)),((Date.now()-t0)/1000).toFixed(1))};
await p.clock.pauseAt(new Date(Date.now()+1000));
await step('open',1);
for(const a of JSON.parse(fs.readFileSync('steps.json')))await step(...a);
fs.writeFileSync(D+'/log.json',JSON.stringify(log));await b.close()})().catch(e=>{console.log('FAIL',e.message.slice(0,500));process.exit(1)})
