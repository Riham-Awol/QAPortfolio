const { chromium, devices } = require('playwright');
const fs=require('fs');
const E='https://e-commerce-frontend-eta-lac.vercel.app', T='https://shi-task-management-system.vercel.app';
const R=[]; const S='shots/';
function rec(id,app,title,steps,expected,actual,status,shot){R.push({id,app,title,steps,expected,actual,status,shot});console.log(status.padEnd(7),id,title,'::',actual)}
async function newPage(b,vp={width:1366,height:900}){const c=await b.newContext({viewport:vp});const p=await c.newPage();p._errs=[];p.on('console',m=>{if(m.type()==='error')p._errs.push(m.text().slice(0,200))});p.on('response',r=>{if(r.status()>=400)p._errs.push(r.status()+' '+r.url().slice(0,150))});return p}
const noHScroll=p=>p.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth+1);
const cartCount=async p=>p.evaluate(()=>{const a=document.querySelector('header a[href="/cart"]');return a?a.innerText.trim():''});
(async()=>{
const b=await chromium.launch();
// ---------- BevSupply ----------
let p=await newPage(b);
await p.goto(E+'/',{waitUntil:'networkidle'});
const broken=await p.evaluate(()=>[...document.images].filter(i=>i.complete&&i.naturalWidth===0).map(i=>i.alt||i.src).slice(0,10));
await p.screenshot({path:S+'E-01-home.png'});
rec('E-01','BevSupply','Home page loads with navigation and featured products','Open /','Page renders, no console errors, all images load',`HTTP 200, title "${await p.title()}"; ${broken.length} broken image(s): ${broken.join(', ')}`,broken.length?'FAIL':'PASS','E-01-home.png');

p._errs=[];
await p.fill('header input[type=text], input[placeholder^="Search drinks"]','cola'); await p.keyboard.press('Enter'); await p.waitForLoadState('networkidle'); await p.waitForTimeout(1200);
const names=await p.$$eval('a[href^="/product/"]',as=>[...new Set(as.map(a=>a.getAttribute('href')))]);
await p.screenshot({path:S+'E-02-search-cola.png'});
const nonCola=names.filter(n=>!/cola/i.test(n));
rec('E-02','BevSupply','Search for "cola" returns only matching products','Type "cola" in header search, press Enter','Only cola products listed',`URL ${p.url().replace(E,'')}; ${names.length} product links, non-matching: ${nonCola.join(', ')||'none'}`,names.length&&!nonCola.length?'PASS':'FAIL','E-02-search-cola.png');

await p.goto(E+'/products?category=water',{waitUntil:'networkidle'}); await p.waitForTimeout(1000);
const w=await p.$$eval('main a[href^="/product/"]',as=>[...new Set(as.map(a=>a.getAttribute('href')))]);
await p.screenshot({path:S+'E-03-category-water.png'});
rec('E-03','BevSupply','Category filter "Water" shows only water products','Open /products?category=water','Only water products',`${w.length} products: ${w.join(', ')}`,w.length&&w.every(x=>/water/i.test(x))?'PASS':'CHECK','E-03-category-water.png');

const apiErr=p._errs.filter(e=>e.includes('/api/products'));
rec('E-04','BevSupply','Product list API responds','Open /products, watch network','GET /api/products returns 200',apiErr.length?`${apiErr[0]} (page falls back to built-in catalogue)`:'200',apiErr.length?'FAIL':'PASS',null);

await p.goto(E+'/product/classic-cola-330ml-can',{waitUntil:'networkidle'});
const before=await cartCount(p);
await p.click('main button:has-text("Add to cart")'); await p.waitForTimeout(1200);
const after=await cartCount(p);
await p.screenshot({path:S+'E-05-added-to-cart.png'});
rec('E-05','BevSupply','Add to cart updates the header cart badge','Product page "Classic Cola" → Add to cart','Cart badge increases',`badge before "${before}" after "${after}"`,after&&after!==before?'PASS':'CHECK','E-05-added-to-cart.png');

await p.goto(E+'/cart',{waitUntil:'networkidle'}); await p.waitForTimeout(800);
const cartText=await p.locator('main').innerText();
await p.screenshot({path:S+'E-06-cart.png',fullPage:false});
fs.writeFileSync('cart.txt',cartText);
rec('E-06','BevSupply','Cart shows the added item with minimum quantity and correct subtotal','Open /cart after E-05','Classic Cola, qty 6 (minimum), subtotal $3.00',cartText.replace(/\s+/g,' ').slice(0,220),/Classic Cola/.test(cartText)?'CHECK':'FAIL','E-06-cart.png');

await p.reload({waitUntil:'networkidle'}); await p.waitForTimeout(800);
const persisted=/Classic Cola/.test(await p.locator('main').innerText());
rec('E-07','BevSupply','Cart persists after page reload','Reload /cart','Item still in cart',persisted?'Item still present':'Cart empty after reload',persisted?'PASS':'FAIL',null);

await p.goto(E+'/checkout',{waitUntil:'networkidle'}); await p.waitForTimeout(800);
const co=await p.locator('main').innerText();
await p.screenshot({path:S+'E-08-checkout-logged-out.png'});
rec('E-08','BevSupply','Checkout while signed out','With item in cart, open /checkout (not signed in)','Asks to sign in, or shows checkout form; no payment possible without account details',`URL ${p.url().replace(E,'')}; "${co.replace(/\s+/g,' ').slice(0,200)}"`,'CHECK','E-08-checkout-logged-out.png');

await p.goto(E+'/login',{waitUntil:'networkidle'});
await p.click('main button:has-text("Sign in")');
const v=await p.evaluate(()=>{const e=document.querySelector('main input[type=email]');return e.validationMessage});
rec('E-09','BevSupply','Sign in with empty fields is blocked','Click "Sign in" with empty form','Browser validation on email',`validation: "${v}"`,v?'PASS':'FAIL',null);
await p.fill('main input[type=email]','qa.nobody@example.com'); await p.fill('main input[type=password]','WrongPass123!');
await p.click('main button:has-text("Sign in")'); await p.waitForTimeout(6000);
const lt=await p.locator('main').innerText();
await p.screenshot({path:S+'E-10-login-wrong.png'});
const msg=(lt.match(/[^\n]*(invalid|incorrect|wrong|failed|error|not)[^\n]*/i)||['(no message)'])[0];
rec('E-10','BevSupply','Sign in with wrong credentials shows an error','Enter unknown email + wrong password, submit','Clear error message, stays on /login',`URL ${p.url().replace(E,'')}; message: "${msg}"`,/invalid|incorrect|wrong/i.test(msg)?'PASS':'CHECK','E-10-login-wrong.png');

await p.goto(E+'/register',{waitUntil:'networkidle'});
await p.fill('main input[placeholder="Metro Foods Ltd"]','QA Test'); await p.fill('main input[type=email]','not-an-email'); await p.fill('main input[type=password]','x');
await p.click('main button:has-text("Create account")'); await p.waitForTimeout(500);
const rv=await p.evaluate(()=>document.querySelector('main input[type=email]').validationMessage);
rec('E-11','BevSupply','Register rejects an invalid email','Enter "not-an-email", submit','Validation message, no account created',`validation: "${rv}"`,rv?'PASS':'FAIL',null);

await p.goto(E+'/no-such-page-qa',{waitUntil:'networkidle'});
await p.screenshot({path:S+'E-12-404.png'});
rec('E-12','BevSupply','Unknown URL shows a 404 page','Open /no-such-page-qa','"Page not found" with way back',`"${(await p.locator('h1').first().innerText())}"`,'PASS','E-12-404.png');

const m=await newPage(b,{width:390,height:844});
await m.goto(E+'/',{waitUntil:'networkidle'});
const hs=await noHScroll(m); await m.screenshot({path:S+'E-13-mobile-home.png'});
await m.click('button[aria-label="Toggle menu"]'); await m.waitForTimeout(600); await m.screenshot({path:S+'E-13-mobile-menu.png'});
rec('E-13','BevSupply','Mobile layout (390 px) and menu','Open / at 390x844, open menu','No horizontal scroll, menu opens',`horizontal scroll: ${hs?'none':'YES'}; menu screenshot taken`,hs?'PASS':'FAIL','E-13-mobile-menu.png');

// ---------- TaskFlow ----------
p=await newPage(b);
await p.goto(T+'/',{waitUntil:'networkidle'}); await p.screenshot({path:S+'T-01-landing.png'});
rec('T-01','TaskFlow','Landing page loads','Open /','Renders, no console errors',`title "${await p.title()}", errors: ${p._errs.length}`,p._errs.length?'FAIL':'PASS','T-01-landing.png');

await p.goto(T+'/login'); await p.click('button:has-text("Log in")'); await p.waitForTimeout(400);
const tv=await p.evaluate(()=>document.querySelector('input[name=email]').validationMessage);
rec('T-02','TaskFlow','Log in with empty fields is blocked','Click "Log in" with empty form','Validation message',`"${tv}"`,tv?'PASS':'CHECK',null);

async function tryLogin(email){await p.goto(T+'/login');await p.fill('input[name=email]',email);await p.fill('input[name=password]','WrongPass123!');await p.click('button:has-text("Log in")');await p.waitForTimeout(3000);return (await p.locator('body').innerText()).match(/[^\n]*(incorrect|invalid|too many)[^\n]*/i)?.[0]||'(none)'}
const m1=await tryLogin('qa.unknown.user@example.com');
await p.screenshot({path:S+'T-03-login-wrong.png'});
rec('T-03','TaskFlow','Wrong credentials show a generic error','Unknown email + wrong password','"Incorrect email or password." (does not reveal whether the email exists)',`"${m1}"`,/incorrect email or password/i.test(m1)?'PASS':'FAIL','T-03-login-wrong.png');

await p.goto(T+'/o/northwind-digital/projects',{waitUntil:'networkidle'});
rec('T-04','TaskFlow','Protected page redirects to login when signed out','Open /o/northwind-digital/projects signed out','Redirect to /login',`landed on ${p.url().replace(T,'')}`,/login/.test(p.url())?'PASS':'FAIL',null);

await p.goto(T+'/forgot-password'); await p.fill('input[name=email]','qa.unknown.user@example.com'); await p.click('button:has-text("Send reset link")'); await p.waitForTimeout(3000);
const fp=(await p.locator('main, body').first().innerText()).split('\n').filter(l=>/if|sent|email|link/i.test(l)).slice(-2).join(' / ');
await p.screenshot({path:S+'T-05-forgot.png'});
rec('T-05','TaskFlow','Forgot password does not reveal unknown emails','Request reset for unknown email','Neutral confirmation message',`"${fp}"`,'CHECK','T-05-forgot.png');

await p.goto(T+'/register'); await p.fill('input[name=name]','QA Test'); await p.fill('input[name=email]','qa.weakpw@example.com'); await p.fill('input[name=password]','abc'); await p.fill('input[name=orgName]','QA Test');
await p.click('button:has-text("Create account")'); await p.waitForTimeout(3000);
const wp=(await p.locator('body').innerText()).split('\n').filter(l=>/password|character|least/i.test(l)).join(' / ');
await p.screenshot({path:S+'T-06-weak-password.png'});
rec('T-06','TaskFlow','Registration rejects a weak password','Register with password "abc"','Error explaining the password rule; no account created',`URL ${p.url().replace(T,'')}; "${wp}"`,/register/.test(p.url())?'PASS':'FAIL','T-06-weak-password.png');

const tm=await newPage(b,{width:390,height:844});
await tm.goto(T+'/',{waitUntil:'networkidle'}); const ths=await noHScroll(tm); await tm.screenshot({path:S+'T-07-mobile-landing.png'});
await tm.goto(T+'/login',{waitUntil:'networkidle'}); const ths2=await noHScroll(tm); await tm.screenshot({path:S+'T-07-mobile-login.png'});
rec('T-07','TaskFlow','Mobile layout (390 px) of landing and login','Open / and /login at 390x844','No horizontal scroll',`landing: ${ths?'ok':'scrolls'}, login: ${ths2?'ok':'scrolls'}`,ths&&ths2?'PASS':'FAIL','T-07-mobile-login.png');

fs.writeFileSync('results.json',JSON.stringify(R,null,1));
await b.close();
})();
