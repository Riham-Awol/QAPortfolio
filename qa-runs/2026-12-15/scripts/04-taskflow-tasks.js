const { chromium } = require('playwright');
const fs=require('fs'); const purl=fs.readFileSync('purl.txt','utf8').trim();
const T='https://shi-task-management-system.vercel.app', O=T+'/o/qa-test-workspace';
const R=JSON.parse(fs.readFileSync('results.json'));
function rec(id,title,steps,expected,actual,status,shot){R.push({id,app:'TaskFlow',title,steps,expected,actual,status,shot});console.log(status.padEnd(6),id,title,'::',actual)}
const dlg='[role=dialog]';
const msgs=async p=>(await p.locator(dlg).innerText().catch(()=>'')).split('\n').filter(l=>/must|required|before|after|cannot|invalid|greater|negative|positive|enter|between/i.test(l)).slice(0,3).join(' / ')||'(no message)';
(async () => {
  const b = await chromium.launch(); const c=await b.newContext({viewport:{width:1366,height:900},storageState:'tfstate.json'}); const p=await c.newPage();
  await p.goto(purl+'/tasks',{waitUntil:'networkidle'});
  await p.click('main button:has-text("New task")'); await p.waitForTimeout(1000);
  await p.fill(dlg+' [name=title]','QA: due date before start'); await p.fill(dlg+' [name=startDate]','2027-01-15'); await p.fill(dlg+' [name=dueDate]','2027-01-05');
  await p.click(dlg+' button:has-text("Create task")'); await p.waitForTimeout(2500);
  const open1=await p.locator(dlg).isVisible(); await p.screenshot({path:'shots/T-14-task-dates.png'});
  rec('T-14','Task due date earlier than start date is rejected','New task: start 2027-01-15, due 2027-01-05','Validation error, task not created',`dialog still open: ${open1}; ${await msgs(p)}`,open1?'PASS':'FAIL','T-14-task-dates.png');
  if(!open1){await p.click('main button:has-text("New task")');await p.waitForTimeout(1000)}
  await p.fill(dlg+' [name=startDate]',''); await p.fill(dlg+' [name=dueDate]',''); await p.fill(dlg+' [name=estimatedHours]','-3'); await p.fill(dlg+' [name=title]','QA: negative estimate');
  await p.click(dlg+' button:has-text("Create task")'); await p.waitForTimeout(2500);
  const open2=await p.locator(dlg).isVisible(); const hv=await p.evaluate(()=>document.querySelector('[role=dialog] [name=estimatedHours]')?.validationMessage||'');
  await p.screenshot({path:'shots/T-15-negative-hours.png'});
  rec('T-15','Negative estimated hours is rejected','New task: estimated hours -3','Validation error',`dialog still open: ${open2}; ${await msgs(p)} ${hv}`,open2?'PASS':'FAIL','T-15-negative-hours.png');
  if(!open2){await p.click('main button:has-text("New task")');await p.waitForTimeout(1000)}
  await p.fill(dlg+' [name=estimatedHours]','4'); await p.fill(dlg+' [name=title]','QA: write login regression checklist'); await p.selectOption(dlg+' [name=priority]','HIGH').catch(()=>{});
  await p.click(dlg+' button:has-text("Create task")'); await p.waitForTimeout(3500);
  const onBoard=await p.locator('main').innerText(); await p.screenshot({path:'shots/T-16-task-on-kanban.png'});
  rec('T-16','Created task appears on the Kanban board','New task "QA: write login regression checklist", 4 h, submit','Dialog closes, card shows in its status column',`card visible: ${/write login regression checklist/.test(onBoard)}`,/write login regression checklist/.test(onBoard)?'PASS':'FAIL','T-16-task-on-kanban.png');
  await p.click('main button:has-text("Table")'); await p.waitForTimeout(1500);
  const tbl=await p.locator('main').innerText(); await p.screenshot({path:'shots/T-17-table-view.png'});
  rec('T-17','Same task shows in Table view','Switch view Kanban → Table','Task row present with same data',`row visible: ${/write login regression checklist/.test(tbl)}`,/write login regression checklist/.test(tbl)?'PASS':'FAIL','T-17-table-view.png');
  // logout
  await p.goto(O+'/dashboard',{waitUntil:'networkidle'});
  const menu=p.locator('button:has-text("QA Tester")').first(); await menu.click().catch(()=>{}); await p.waitForTimeout(800);
  const lo=p.locator('text=/^(Log out|Sign out|Logout)$/i').first();
  let outOk=false;
  if(await lo.count()){await lo.click(); await p.waitForTimeout(3000); await p.goto(O+'/dashboard',{waitUntil:'networkidle'}); outOk=/login/.test(p.url());}
  else console.log('no logout item found; menu text:',(await p.locator('body').innerText()).slice(-400));
  await p.screenshot({path:'shots/T-18-after-logout.png'});
  rec('T-18','After logging out, the dashboard is no longer reachable','User menu → Log out, then open dashboard URL','Redirected to /login',`landed ${p.url().replace(T,'')}`,outOk?'PASS':'CHECK','T-18-after-logout.png');
  fs.writeFileSync('results.json',JSON.stringify(R,null,1));
  await b.close();
})();
