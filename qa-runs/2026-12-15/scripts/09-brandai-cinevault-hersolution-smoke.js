// Smoke + key functional checks: BrandAI, CineVault (Rue), Her Solution (BruhEnat) — live sites
const { chromium } = require('playwright'); const fs=require('fs');
const B='https://brandai-app.vercel.app', C='https://cinevault-sigma-gold.vercel.app', H='https://hersolution.vercel.app';
const R=[]; const S='shots/';
function rec(id,app,title,steps,expected,actual,status,shot){R.push({id,app,title,steps,expected,actual,status,shot});console.log(status.padEnd(6),id,title,'::',actual)}
async function np(b,vp={width:1366,height:900}){const c=await b.newContext({viewport:vp});const p=await c.newPage();p._e=[];p.on('pageerror',e=>p._e.push(String(e).slice(0,150)));return p}
const over=p=>p.evaluate(()=>document.documentElement.scrollWidth-window.innerWidth);
const broken=p=>p.evaluate(()=>[...document.images].filter(i=>i.complete&&i.naturalWidth===0&&i.getBoundingClientRect().width>0&&!/archive\.org/.test(i.currentSrc||i.src)).map(i=>i.alt||i.src.slice(0,80)));
(async()=>{const b=await chromium.launch();
// ---------- BrandAI ----------
let p=await np(b); await p.goto(B+'/',{waitUntil:'networkidle'}); await p.screenshot({path:S+'B-01-landing.png'});
rec('B-01','BrandAI','Landing page loads','Open /','Renders; no JS errors; no broken images',`title "${await p.title()}"; JS errors ${p._e.length}; broken images ${(await broken(p)).length}`,p._e.length||(await broken(p)).length?'FAIL':'PASS','B-01-landing.png');
await p.goto(B+'/login'); await p.click('button:has-text("Sign in")'); await p.waitForTimeout(800);
const bv=await p.evaluate(()=>document.querySelector('input[name=email]').validationMessage)||(await p.locator('form').innerText()).split('\n').filter(l=>/required|valid|enter/i.test(l)).join(' / ');
rec('B-02','BrandAI','Sign in with empty form is blocked','Click "Sign in" with empty fields','Validation message, no request',`"${bv}"`,bv?'PASS':'FAIL',null);
await p.fill('input[name=email]','qa.nobody@example.com'); await p.fill('input[name=password]','WrongPass123!'); await p.click('button:has-text("Sign in")'); await p.waitForTimeout(4000);
const bm=(await p.locator('body').innerText()).split('\n').find(l=>/invalid|incorrect|wrong|not match|failed/i.test(l))||'(no message)';
await p.screenshot({path:S+'B-03-login-wrong.png'});
rec('B-03','BrandAI','Wrong credentials show a generic error','Unknown e-mail + wrong password','Generic error; stays on /login',`URL ${p.url().replace(B,'')}; "${bm}"`,/login/.test(p.url())&&bm!=='(no message)'?'PASS':'FAIL','B-03-login-wrong.png');
await p.goto(B+'/launch',{waitUntil:'networkidle'});
rec('B-04','BrandAI','Studio page requires sign-in','Open /launch while signed out','Sign-in page shown',`title "${await p.title()}", URL ${p.url().replace(B,'')}`,/sign in/i.test(await p.title())?'PASS':'FAIL',null);
let m=await np(b,{width:390,height:844}); await m.goto(B+'/',{waitUntil:'networkidle'}); const bo=await over(m); await m.screenshot({path:S+'B-05-mobile.png'});
rec('B-05','BrandAI','Landing page at 390 px','Open / at 390×844','No sideways scroll',`overflow ${bo}px`,bo>1?'FAIL':'PASS','B-05-mobile.png');
// ---------- CineVault ----------
p=await np(b); await p.goto(C+'/',{waitUntil:'networkidle'}); await p.waitForTimeout(1500); const cb=await broken(p); await p.screenshot({path:S+'C-01-home.png'});
rec('C-01','CineVault','Home page loads with live movie rows','Open /','Hero + rows load; posters load; no JS errors',`title "${await p.title()}"; JS errors ${p._e.length} ${p._e.join(' ')}; broken TMDB posters ${cb.length} (archive.org thumbnails in the Free-to-Watch row not checked: host blocked in the test network)`,p._e.length||cb.length?'FAIL':'PASS','C-01-home.png');
await p.goto(C+'/search?q=inception',{waitUntil:'networkidle'}); await p.waitForTimeout(1200);
const hasInc=await p.locator('a[href="/movies/27205"]').count(); await p.screenshot({path:S+'C-02-search.png'});
rec('C-02','CineVault','Search "inception" finds the film','Search "inception"','Inception (2010) in the results',`link to /movies/27205 found: ${hasInc>0}`,hasInc?'PASS':'FAIL','C-02-search.png');
await p.goto(C+'/movies/27205',{waitUntil:'networkidle'}); await p.waitForTimeout(1200);
const dt=await p.locator('main, body').first().innerText(); await p.screenshot({path:S+'C-03-details.png'});
const reg=(dt.match(/[^\n]*(where to watch|Ethiopia|\bET\b)[^\n]*/i)||['(not found)'])[0];
rec('C-03','CineVault','Movie details and "Where to Watch" for Ethiopia','Open Inception details','Title, rating, cast and region availability (ET default)',`"Inception" shown: ${/Inception/.test(dt)}; region text: "${reg.slice(0,80)}"`,/Inception/.test(dt)&&reg!=='(not found)'?'PASS':'CHECK','C-03-details.png');
const tb=p.locator('button:has-text("Trailer")').first(); let tr='no trailer button';
if(await tb.count()){await tb.click(); await p.waitForTimeout(1200); const open=await p.locator('[role=dialog]').count(); await p.screenshot({path:S+'C-04-trailer.png'}); await p.keyboard.press('Escape'); await p.waitForTimeout(600); const after=await p.locator('[role=dialog]').count(); tr=`dialog opened: ${open>0}; closed with Esc: ${after===0}`;
 rec('C-04','CineVault','Trailer opens in a modal and closes with Esc','Click "Watch Trailer", then press Esc','Modal opens; Esc closes it',tr+' (YouTube video itself not loaded: blocked in the test network)',open>0&&after===0?'PASS':'FAIL','C-04-trailer.png');}
else rec('C-04','CineVault','Trailer opens in a modal and closes with Esc','Click "Watch Trailer"','Modal opens',tr,'CHECK',null);
await p.goto(C+'/watchlist',{waitUntil:'networkidle'});
rec('C-05','CineVault','Watchlist requires sign-in','Open /watchlist signed out','Sign-in page shown',`title "${await p.title()}"`,/sign in/i.test(await p.title())?'PASS':'FAIL',null);
await p.fill('input[name=email]','qa.nobody@example.com'); await p.fill('input[name=password]','WrongPass123!'); await p.click('button:has-text("Sign In")'); await p.waitForTimeout(4000);
const cm=(await p.locator('body').innerText()).split('\n').find(l=>/invalid|incorrect|wrong|not match|failed/i.test(l))||'(no message)'; await p.screenshot({path:S+'C-06-login-wrong.png'});
rec('C-06','CineVault','Wrong credentials show a generic error','Unknown e-mail + wrong password','Generic error message',`"${cm}"`,cm!=='(no message)'?'PASS':'FAIL','C-06-login-wrong.png');
m=await np(b,{width:390,height:844}); await m.goto(C+'/',{waitUntil:'networkidle'}); await m.waitForTimeout(1000); const co=await over(m); await m.screenshot({path:S+'C-07-mobile.png'});
rec('C-07','CineVault','Home page at 390 px','Open / at 390×844','No sideways scroll',`overflow ${co}px`,co>1?'FAIL':'PASS','C-07-mobile.png');
// ---------- Her Solution ----------
p=await np(b,{width:390,height:844}); await p.goto(H+'/',{waitUntil:'networkidle'});
await p.screenshot({path:S+'H-01-calculator-disguise.png'});
rec('H-01','Her Solution','App opens disguised as a calculator','Open / on a phone-size screen','Looks like a plain calculator; page title "Calculator"',`title "${await p.title()}"; keypad visible: ${await p.locator('button:has-text("=")').count()>0}`,(await p.title())==='Calculator'?'PASS':'FAIL','H-01-calculator-disguise.png');
const press=async s=>{for(const ch of s){await p.locator('button',{hasText:new RegExp('^'+ch.replace(/[+*]/g,'\\$&')+'$')}).first().click();await p.waitForTimeout(80)}};
await press('12+30='); await p.waitForTimeout(400);
const disp=(await p.locator('body').innerText()).split('\n')[0].trim();
rec('H-02','Her Solution','Calculator really calculates (disguise is convincing)','Type 12 + 30 =','Display shows 42',`display "${disp}"`,disp==='42'?'PASS':'FAIL',null);
await p.locator('button',{hasText:/^C$/}).click(); await press('9999='); await p.waitForTimeout(800);
const stillCalc=await p.locator('button:has-text("=")').isVisible();
rec('H-03','Her Solution','Wrong PIN does not unlock the app','Type 9999 =','Stays a calculator',`calculator still shown: ${stillCalc}`,stillCalc?'PASS':'FAIL',null);
await p.locator('button',{hasText:/^C$/}).click(); await press('1234='); await p.waitForTimeout(1500);
const unl=await p.locator('text=You are not alone.').isVisible().catch(()=>false); await p.screenshot({path:S+'H-04-unlocked.png'});
rec('H-04','Her Solution','Demo PIN unlocks the support app','Type 1234 =','Support home "You are not alone." opens',`unlocked: ${unl}`,unl?'PASS':'FAIL','H-04-unlocked.png');
const hover=await over(p); const hb=await broken(p);
rec('H-05','Her Solution','Unlocked app at 390 px','After unlocking, check layout','No sideways scroll, no broken images, no JS errors',`overflow ${hover}px; broken images ${hb.length}; JS errors ${p._e.length}`,hover<=1&&!hb.length&&!p._e.length?'PASS':'FAIL',null);
const qe=p.locator('button:has-text("Quick exit"), button:has-text("Exit"), [aria-label*="exit" i]').first();
if(await qe.count()){await qe.click(); await p.waitForTimeout(1500); const back=await p.locator('button:has-text("=")').isVisible().catch(()=>false); await p.screenshot({path:S+'H-06-quick-exit.png'});
 rec('H-06','Her Solution','Quick exit hides the app instantly','Tap "Quick exit"','Back to the calculator (or a neutral page)',`URL ${p.url()}; calculator shown: ${back}`,back||!/hersolution/.test(p.url())?'PASS':'FAIL','H-06-quick-exit.png');}
else rec('H-06','Her Solution','Quick exit hides the app instantly','Look for "Quick exit"','Button present','no quick-exit button found on the home screen','CHECK',null);
fs.writeFileSync('results-other-apps.json',JSON.stringify(R,null,1)); await b.close();})();
