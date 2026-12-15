const { chromium } = require('playwright');
const T='https://shi-task-management-system.vercel.app';
(async () => {
  const b = await chromium.launch(); const c=await b.newContext({viewport:{width:1366,height:900}}); const p=await c.newPage();
  const errs=[]; p.on('response',r=>{if(r.status()>=500)errs.push(r.status()+' '+r.url())});
  await p.goto(T+'/register');
  await p.fill('input[name=name]','QA Tester'); await p.fill('input[name=email]',process.env.TF_EMAIL);
  await p.fill('input[name=password]',process.env.TF_PASSWORD); await p.fill('input[name=orgName]','QA Test Workspace');
  await p.click('button:has-text("Create account")'); await p.waitForTimeout(8000);
  console.log('after register',p.url()); console.log((await p.locator('body').innerText()).slice(0,600).replace(/\n+/g,' | '));
  await p.screenshot({path:'shots/T-08-after-register.png'});
  const ck=(await c.cookies()).map(k=>`${k.name} httpOnly=${k.httpOnly} secure=${k.secure} sameSite=${k.sameSite}`); console.log('cookies',ck);
  console.log('nav',await p.$$eval('nav a, aside a',as=>as.map(a=>a.getAttribute('href')).slice(0,40)));
  console.log('5xx',errs);
  await b.close();
})();
