const { chromium } = require('playwright');
const fs=require('fs');
const T='https://shi-task-management-system.vercel.app', O=T+'/o/qa-test-workspace';
const R=JSON.parse(fs.readFileSync('results.json')).filter(r=>r.id!=='T-18');
function rec(id,title,steps,expected,actual,status,shot){R.push({id,app:'TaskFlow',title,steps,expected,actual,status,shot});console.log(status.padEnd(6),id,title,'::',actual)}
(async () => {
  const b = await chromium.launch(); const c=await b.newContext({viewport:{width:1366,height:900}}); const p=await c.newPage();
  await p.goto(T+'/login'); await p.fill('input[name=email]',process.env.TF_EMAIL); await p.fill('input[name=password]',process.env.TF_PASSWORD);
  await p.click('button:has-text("Log in")'); await p.waitForURL(/\/o\//,{timeout:20000});
  const old=(await c.cookies()).find(k=>k.name==='tf_session');
  await p.locator('button:has-text("QA Tester")').first().click(); await p.waitForTimeout(800);
  await p.getByText('Sign out',{exact:true}).click(); await p.waitForTimeout(4000);
  const afterUrl=p.url();
  await p.goto(O+'/dashboard',{waitUntil:'networkidle'}); const u1=p.url();
  await p.screenshot({path:'shots/T-18-after-logout.png'});
  rec('T-18','After signing out, the dashboard is no longer reachable','User menu → Sign out, then open the dashboard URL','Redirected to /login',`after sign-out: ${afterUrl.replace(T,'')}; dashboard URL → ${u1.replace(T,'')}`,/login/.test(u1)?'PASS':'FAIL','T-18-after-logout.png');
  const c2=await b.newContext(); await c2.addCookies([old]); const p2=await c2.newPage();
  await p2.goto(O+'/dashboard',{waitUntil:'networkidle'}); const u2=p2.url();
  rec('T-19','Old session cookie stops working after sign-out','Copy tf_session before sign-out, replay it afterwards in a fresh browser','Server rejects it → /login',`replayed cookie → ${u2.replace(T,'')}`,/login/.test(u2)?'PASS':'FAIL',null);
  fs.writeFileSync('results.json',JSON.stringify(R,null,1));
  await b.close();
})();
