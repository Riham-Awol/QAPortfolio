const { chromium } = require('playwright');
const fs=require('fs');
const T='https://shi-task-management-system.vercel.app', O=T+'/o/qa-test-workspace';
const R=JSON.parse(fs.readFileSync('results.json'));
function rec(id,title,steps,expected,actual,status,shot){R.push({id,app:'TaskFlow',title,steps,expected,actual,status,shot});console.log(status.padEnd(6),id,title,'::',actual)}
const msgs=async p=>(await p.locator('main').innerText()).split('\n').filter(l=>/must|required|before|after|cannot|invalid|greater|negative|positive|enter/i.test(l)).slice(0,3).join(' / ')||'(no message)';
(async () => {
  const b = await chromium.launch(); const c=await b.newContext({viewport:{width:1366,height:900}}); const p=await c.newPage();
  let dialog=false; p.on('dialog',d=>{dialog=true;d.dismiss()});
  // T-08 recorded from register run
  rec('T-08','New user can register and lands on their workspace dashboard','Register name/email/strong password/workspace "QA Test Workspace"','Account + workspace created, signed in, dashboard shown','Redirected to /o/qa-test-workspace/dashboard?welcome=1; session cookie tf_session is HttpOnly, Secure, SameSite=Lax','PASS','T-08-after-register.png');
  await p.goto(T+'/login'); await p.fill('input[name=email]',process.env.TF_EMAIL); await p.fill('input[name=password]',process.env.TF_PASSWORD);
  await p.click('button:has-text("Log in")'); await p.waitForURL(/\/o\//,{timeout:20000});
  await p.goto(O+'/projects/new',{waitUntil:'networkidle'});
  await p.click('button:has-text("Create project")'); await p.waitForTimeout(1500);
  rec('T-09','Create project with empty name is blocked','Projects → New, submit with empty name','Error on "Project name", nothing created',`URL ${p.url().replace(O,'')}; ${await msgs(p)}; html5: "${await p.evaluate(()=>document.querySelector('[name=name]').validationMessage)}"`,/new/.test(p.url())?'PASS':'FAIL',null);
  await p.screenshot({path:'shots/T-09-empty-project.png'});
  await p.fill('[name=name]','QA Boundary Dates'); await p.fill('[name=startDate]','2027-01-20'); await p.fill('[name=deadline]','2027-01-10');
  await p.click('button:has-text("Create project")'); await p.waitForTimeout(3000);
  const t10=p.url(); await p.screenshot({path:'shots/T-10-deadline-before-start.png'});
  rec('T-10','Deadline earlier than start date is rejected','Start 2027-01-20, deadline 2027-01-10, submit','Validation error, project not created',`URL ${t10.replace(O,'')}; ${await msgs(p)}`,/new/.test(t10)?'PASS':'FAIL','T-10-deadline-before-start.png');
  if(!/new/.test(t10)) await p.goto(O+'/projects/new',{waitUntil:'networkidle'});
  await p.fill('[name=name]','QA Negative Budget'); await p.fill('[name=startDate]',''); await p.fill('[name=deadline]',''); await p.fill('[name=budget]','-500');
  await p.click('button:has-text("Create project")'); await p.waitForTimeout(3000);
  const t11=p.url(); await p.screenshot({path:'shots/T-11-negative-budget.png'});
  rec('T-11','Negative budget is rejected','Budget "-500", submit','Validation error',`URL ${t11.replace(O,'')}; ${await msgs(p)}`,/new/.test(t11)?'PASS':'FAIL','T-11-negative-budget.png');
  if(!/new/.test(t11)) await p.goto(O+'/projects/new',{waitUntil:'networkidle'});
  await p.fill('[name=name]','QA Smoke <img src=x onerror=alert(1)>'); await p.fill('[name=budget]','1000'); await p.fill('[name=startDate]','2027-01-04'); await p.fill('[name=deadline]','2027-02-26');
  await p.click('button:has-text("Create project")'); await p.waitForURL(/projects\/[^n]/,{timeout:20000}).catch(()=>{}); await p.waitForTimeout(2500);
  const purl=p.url(); const shown=await p.locator('h1').first().innerText().catch(()=>'');
  await p.screenshot({path:'shots/T-12-project-created.png'});
  rec('T-12','Create a valid project; HTML in the name is shown as text','Name "QA Smoke <img src=x onerror=alert(1)>", budget 1000, dates Jan–Feb 2027','Project created; name displayed literally; no script runs',`URL ${purl.replace(O,'')}; heading "${shown}"; alert fired: ${dialog}`,/projects\/[a-z0-9]/i.test(purl)&&!dialog?'PASS':'FAIL','T-12-project-created.png');
  fs.writeFileSync('purl.txt',purl);
  await p.goto(T+'/o/northwind-digital/dashboard',{waitUntil:'networkidle'});
  const iso=(await p.locator('body').innerText()).slice(0,120).replace(/\n/g,' ');
  await p.screenshot({path:'shots/T-13-other-tenant.png'});
  rec('T-13','User cannot open another organization\'s workspace','Signed in as QA user, open /o/northwind-digital/dashboard','Not found / no access; no data from that org',`landed ${p.url().replace(T,'')}; "${iso}"`,/dashboard/.test(p.url())&&!/not found|access|404/i.test(iso)?'FAIL':'PASS','T-13-other-tenant.png');
  // tasks recon
  await p.goto(purl.replace(/\/?$/,'')+'/tasks',{waitUntil:'networkidle'}); await p.waitForTimeout(1000);
  console.log('TASKS PAGE buttons',await p.$$eval('main button',bs=>bs.map(b=>b.innerText.trim()).filter(Boolean).slice(0,30)));
  fs.writeFileSync('results.json',JSON.stringify(R,null,1));
  await c.storageState({path:'tfstate.json'});
  await b.close();
})();
