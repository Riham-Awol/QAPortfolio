const { chromium, devices } = require('playwright');
const fs=require('fs');
const E='https://e-commerce-frontend-eta-lac.vercel.app', T='https://shi-task-management-system.vercel.app';
const profiles={'Desktop 1366×768':{viewport:{width:1366,height:768}},'Desktop 1920×1080':{viewport:{width:1920,height:1080}},'Tablet 768×1024':{viewport:{width:768,height:1024},isMobile:true,hasTouch:true},'Pixel 7 (emulated)':devices['Pixel 7'],'iPhone 13 (emulated in Chromium)':{...devices['iPhone 13'],defaultBrowserType:undefined},'Small phone 320×640':{viewport:{width:320,height:640},isMobile:true,hasTouch:true}};
const pages={BevSupply:['/','/products','/product/classic-cola-330ml-can','/cart','/login'],TaskFlow:['/','/login','/register']};
(async()=>{
 const b=await chromium.launch(); const M=[];
 for(const [pn,prof] of Object.entries(profiles)){
  const {defaultBrowserType,...o}=prof; const c=await b.newContext(o);
  for(const [app,paths] of Object.entries(pages)){
   const base=app==='BevSupply'?E:T; let hs=[],js=0,broken=0;
   for(const path of paths){const p=await c.newPage(); let e=0; p.on('pageerror',()=>e++);
    await p.goto(base+path,{waitUntil:'networkidle',timeout:60000}); await p.waitForTimeout(500);
    const r=await p.evaluate(()=>({over:document.documentElement.scrollWidth-window.innerWidth,broken:[...document.images].filter(i=>i.complete&&i.naturalWidth===0&&i.getBoundingClientRect().width>0).length}));
    if(r.over>1)hs.push(`${path} (+${r.over}px)`); js+=e; broken+=r.broken;
    if(path==='/'){const slug=(app+'-'+pn).toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/-$/,''); await p.screenshot({path:`shots/matrix-${slug}.png`});}
    await p.close();}
   M.push({profile:pn,app,pages:paths.length,sideScroll:hs,jsErrors:js,brokenImages:broken});
   console.log(pn.padEnd(34),app.padEnd(10),'sidescroll:',hs.join(',')||'none','| js errors',js,'| broken imgs',broken);
  }
  await c.close();
 }
 fs.writeFileSync('matrix.json',JSON.stringify(M,null,1));
 // bug evidence shots
 const m=await b.newPage({viewport:{width:390,height:844}}); await m.goto(E+'/',{waitUntil:'networkidle'});
 const zone=m.locator('text=Zone A — Metro').first(); await zone.scrollIntoViewIfNeeded(); await m.evaluate(()=>window.scrollBy(0,-120));
 await m.evaluate(()=>window.scrollTo(4,window.scrollY)); await m.waitForTimeout(400); await m.screenshot({path:'shots/BUG-03-zone-cards-overflow-390.png'});
 const d=await b.newPage({viewport:{width:1366,height:900}}); await d.goto(E+'/products',{waitUntil:'networkidle'});
 const img=d.locator('img[alt="Isotonic Sports Blue 500ml"]').first(); await img.scrollIntoViewIfNeeded(); await d.waitForTimeout(600);
 const box=await img.evaluate(e=>{const c=e.closest('a,article,div');const r=(c||e).getBoundingClientRect();return {x:r.x,y:r.y,width:r.width,height:r.height}});
 await d.screenshot({path:'shots/BUG-02-broken-image.png'});
 console.log('img box',box);
 await b.close();
})();
